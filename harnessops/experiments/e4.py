"""E4 evolution comparison: human vs optimizer vs random edits (prereg e3e4-prereg-v1)."""

import json
from pathlib import Path
from typing import Any, cast

from harnessops.optimizer import model as hmodel
from harnessops.optimizer.optimizer import run_optimizer, run_random
from harnessops.optimizer.proposer import SplitStore

RESULTS_DIR = Path("docs/results")
RUNS_PATH = RESULTS_DIR / "E4-runs.json"
REPORT_PATH = RESULTS_DIR / "E4.md"
PREREG_TAG = "e3e4-prereg-v1"


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def run_e4(rounds: int = 5, seeds: tuple[int, ...] = (0, 1, 2)) -> dict[str, Any]:
    store = SplitStore(hmodel.make_tasks())
    splits = {
        name: store.tasks(name, role="evaluator") for name in ("search", "selection", "heldout")
    }
    human = {
        name: hmodel.success(hmodel.HUMAN, tasks, "model-a") for name, tasks in splits.items()
    }
    opt_dev: list[float] = []
    opt_sel: list[float] = []
    opt_ho: list[float] = []
    rnd_dev: list[float] = []
    rnd_sel: list[float] = []
    rnd_ho: list[float] = []
    predictions = 0
    verified = 0
    failed: list[str] = []
    for seed in seeds:
        optimized, history = run_optimizer(
            store, model_name="model-a", rounds=rounds, seed=seed
        )
        opt_dev.append(hmodel.success(optimized, splits["search"], "model-a") - human["search"])
        opt_sel.append(
            hmodel.success(optimized, splits["selection"], "model-a") - human["selection"]
        )
        opt_ho.append(hmodel.success(optimized, splits["heldout"], "model-a") - human["heldout"])
        for item in history:
            if item.accepted:
                predictions += 1
                if item.prediction_verified:
                    verified += 1
                else:
                    failed.append(
                        f"seed {seed} round {item.round_index}: predicted "
                        f"{item.predicted_family} did not improve most"
                    )
        randomized, _ = run_random(store, model_name="model-a", rounds=rounds, seed=seed)
        rnd_dev.append(hmodel.success(randomized, splits["search"], "model-a") - human["search"])
        rnd_sel.append(
            hmodel.success(randomized, splits["selection"], "model-a") - human["selection"]
        )
        rnd_ho.append(hmodel.success(randomized, splits["heldout"], "model-a") - human["heldout"])
    return {
        "seeds": list(seeds),
        "rounds": rounds,
        "human": human,
        "optimizer": {
            "search_gain": _mean(opt_dev),
            "selection_gain": _mean(opt_sel),
            "heldout_gain": _mean(opt_ho),
            "gap": _mean(opt_dev) - _mean(opt_ho),
            "prediction_hit_rate": (verified / predictions) if predictions else 0.0,
            "failed_predictions": failed,
        },
        "random": {
            "search_gain": _mean(rnd_dev),
            "selection_gain": _mean(rnd_sel),
            "heldout_gain": _mean(rnd_ho),
            "gap": _mean(rnd_dev) - _mean(rnd_ho),
        },
    }


def build_report(result: dict[str, Any]) -> str:
    opt = result["optimizer"]
    rnd = result["random"]
    human = result["human"]
    lines = [
        "# E4 — Evolution (human vs optimizer vs random edits)",
        "",
        f"Preregistration: `{PREREG_TAG}`. Scripted model (no LLM). "
        f"Seeds: {result['seeds']}, rounds: {result['rounds']}.",
        "",
        f"Human baseline: search {human['search']:.3f}, selection {human['selection']:.3f}, "
        f"held-out {human['heldout']:.3f}.",
        "",
        "| Arm | search gain | selection gain | held-out gain | gap (search - held-out) |",
        "|---|---|---|---|---|",
        f"| optimizer | {opt['search_gain']:.3f} | {opt['selection_gain']:.3f} | "
        f"{opt['heldout_gain']:.3f} | {opt['gap']:.3f} |",
        f"| random edits | {rnd['search_gain']:.3f} | {rnd['selection_gain']:.3f} | "
        f"{rnd['heldout_gain']:.3f} | {rnd['gap']:.3f} |",
        "",
        f"Optimizer prediction hit rate: {opt['prediction_hit_rate']:.1%}.",
        "",
        "## Failed predictions",
        "",
    ]
    if opt["failed_predictions"]:
        lines += [f"- {item}" for item in opt["failed_predictions"]]
    else:
        lines.append("- none")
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
        result = run_e4()
        save_runs(result)
        print(f"wrote E4 result to {RUNS_PATH.as_posix()}")
        return 0
    if command == "reproduce":
        result = load_runs()
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(build_report(result), encoding="utf-8")
        print(f"regenerated {REPORT_PATH.as_posix()}")
        return 0
    print("usage: python -m harnessops.experiments.e4 [run|reproduce]")
    return 2


if __name__ == "__main__":
    import sys

    raise SystemExit(main(sys.argv[1:]))
