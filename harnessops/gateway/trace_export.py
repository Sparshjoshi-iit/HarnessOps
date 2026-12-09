"""Write an exported trace JSON for a failing gateway call (M3 exit-gate proof)."""

import contextlib
import json
from pathlib import Path

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from harnessops.gateway.budget import Budget
from harnessops.gateway.cache import ContentCache
from harnessops.gateway.circuit import CircuitBreaker
from harnessops.gateway.gateway import CircuitOpen, ModelGateway
from harnessops.gateway.models import ChatRequest, Message
from harnessops.gateway.pricing import Price, PriceTable
from harnessops.gateway.providers import FailingProvider
from harnessops.gateway.ratelimit import TokenBucket

OUT = Path("docs/results/trace-export.json")


def main() -> int:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    tracer = provider.get_tracer("harnessops.trace-export")
    gateway = ModelGateway(
        [FailingProvider()],
        cache=ContentCache(),
        budget=Budget(),
        ratelimit=TokenBucket(capacity=10, refill_per_second=10),
        pricing=PriceTable({"fake-model": Price("2026-12-09", 1.0, 2.0)}),
        breakers={"failing": CircuitBreaker(failure_threshold=1, reset_seconds=60)},
        tracer=tracer,
    )
    request = ChatRequest(model="fake-model", messages=[Message(role="user", content="boom")])
    with contextlib.suppress(CircuitOpen):
        gateway.chat(request)
    spans = [json.loads(span.to_json()) for span in exporter.get_finished_spans()]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(spans, indent=2), encoding="utf-8")
    print(f"wrote {len(spans)} span(s) to {OUT.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
