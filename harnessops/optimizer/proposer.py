"""Proposer view (search-only, read-only) and a scripted proposer (no LLM)."""

from dataclasses import dataclass

from harnessops.optimizer.model import (
    COMPONENTS,
    FAMILIES,
    FAMILY_WEIGHTS,
    Task,
    task_probability,
)


class SplitStore:
    """Holds the frozen splits and enforces per-role access."""

    def __init__(self, splits: dict[str, list[Task]]) -> None:
        self._splits = splits

    def tasks(self, split: str, role: str) -> list[Task]:
        if role == "optimizer" and split != "search":
            raise PermissionError(f"optimizer may not read the {split} split")
        return list(self._splits[split])


class ProposerView:
    """Read-only view exposing only the search split to the optimizer."""

    def __init__(self, store: SplitStore) -> None:
        self._store = store

    def search_tasks(self) -> list[Task]:
        return self._store.tasks("search", role="optimizer")

    def selection_tasks(self) -> list[Task]:
        return self._store.tasks("selection", role="optimizer")

    def heldout_tasks(self) -> list[Task]:
        return self._store.tasks("heldout", role="optimizer")


@dataclass(frozen=True)
class Edit:
    component: str
    delta: float
    predicted_family: str
    text: str


def propose(view: ProposerView, harness: dict[str, float], model_name: str) -> Edit:
    """Propose a component edit using only search traces; state a predicted family."""
    tasks = view.search_tasks()
    family_success: dict[str, float] = {}
    for family in FAMILIES:
        members = [task for task in tasks if task.family == family]
        family_success[family] = sum(
            task_probability(harness, family, model_name) for _ in members
        ) / len(members)
    worst_family = min(FAMILIES, key=lambda family: (family_success[family], family))
    weights = FAMILY_WEIGHTS[worst_family]
    component = max(COMPONENTS, key=lambda name: weights[name])
    predicted_family = max(FAMILIES, key=lambda family: FAMILY_WEIGHTS[family][component])
    return Edit(
        component=component,
        delta=0.1,
        predicted_family=predicted_family,
        text=f"raise {component}; expect {predicted_family} to improve most",
    )
