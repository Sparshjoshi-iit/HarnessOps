"""E3 transfer and component-ablation experiment (preregistration e3e4-prereg-v1)."""

import json
from pathlib import Path
from typing import Any, cast

from harnessops.optimizer import model as hmodel
from harnessops.optimizer.optimizer import run_optimizer
from harnessops.optimizer.proposer import SplitStore

RESULTS_DIR = Path("docs/results")
RUNS_PATH = RESULTS_DIR / "E3-runs.json"
REPORT_PATH = RESULTS_DIR / "E3.md"
PREREG_TAG = "e3e4-prereg-v1"
COMPONENTS = hmodel.COMPONENTS


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def run_e3(rounds: int = 5, seeds: tuple[int, ...] = (0, 1, 2)) -> dict[str, Any]:
    store = SplitStore(hmodel.make_tasks())
    heldout = store.tasks("heldout", role="evaluator")
    advantage_a: list[float] = []
    advantage_b: list[float] = []
    retained: list[float] = []
    retune_gain: list[float] = []
    ablation_loss_a: dict[str, list[float]] = {component: [] for component in COMPONENTS}
    ablation_loss_b: dict[str, list[float]] = {component: [] for component in COMPONENTS}
    for seed in seeds:
        tuned, _ = run_optimizer(store, model_name="model-a", rounds=rounds, seed=seed)
        human_a = hmodel.success(hmodel.HUMAN, heldout, "model-a")
        tuned_a = hmodel.success(tuned, heldout, "model-a")
        human_b = hmodel.success(hmodel.HUMAN, heldout, "model-b")
        tuned_b = hmodel.success(tuned, heldout, "model-b")
        advantage_a.append(tuned_a - human_a)
        advantage_b.append(tuned_b - human_b)
        retained.append((tuned_b - human_b) / (tuned_a - human_a) if tuned_a > human_a else 0.0)
        retuned, _ = run_optimizer(store, model_name="model-b", rounds=rounds, seed=seed)
        retune_gain.append(hmodel.success(retuned, heldout, "model-b") - human_b)
        for component in COMPONENTS:
            ablated = dict(tuned)
            ablated[component] = hmodel.HUMAN[component]
            ablation_loss_a[component].append(
                tuned_a - hmodel.success(ablated, heldout, "model-a")
            )
            ablation_loss_b[component].append(
                tuned_b - hmodel.success(ablated, heldout, "model-b")
            )
    return {
        "seeds": list(seeds),
        "rounds": rounds,
        "advantage_a": _mean(advantage_a),
        "advantage_b": _mean(advantage_b),
        "retained": _mean(retained),
        "retune_gain": _mean(retune_gain),
        "retune_rounds": rounds,
        "ablation": {
            component: {
                "loss_a": _mean(ablation_loss_a[component]),
                "loss_b": _mean(ablation_loss_b[component]),
            }
            for component in COMPONENTS
        },
    }


def build_report(result: dict[str, Any]) -> str:
    ablation = result["ablation"]
    lines = [
        "# E3 — Transfer and component ablation",
        "",
        f"Preregistration: `{PREREG_TAG}`. Scripted model (no LLM). "
        f"Seeds: {result['seeds']}, rounds: {result['rounds']}.",
        "",
        f"- Tuned on model-a: held-out advantage {float(result['advantage_a']):.3f}.",
        f"- Unchanged on model-b: held-out advantage {float(result['advantage_b']):.3f}; "
        f"retained {float(result['retained']):.1%}.",
        f"- Retune on model-b: gain {float(result['retune_gain']):.3f} over "
        f"{result['retune_rounds']} rounds.",
        "",
        "## Component ablation (loss when reverted to the human value)",
        "",
        "| Component | loss on model-a | loss on model-b |",
        "|---|---|---|",
    ]
    for component in COMPONENTS:
        values = ablation[component]
        lines.append(f"| {component} | {values['loss_a']:.3f} | {values['loss_b']:.3f} |")
    return "\n".join(lines) + "\n"


def save_runs(result: dict[str, Any], path: Path = RUNS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"prereg_tag": PREREG_TAG, "result": result}
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_runs(path: Path = RUNS_PATH) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return cast(dict[str, Any], payload["result"])


def main(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    if command == "run":
        result = run_e3()
        save_runs(result)
        print(f"wrote E3 result to {RUNS_PATH.as_posix()}")
        return 0
    if command == "reproduce":
        result = load_runs()
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(build_report(result), encoding="utf-8")
        print(f"regenerated {REPORT_PATH.as_posix()}")
        return 0
    print("usage: python -m harnessops.experiments.e3 [run|reproduce]")
    return 2


if __name__ == "__main__":
    import sys

    raise SystemExit(main(sys.argv[1:]))
