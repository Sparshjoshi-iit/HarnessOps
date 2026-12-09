"""Deterministic evaluation summary and report rendering."""

from harnessops.evals.metrics import pass_at_1, pass_hat_k


def summarize(
    trials: dict[str, list[bool]], ks: tuple[int, ...] = (1, 2, 4, 8)
) -> dict[str, float]:
    summary: dict[str, float] = {"pass@1": pass_at_1(trials)}
    for k in ks:
        summary[f"pass@{k}"] = pass_hat_k(trials, k)
    return summary


def render_summary(summary: dict[str, float]) -> str:
    lines = ["# Evaluation summary", ""]
    for key in sorted(summary):
        lines.append(f"- {key}: {summary[key]:.4f}")
    return "\n".join(lines) + "\n"
