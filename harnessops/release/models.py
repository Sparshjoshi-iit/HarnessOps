"""Release-controller models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class HarnessSpec:
    name: str
    model: str
    prompt: str
    tool_schema_hash: str
    latent_success: float
    cost_per_task: float
    latency_ms: float


@dataclass(frozen=True)
class GateResult:
    passed: bool
    reasons: list[str]


@dataclass(frozen=True)
class ShadowResult:
    quality: float
    effects_applied: int


@dataclass(frozen=True)
class CanaryResult:
    deployed: HarnessSpec
    rolled_back: bool
    reasons: list[str]
