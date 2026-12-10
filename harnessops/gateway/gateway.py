"""OpenAI-compatible model gateway: cache, budgets, rate limits, circuit breaking, fallback."""

import time
from collections.abc import Callable

from opentelemetry.trace import Span, Status, StatusCode, Tracer

from harnessops.gateway.budget import Budget, BudgetTracker
from harnessops.gateway.cache import ContentCache
from harnessops.gateway.circuit import CircuitBreaker
from harnessops.gateway.models import ChatRequest, ChatResponse
from harnessops.gateway.pricing import PriceTable
from harnessops.gateway.providers import Provider, ProviderError
from harnessops.gateway.ratelimit import TokenBucket


class RateLimited(Exception):
    """Raised when the tenant exceeds its rate limit."""


class CircuitOpen(Exception):
    """Raised when every provider is failing or its circuit is open."""


class ModelGateway:
    def __init__(
        self,
        providers: list[Provider],
        *,
        cache: ContentCache,
        budget: Budget,
        ratelimit: TokenBucket,
        pricing: PriceTable,
        breakers: dict[str, CircuitBreaker] | None = None,
        tracer: Tracer | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.providers = providers
        self.cache = cache
        self.budget = budget
        self.ratelimit = ratelimit
        self.pricing = pricing
        self.breakers = breakers or {}
        self._tracer = tracer
        self.clock = clock
        self._trackers: dict[str, BudgetTracker] = {}

    def _tracker(self, tenant: str) -> BudgetTracker:
        tracker = self._trackers.get(tenant)
        if tracker is None:
            tracker = BudgetTracker(self.budget)
            self._trackers[tenant] = tracker
        return tracker

    def cost_report(self, tenant: str) -> dict[str, float]:
        tracker = self._trackers.get(tenant)
        if tracker is None:
            return {"spent_usd": 0.0, "tokens": 0.0}
        return {"spent_usd": tracker.spent_usd, "tokens": float(tracker.tokens)}

    def chat(self, request: ChatRequest, *, tenant: str = "default") -> ChatResponse:
        if self._tracer is None:
            return self._chat_inner(request, tenant, span=None)
        attributes = {
            "gen_ai.operation.name": "chat",
            "gen_ai.request.model": request.model,
            "harnessops.tenant": tenant,
        }
        with self._tracer.start_as_current_span(
            f"chat {request.model}", attributes=attributes
        ) as span:
            return self._chat_inner(request, tenant, span=span)

    def _chat_inner(
        self, request: ChatRequest, tenant: str, *, span: Span | None
    ) -> ChatResponse:
        try:
            cached = self.cache.get(request)
            if cached is not None:
                self._annotate(span, cached)
                return cached
            self._tracker(tenant).check()
            if not self.ratelimit.try_acquire():
                raise RateLimited("rate limit exceeded")
            response = self._invoke(request)
            cost = self.pricing.cost(
                request.model, response.input_tokens, response.output_tokens
            )
            response = response.model_copy(update={"cost_usd": cost, "cached": False})
            self.cache.put(request, response)
            self._tracker(tenant).record(
                cost, response.input_tokens + response.output_tokens
            )
            self._annotate(span, response)
            return response
        except Exception as exc:
            if span is not None:
                span.record_exception(exc)
                span.set_status(Status(StatusCode.ERROR))
                span.set_attribute("error.type", type(exc).__name__)
            raise

    def _invoke(self, request: ChatRequest) -> ChatResponse:
        last_exc: Exception | None = None
        for provider in self.providers:
            breaker = self.breakers.get(provider.name)
            if breaker is not None and not breaker.allow():
                continue
            try:
                response = provider.complete(request)
            except ProviderError as exc:
                last_exc = exc
                if breaker is not None:
                    breaker.record_failure()
                continue
            if breaker is not None:
                breaker.record_success()
            return response
        raise CircuitOpen("all providers failed or circuits are open") from last_exc

    def _annotate(self, span: Span | None, response: ChatResponse) -> None:
        if span is None:
            return
        span.set_attribute("gen_ai.usage.input_tokens", response.input_tokens)
        span.set_attribute("gen_ai.usage.output_tokens", response.output_tokens)
        span.set_attribute("harnessops.cached", response.cached)
        span.set_attribute("harnessops.cost.usd", response.cost_usd)
