"""Scripted harness optimizer: propose -> accept on selection -> verify prediction."""

import random
from dataclasses import dataclass

from harnessops.optimizer import model as hmodel
from harnessops.optimizer.model import Task
from harnessops.optimizer.proposer import ProposerView, SplitStore, propose


@dataclass(frozen=True)
class RoundResult:
    round_index: int
    component: str
    delta: float
    predicted_family: str
    accepted: bool
    selection_gain: float
    prediction_verified: bool


def _family_success(
    harness: dict[str, float], tasks: list[Task], model_name: str, family: str
) -> float:
    members = [task for task in tasks if task.family == family]
    return sum(hmodel.task_probability(harness, family, model_name) for _ in members) / len(
        members
    )


def run_optimizer(
    store: SplitStore, *, model_name: str, rounds: int, seed: int, step: float = 0.1
) -> tuple[dict[str, float], list[RoundResult]]:
    view = ProposerView(store)
    selection = store.tasks("selection", role="evaluator")
    harness = dict(hmodel.HUMAN)
    history: list[RoundResult] = []
    for round_index in range(rounds):
        edit = propose(view, harness, model_name)
        candidate = dict(harness)
        candidate[edit.component] = min(1.0, candidate[edit.component] + step)
        base_selection = hmodel.success(harness, selection, model_name)
        candidate_selection = hmodel.success(candidate, selection, model_name)
        gain = candidate_selection - base_selection
        accepted = gain > 1e-12
        verified = False
        if accepted:
            before = {
                family: _family_success(harness, selection, model_name, family)
                for family in hmodel.FAMILIES
            }
            after = {
                family: _family_success(candidate, selection, model_name, family)
                for family in hmodel.FAMILIES
            }
            improvements = {family: after[family] - before[family] for family in hmodel.FAMILIES}
            others = [
                improvements[family]
                for family in hmodel.FAMILIES
                if family != edit.predicted_family
            ]
            verified = improvements[edit.predicted_family] > (sum(others) / len(others))
            harness = candidate
        history.append(
            RoundResult(
                round_index=round_index,
                component=edit.component,
                delta=edit.delta,
                predicted_family=edit.predicted_family,
                accepted=accepted,
                selection_gain=gain,
                prediction_verified=verified,
            )
        )
    return harness, history


def run_random(
    store: SplitStore, *, model_name: str, rounds: int, seed: int, step: float = 0.1
) -> tuple[dict[str, float], list[RoundResult]]:
    rng = random.Random(seed)
    selection = store.tasks("selection", role="evaluator")
    harness = dict(hmodel.HUMAN)
    history: list[RoundResult] = []
    for round_index in range(rounds):
        component = hmodel.COMPONENTS[rng.randrange(len(hmodel.COMPONENTS))]
        candidate = dict(harness)
        candidate[component] = min(1.0, candidate[component] + step)
        base_selection = hmodel.success(harness, selection, model_name)
        candidate_selection = hmodel.success(candidate, selection, model_name)
        gain = candidate_selection - base_selection
        accepted = gain > 1e-12
        if accepted:
            harness = candidate
        history.append(
            RoundResult(
                round_index=round_index,
                component=component,
                delta=step,
                predicted_family="-",
                accepted=accepted,
                selection_gain=gain,
                prediction_verified=False,
            )
        )
    return harness, history
