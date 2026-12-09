"""Release controller: gate, shadow, canary, rollback and drift alerts (scripted, no LLM)."""

import hashlib
import random
from statistics import mean

from scipy import stats

from harnessops.release import fixtures
from harnessops.release.models import (
    CanaryResult,
    GateResult,
    HarnessSpec,
    ShadowResult,
)


def _seed(name: str) -> int:
    return int.from_bytes(hashlib.sha256(name.encode()).digest(), "big")


def _draw_rate(latent: float, trials: int, rng: random.Random) -> float:
    return sum(1 for _ in range(trials) if rng.random() < latent) / trials


class ReleaseController:
    def __init__(self, incumbent: HarnessSpec) -> None:
        self.incumbent = incumbent
        self.deployed = incumbent

    def drift(self, candidate: HarnessSpec) -> list[str]:
        alerts: list[str] = []
        if candidate.model != self.incumbent.model:
            alerts.append(f"model drift ({self.incumbent.model} -> {candidate.model})")
        if candidate.tool_schema_hash != self.incumbent.tool_schema_hash:
            alerts.append(
                f"schema drift ({self.incumbent.tool_schema_hash} -> {candidate.tool_schema_hash})"
            )
        return alerts

    def _paired_diffs(self, candidate: HarnessSpec) -> list[float]:
        rng = random.Random(_seed(candidate.name))
        diffs: list[float] = []
        for _ in range(fixtures.SUITE_SIZE):
            incumbent = _draw_rate(self.incumbent.latent_success, fixtures.TRIALS, rng)
            challenger = _draw_rate(candidate.latent_success, fixtures.TRIALS, rng)
            diffs.append(incumbent - challenger)
        return diffs

    def gate(self, candidate: HarnessSpec) -> GateResult:
        reasons = list(self.drift(candidate))
        diffs = self._paired_diffs(candidate)
        mean_diff = mean(diffs)
        p_value = float(stats.ttest_1samp(diffs, 0.0).pvalue)
        if mean_diff > fixtures.MIN_DROP and p_value < fixtures.ALPHA:
            reasons.append(f"success regression (mean drop {mean_diff:.3f}, p={p_value:.4g})")
        if candidate.cost_per_task > self.incumbent.cost_per_task * (
            1 + fixtures.COST_TOLERANCE
        ):
            reasons.append(
                f"cost breach ({candidate.cost_per_task:.3f} vs "
                f"{self.incumbent.cost_per_task:.3f})"
            )
        return GateResult(passed=not reasons, reasons=reasons)

    def shadow(self, candidate: HarnessSpec) -> ShadowResult:
        """Evaluate quality without applying any side effects."""
        rng = random.Random(_seed(candidate.name) + 1)
        rates = [_draw_rate(candidate.latent_success, fixtures.TRIALS, rng) for _ in range(20)]
        return ShadowResult(quality=mean(rates), effects_applied=0)

    def canary(self, candidate: HarnessSpec, percent: float = 0.1) -> CanaryResult:
        count = max(1, int(percent * fixtures.SUITE_SIZE))
        rng = random.Random(_seed(candidate.name) + 2)
        successes = sum(
            _draw_rate(candidate.latent_success, fixtures.TRIALS, rng) for _ in range(count)
        )
        success_rate = successes / count
        reasons: list[str] = []
        if success_rate < fixtures.VERIFIER_THRESHOLD:
            reasons.append(f"verifier breach (canary success {success_rate:.2f})")
        if candidate.latency_ms > fixtures.SLO_LATENCY_MS:
            reasons.append(f"SLO breach (latency {candidate.latency_ms:.0f}ms)")
        if candidate.cost_per_task > self.incumbent.cost_per_task * (
            1 + fixtures.COST_TOLERANCE
        ):
            reasons.append("cost breach")
        if reasons:
            self.deployed = self.incumbent
            return CanaryResult(deployed=self.deployed, rolled_back=True, reasons=reasons)
        self.deployed = candidate
        return CanaryResult(deployed=self.deployed, rolled_back=False, reasons=[])

    def deploy(self, candidate: HarnessSpec) -> None:
        self.deployed = candidate

    def rollback(self) -> None:
        self.deployed = self.incumbent
