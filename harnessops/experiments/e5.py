"""E5 cost-frontier experiment (preregistration e56-prereg-v1); scripted, no paid calls."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from harnessops.gateway.pricing import Price, PriceTable

RESULTS_DIR = Path("docs/results")
RUNS_PATH = RESULTS_DIR / "E5-runs.json"
REPORT_PATH = RESULTS_DIR / "E5.md"
PREREG_TAG = "e56-prereg-v1"

_TABLE = PriceTable(
    {
        "small": Price("2026-12-09", 0.15, 0.60),
        "large": Price("2026-12-09", 3.0, 15.0),
    }
)


@dataclass(frozen=True)
class Config:
    name: str
    model: str
    success: float
    tokens: int
    cost_usd: float


def _configs() -> list[Config]:
    small = _TABLE.cost("small", 400, 100)
    large = _TABLE.cost("large", 1200, 300)
    return [
        Config("single_small", "small", 0.70, 500, small),
        Config("single_large", "large", 0.85, 1500, large),
        Config("cascade", "mixed", 0.80, 800, 0.7 * small + 0.3 * large),
        Config("router", "mixed", 0.82, 900, 0.75 * small + 0.25 * large),
        Config("cache", "small", 0.70, 250, small * 0.5),
        Config("code_style_tool", "small", 0.78, 700, small * 1.3),
        Config("deterministic_controls", "small", 0.83, 650, small * 1.2),
    ]


def _pareto(rows: list[dict[str, Any]]) -> list[str]:
    frontier: list[str] = []
    for row in rows:
        dominated = any(
            other["dollars_per_success"] <= row["dollars_per_success"]
            and other["success"] >= row["success"]
            and (
                other["dollars_per_success"] < row["dollars_per_success"]
                or other["success"] > row["success"]
            )
            for other in rows
            if other is not row
        )
        if not dominated:
            frontier.append(str(row["name"]))
    return frontier


def run_e5() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for config in _configs():
        rows.append(
            {
                "name": config.name,
                "model": config.model,
                "success": config.success,
                "tokens_per_success": config.tokens / config.success,
                "dollars_per_success": config.cost_usd / config.success,
            }
        )
    rows.sort(key=lambda row: row["dollars_per_success"])
    return {"prereg_tag": PREREG_TAG, "configs": rows, "pareto": _pareto(rows)}


def build_report(result: dict[str, Any]) -> str:
    lines = [
        "# E5 — Cost frontier",
        "",
        f"Preregistration: `{PREREG_TAG}`. Scripted configurations (no LLM, no paid calls).",
        "",
        "| Config | Model | success | tokens / success | $ / success |",
        "|---|---|---|---|---|",
    ]
    for row in result["configs"]:
        lines.append(
            f"| {row['name']} | {row['model']} | {row['success']:.2f} | "
            f"{row['tokens_per_success']:.0f} | {row['dollars_per_success']:.3e} |"
        )
    lines += ["", f"Pareto frontier: {', '.join(result['pareto'])}."]
    return "\n".join(lines) + "\n"


def save_runs(result: dict[str, Any], path: Path = RUNS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")


def load_runs(path: Path = RUNS_PATH) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))


def main(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    if command == "run":
        result = run_e5()
        save_runs(result)
        print(f"wrote E5 result to {RUNS_PATH.as_posix()}")
        return 0
    if command == "reproduce":
        result = load_runs()
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(build_report(result), encoding="utf-8")
        print(f"regenerated {REPORT_PATH.as_posix()}")
        return 0
    print("usage: python -m harnessops.experiments.e5 [run|reproduce]")
    return 2


if __name__ == "__main__":
    import sys

    raise SystemExit(main(sys.argv[1:]))
