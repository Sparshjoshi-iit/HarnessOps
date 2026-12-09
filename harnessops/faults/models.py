"""Fault types, specs and rates for the seeded fault injector."""

from dataclasses import dataclass
from enum import StrEnum


class FaultKind(StrEnum):
    LATENCY = "latency"
    RATE_LIMIT = "rate_limit"
    SERVER_ERROR = "server_error"
    DUPLICATE_DELIVERY = "duplicate_delivery"
    PARTIAL_WRITE = "partial_write"
    SCHEMA_DRIFT = "schema_drift"
    WORKER_KILL = "worker_kill"


@dataclass(frozen=True)
class FaultSpec:
    kind: FaultKind
    call_index: int
    latency_ms: int = 0
    status_code: int = 0
    detail: str = ""


@dataclass(frozen=True)
class FaultRates:
    latency: float = 0.2
    rate_limit: float = 0.05
    server_error: float = 0.05
    duplicate_delivery: float = 0.05
    partial_write: float = 0.05
    schema_drift: float = 0.02
    worker_kill: float = 0.03
