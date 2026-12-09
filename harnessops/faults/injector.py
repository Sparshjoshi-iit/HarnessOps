"""Seeded fault injector: the schedule is f(seed, run_id, call_index)."""

import hashlib
import random

from harnessops.faults.models import FaultKind, FaultRates, FaultSpec


class FaultInjector:
    """Deterministic per-call fault selection.

    The schedule for a run is a pure function of (seed, run_id, call_index),
    so the same seed and run id always replay the same schedule.
    """

    def __init__(self, rates: FaultRates | None = None) -> None:
        self.rates = rates or FaultRates()

    def fault_for(self, seed: int, run_id: str, call_index: int) -> FaultSpec | None:
        rng = self._rng(seed, run_id, call_index)
        roll = rng.random()
        cumulative = 0.0
        for kind, rate in self._ordered_rates():
            cumulative += rate
            if roll < cumulative:
                return self._build(kind, call_index, rng)
        return None

    def schedule(self, seed: int, run_id: str, n_calls: int) -> list[FaultSpec | None]:
        return [self.fault_for(seed, run_id, i) for i in range(n_calls)]

    def _rng(self, seed: int, run_id: str, call_index: int) -> random.Random:
        key = f"{seed}:{run_id}:{call_index}".encode()
        digest = hashlib.sha256(key).digest()
        return random.Random(int.from_bytes(digest, "big"))

    def _ordered_rates(self) -> list[tuple[FaultKind, float]]:
        r = self.rates
        return [
            (FaultKind.WORKER_KILL, r.worker_kill),
            (FaultKind.SCHEMA_DRIFT, r.schema_drift),
            (FaultKind.PARTIAL_WRITE, r.partial_write),
            (FaultKind.DUPLICATE_DELIVERY, r.duplicate_delivery),
            (FaultKind.SERVER_ERROR, r.server_error),
            (FaultKind.RATE_LIMIT, r.rate_limit),
            (FaultKind.LATENCY, r.latency),
        ]

    def _build(self, kind: FaultKind, call_index: int, rng: random.Random) -> FaultSpec:
        if kind is FaultKind.LATENCY:
            return FaultSpec(kind=kind, call_index=call_index, latency_ms=rng.randint(50, 500))
        if kind is FaultKind.RATE_LIMIT:
            return FaultSpec(kind=kind, call_index=call_index, status_code=429)
        if kind is FaultKind.SERVER_ERROR:
            return FaultSpec(kind=kind, call_index=call_index, status_code=500)
        return FaultSpec(kind=kind, call_index=call_index)
