import json

import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from harnessops.gateway.budget import Budget, BudgetExceeded
from harnessops.gateway.cache import ContentCache
from harnessops.gateway.circuit import CircuitBreaker
from harnessops.gateway.gateway import CircuitOpen, ModelGateway, RateLimited
from harnessops.gateway.models import ChatRequest, Message
from harnessops.gateway.pricing import Price, PriceTable
from harnessops.gateway.providers import FailingProvider, FakeProvider
from harnessops.gateway.ratelimit import TokenBucket


class FakeClock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += seconds


def _pricing() -> PriceTable:
    return PriceTable(
        {"fake-model": Price(effective="2026-12-09", input_per_mtok=1.0, output_per_mtok=2.0)}
    )


def _request(text: str = "hello") -> ChatRequest:
    return ChatRequest(model="fake-model", messages=[Message(role="user", content=text)])


def _gateway(
    providers, *, budget=None, ratelimit=None, breakers=None, tracer=None, clock=None
):
    clock = clock or FakeClock()
    return ModelGateway(
        providers=providers,
        cache=ContentCache(),
        budget=budget or Budget(),
        ratelimit=ratelimit or TokenBucket(capacity=1000, refill_per_second=1000, clock=clock),
        pricing=_pricing(),
        breakers=breakers or {},
        tracer=tracer,
        clock=clock,
    )


def test_cache_hit_returns_identical_response() -> None:
    provider = FakeProvider()
    gateway = _gateway([provider])
    first = gateway.chat(_request("hello"))
    second = gateway.chat(_request("hello"))
    assert first.cached is False
    assert second.cached is True
    assert first.content == second.content
    assert provider.calls == 1


def test_budget_exhaustion_raises_cleanly() -> None:
    gateway = _gateway([FakeProvider()], budget=Budget(max_usd=0.0))
    with pytest.raises(BudgetExceeded):
        gateway.chat(_request())


def test_rate_limit_blocks_second_call() -> None:
    clock = FakeClock()
    gateway = _gateway(
        [FakeProvider()],
        ratelimit=TokenBucket(capacity=1, refill_per_second=0.0, clock=clock),
        clock=clock,
    )
    gateway.chat(_request("first"))
    with pytest.raises(RateLimited):
        gateway.chat(_request("second"))


def test_circuit_breaker_falls_back_to_healthy_provider() -> None:
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=1, reset_seconds=999, clock=clock)
    gateway = _gateway(
        [FailingProvider(), FakeProvider()],
        breakers={"failing": breaker},
        clock=clock,
    )
    first = gateway.chat(_request("a"))
    second = gateway.chat(_request("b"))
    assert first.content.startswith("echo:")
    assert second.content.startswith("echo:")
    assert breaker.is_open() is True


def test_circuit_open_without_fallback_raises() -> None:
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=1, reset_seconds=999, clock=clock)
    gateway = _gateway([FailingProvider()], breakers={"failing": breaker}, clock=clock)
    with pytest.raises(CircuitOpen):
        gateway.chat(_request())


def test_pricing_cost() -> None:
    assert _pricing().cost("fake-model", 1_000_000, 1_000_000) == pytest.approx(3.0)


def _tracer_with_exporter() -> tuple[object, InMemorySpanExporter]:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    return provider.get_tracer("harnessops.test"), exporter


def test_telemetry_success_records_semconv_attributes() -> None:
    tracer, exporter = _tracer_with_exporter()
    gateway = _gateway([FakeProvider()], tracer=tracer)
    gateway.chat(_request("hello"))
    spans = exporter.get_finished_spans()
    assert len(spans) == 1
    span = spans[0]
    assert span.name == "chat fake-model"
    assert span.attributes["gen_ai.operation.name"] == "chat"
    assert span.attributes["gen_ai.request.model"] == "fake-model"
    assert span.attributes["gen_ai.usage.input_tokens"] >= 1
    assert "harnessops.cost.usd" in span.attributes
    json.loads(span.to_json())  # exportable trace JSON


def test_telemetry_failure_is_explainable_from_trace() -> None:
    tracer, exporter = _tracer_with_exporter()
    clock = FakeClock()
    breaker = CircuitBreaker(failure_threshold=1, reset_seconds=999, clock=clock)
    gateway = _gateway(
        [FailingProvider()], breakers={"failing": breaker}, tracer=tracer, clock=clock
    )
    with pytest.raises(CircuitOpen):
        gateway.chat(_request("boom"))
    spans = [json.loads(span.to_json()) for span in exporter.get_finished_spans()]
    error_spans = [s for s in spans if s["attributes"].get("error.type")]
    assert error_spans, "expected an error span"
    assert error_spans[0]["attributes"]["error.type"] == "CircuitOpen"
    assert error_spans[0]["attributes"]["gen_ai.request.model"] == "fake-model"
