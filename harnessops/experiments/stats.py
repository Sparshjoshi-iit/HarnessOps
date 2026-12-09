"""Exact-binomial and comparison statistics for E1."""

from scipy import stats


def clopper_pearson(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Clopper-Pearson exact 95% interval for k successes in n trials."""
    if n <= 0:
        return (0.0, 1.0)
    lo = 0.0 if k <= 0 else float(stats.beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k >= n else float(stats.beta.ppf(1 - alpha / 2, k + 1, n - k))
    return (lo, hi)


def fisher_p(a: int, b: int, c: int, d: int) -> float:
    """Fisher exact p-value for a 2x2 table [[a, b], [c, d]]."""
    return float(stats.fisher_exact([[a, b], [c, d]])[1])


def mcnemar_p(b: int, c: int) -> float:
    """Exact two-sided McNemar p-value from the two discordant cell counts."""
    total = b + c
    if total == 0:
        return 1.0
    return float(stats.binomtest(min(b, c), total, 0.5).pvalue)
