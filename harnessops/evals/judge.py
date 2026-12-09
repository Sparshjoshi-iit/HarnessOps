"""Judge calibration: agreement (Cohen's kappa) and simple bias checks."""

from collections import Counter
from collections.abc import Sequence


def cohens_kappa(a: Sequence[str], b: Sequence[str]) -> float:
    if len(a) != len(b) or not a:
        raise ValueError("label sequences must be non-empty and equal length")
    n = len(a)
    observed = sum(1 for x, y in zip(a, b, strict=True) if x == y) / n
    counts_a = Counter(a)
    counts_b = Counter(b)
    expected = (
        sum(counts_a[label] * counts_b[label] for label in set(counts_a) | set(counts_b))
        / (n * n)
    )
    if expected == 1.0:
        return 1.0
    return (observed - expected) / (1 - expected)


def bias_by_group(scores: dict[str, list[float]]) -> dict[str, float]:
    return {group: sum(values) / len(values) for group, values in scores.items()}
