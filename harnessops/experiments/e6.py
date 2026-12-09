"""E6 load experiment (preregistration e56-prereg-v1); in-process ASGI, fixed latency."""

import asyncio
import json
import time
from pathlib import Path
from typing import Any, cast

import httpx
from fastapi import FastAPI

RESULTS_DIR = Path("docs/results")
RUNS_PATH = RESULTS_DIR / "E6-runs.json"
REPORT_PATH = RESULTS_DIR / "E6.md"
PREREG_TAG = "e56-prereg-v1"


def create_load_app(latency_ms: float = 5.0) -> FastAPI:
    app = FastAPI(title="HarnessOps load target")

    @app.get("/work")
    async def work() -> dict[str, bool]:
        await asyncio.sleep(latency_ms / 1000.0)
        return {"ok": True}

    return app


async def _run_level(app: FastAPI, concurrency: int, requests: int) -> dict[str, float]:
    transport = httpx.ASGITransport(app=app)
    per_worker = max(1, requests // concurrency)
    latencies: list[float] = []
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:

        async def worker() -> None:
            for _ in range(per_worker):
                start = time.perf_counter()
                await client.get("/work")
                latencies.append(time.perf_counter() - start)

        start = time.perf_counter()
        await asyncio.gather(*[worker() for _ in range(concurrency)])
        elapsed = time.perf_counter() - start
    latencies.sort()
    return {
        "concurrency": concurrency,
        "requests": len(latencies),
        "throughput": len(latencies) / elapsed,
        "p50_ms": latencies[len(latencies) // 2] * 1000,
        "p95_ms": latencies[min(len(latencies) - 1, int(len(latencies) * 0.95))] * 1000,
    }


def run_e6(
    levels: tuple[int, ...] = (1, 5, 20, 50), requests: int = 200, latency_ms: float = 5.0
) -> dict[str, Any]:
    app = create_load_app(latency_ms)
    results = [asyncio.run(_run_level(app, concurrency, requests)) for concurrency in levels]
    return {"prereg_tag": PREREG_TAG, "latency_ms": latency_ms, "levels": results}


def build_report(result: dict[str, Any]) -> str:
    lines = [
        "# E6 — Load",
        "",
        f"Preregistration: `{PREREG_TAG}`. In-process ASGI, fixed mock-model latency "
        f"{result['latency_ms']} ms (Locust/k6 not installed; Python async harness).",
        "",
        "| Concurrency | requests | throughput (req/s) | p50 (ms) | p95 (ms) |",
        "|---|---|---|---|---|",
    ]
    for level in result["levels"]:
        lines.append(
            f"| {level['concurrency']} | {level['requests']} | {level['throughput']:.0f} | "
            f"{level['p50_ms']:.2f} | {level['p95_ms']:.2f} |"
        )
    lines += [
        "",
        "Measured once on this machine and saved; reproduce reads the saved numbers.",
    ]
    return "\n".join(lines) + "\n"


def save_runs(result: dict[str, Any], path: Path = RUNS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")


def load_runs(path: Path = RUNS_PATH) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))


def main(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    if command == "run":
        result = run_e6()
        save_runs(result)
        print(f"wrote E6 result to {RUNS_PATH.as_posix()}")
        return 0
    if command == "reproduce":
        result = load_runs()
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(build_report(result), encoding="utf-8")
        print(f"regenerated {REPORT_PATH.as_posix()}")
        return 0
    print("usage: python -m harnessops.experiments.e6 [run|reproduce]")
    return 2


if __name__ == "__main__":
    import sys

    raise SystemExit(main(sys.argv[1:]))
