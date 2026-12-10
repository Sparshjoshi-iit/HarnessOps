"""E1 real-model confirmation through the gateway (small N; needs GROQ_API_KEY)."""

import json
import sys
from pathlib import Path
from typing import Any

from harnessops.gateway.budget import Budget
from harnessops.gateway.cache import ContentCache
from harnessops.gateway.gateway import ModelGateway
from harnessops.gateway.groq_provider import GroqProvider
from harnessops.gateway.models import ChatRequest, Message
from harnessops.gateway.pricing import Price, PriceTable
from harnessops.gateway.ratelimit import TokenBucket

OUT = Path("docs/results/E1-real.json")


def run(n: int = 5) -> dict[str, Any]:
    provider = GroqProvider()
    gateway = ModelGateway(
        [provider],
        cache=ContentCache(),
        budget=Budget(),
        ratelimit=TokenBucket(capacity=100, refill_per_second=10),
        pricing=PriceTable({provider.model: Price("2026-12-09", 0.0, 0.0)}),
    )
    results: list[dict[str, Any]] = []
    for index in range(n):
        request = ChatRequest(
            model=provider.model,
            messages=[Message(role="user", content=f"Reply with the single word OK ({index}).")],
            max_tokens=512,
        )
        response = gateway.chat(request)
        results.append(
            {
                "i": index,
                "content": response.content,
                "input_tokens": response.input_tokens,
                "output_tokens": response.output_tokens,
                "cached": response.cached,
            }
        )
    payload: dict[str, Any] = {"model": provider.model, "n": n, "results": results}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def main(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    if command == "run":
        payload = run()
        print(f"wrote {payload['n']} real-model calls to {OUT.as_posix()}")
        return 0
    print("usage: python -m harnessops.experiments.e1_real run")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
