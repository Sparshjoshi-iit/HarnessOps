"""Scripted harness-quality model, tasks and frozen splits (no LLM)."""

from dataclasses import dataclass

COMPONENTS = ("prompt", "tools", "middleware", "memory")
HUMAN: dict[str, float] = {"prompt": 0.5, "tools": 0.4, "middleware": 0.3, "memory": 0.2}
BASE = 0.20
MODEL_FACTOR = {"model-a": 1.0, "model-b": 0.8, "model-c": 0.6}
FAMILIES = ("vendor_onboarding", "invoice_matching", "access_requests", "incident_triage")
FAMILY_WEIGHTS = {
    "vendor_onboarding": {"prompt": 0.25, "tools": 0.40, "middleware": 0.20, "memory": 0.15},
    "invoice_matching": {"prompt": 0.40, "tools": 0.30, "middleware": 0.20, "memory": 0.10},
    "access_requests": {"prompt": 0.15, "tools": 0.30, "middleware": 0.45, "memory": 0.10},
    "incident_triage": {"prompt": 0.15, "tools": 0.30, "middleware": 0.25, "memory": 0.30},
}
SPLIT_VARIANTS = {
    "search": (0, 1, 2, 3),
    "selection": (4, 5, 6),
    "heldout": (7, 8),
    "test": (9,),
}


@dataclass(frozen=True)
class Task:
    task_id: str
    family: str
    variant: int


def make_tasks() -> dict[str, list[Task]]:
    splits: dict[str, list[Task]] = {name: [] for name in SPLIT_VARIANTS}
    for family in FAMILIES:
        for split, variants in SPLIT_VARIANTS.items():
            for variant in variants:
                splits[split].append(Task(f"{family}-v{variant}", family, variant))
    return splits


def task_probability(harness: dict[str, float], family: str, model_name: str) -> float:
    factor = MODEL_FACTOR[model_name]
    weights = FAMILY_WEIGHTS[family]
    score = BASE + factor * sum(weights[component] * harness[component] for component in COMPONENTS)
    return min(max(score, 0.0), 0.99)


def success(harness: dict[str, float], tasks: list[Task], model_name: str) -> float:
    return sum(task_probability(harness, task.family, model_name) for task in tasks) / len(tasks)
