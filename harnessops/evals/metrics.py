"""Evaluation statistics: pass@1, pass^k, bootstrap CIs, Holm, ICC, sample size."""

import math
import random
from collections.abc import Callable, Sequence

from scipy import stats


def pass_at_1(trials: dict[str, list[bool]]) -> float:
    successes = sum(sum(1 for outcome in outcomes if outcome) for outcomes in trials.values())
    total = sum(len(outcomes) for outcomes in trials.values())
    return successes / total if total else 0.0


def pass_hat_k(trials: dict[str, list[bool]], k: int) -> float:
    """Unbiased pass^k: average over tasks of C(c, k) / C(n, k)."""
    scores: list[float] = []
    for outcomes in trials.values():
        n = len(outcomes)
        if n < k:
            continue
        successes = sum(1 for outcome in outcomes if outcome)
        scores.append(math.comb(successes, k) / math.comb(n, k))
    return sum(scores) / len(scores) if scores else 0.0


def design_effect(m: int, icc: float) -> float:
    return 1 + (m - 1) * icc


def required_trials(p0: float, delta: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Per-arm trials for two independent proportions (normal approximation)."""
    p1 = p0 - delta
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_power = stats.norm.ppf(power)
    numerator = (z_alpha + z_power) ** 2 * (p0 * (1 - p0) + p1 * (1 - p1))
    trials = float(numerator) / (p1 - p0) ** 2
    return math.ceil(trials)


def holm(pvalues: Sequence[float]) -> list[float]:
    m = len(pvalues)
    order = sorted(range(m), key=lambda index: pvalues[index])
    adjusted = [0.0] * m
    previous = 0.0
    for rank, index in enumerate(order, start=1):
        value = min(1.0, pvalues[index] * (m - rank + 1))
        previous = max(previous, value)
        adjusted[index] = previous
    return adjusted


def icc_oneway(groups: Sequence[Sequence[float]]) -> float:
    """One-way random-effects ICC(1) for balanced groups."""
    m = len(groups)
    sizes = [len(group) for group in groups]
    if m < 2 or min(sizes) < 2 or len(set(sizes)) != 1:
        raise ValueError("icc_oneway needs >=2 balanced groups of size >=2")
    n = sizes[0]
    grand = sum(sum(group) for group in groups) / (m * n)
    group_means = [sum(group) / n for group in groups]
    ss_between = n * sum((mean - grand) ** 2 for mean in group_means)
    ss_within = sum(
        (value - group_means[i]) ** 2 for i, group in enumerate(groups) for value in group
    )
    ms_between = ss_between / (m - 1)
    ms_within = ss_within / (m * (n - 1))
    denominator = ms_between + (n - 1) * ms_within
    if denominator == 0:
        return 0.0
    return (ms_between - ms_within) / denominator


def cluster_bootstrap_ci(
    trials: dict[str, list[bool]],
    stat_fn: Callable[[dict[str, list[bool]]], float],
    n_resamples: int = 1000,
    seed: int = 0,
    alpha: float = 0.05,
) -> tuple[float, float]:
    """Cluster bootstrap: resample whole tasks with replacement."""
    keys = list(trials)
    rng = random.Random(seed)
    values: list[float] = []
    for _ in range(n_resamples):
        sample: dict[str, list[bool]] = {}
        for index in range(len(keys)):
            key = keys[rng.randrange(len(keys))]
            sample[f"{key}#{index}"] = trials[key]
        values.append(stat_fn(sample))
    values.sort()
    lo = values[int((alpha / 2) * n_resamples)]
    hi = values[int((1 - alpha / 2) * n_resamples) - 1]
    return (lo, hi)


def paired_bootstrap_ci(
    diffs: Sequence[float], n_resamples: int = 1000, seed: int = 0, alpha: float = 0.05
) -> tuple[float, float]:
    values = list(diffs)
    rng = random.Random(seed)
    means: list[float] = []
    for _ in range(n_resamples):
        sample = [values[rng.randrange(len(values))] for _ in range(len(values))]
        means.append(sum(sample) / len(sample))
    means.sort()
    lo = means[int((alpha / 2) * n_resamples)]
    hi = means[int((1 - alpha / 2) * n_resamples) - 1]
    return (lo, hi)


def mcnemar(b: int, c: int) -> float:
    """Exact two-sided McNemar p-value from the two discordant cell counts."""
    total = b + c
    if total == 0:
        return 1.0
    return float(stats.binomtest(min(b, c), total, 0.5).pvalue)
