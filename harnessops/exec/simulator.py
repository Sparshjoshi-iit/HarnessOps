"""Crash-point simulator working over any StepStore (in-memory or Postgres)."""

from dataclasses import dataclass
from typing import Protocol

from harnessops.exec.strategies import RecoveryStrategy


class StepStore(Protocol):
    def completed_steps(self, run_id: str) -> set[int]: ...

    def record_step(self, run_id: str, step_id: int, token: int) -> bool: ...


class MemoryStepStore:
    """In-memory StepStore for fast, deterministic simulations."""

    def __init__(self) -> None:
        self._done: dict[str, set[int]] = {}

    def completed_steps(self, run_id: str) -> set[int]:
        return set(self._done.get(run_id, set()))

    def record_step(self, run_id: str, step_id: int, token: int) -> bool:
        self._done.setdefault(run_id, set()).add(step_id)
        return True


@dataclass(frozen=True)
class SimResult:
    executed: int
    completed: list[int]
    attempts: int
    crashed: bool
    rejected: bool = False


def simulate(
    store: StepStore,
    strategy: RecoveryStrategy,
    run_id: str,
    all_steps: list[int],
    *,
    token: int = 1,
    crash_at: int | None = None,
) -> SimResult:
    """Run all steps, crashing once after ``crash_at`` executed steps, then resume."""
    target = set(all_steps)
    executed = 0
    attempts = 0
    crashed = False
    crash_pending = crash_at
    guard = 4 * len(all_steps) + 10
    while store.completed_steps(run_id) != target:
        attempts += 1
        if attempts > guard:
            break
        pending = strategy.steps_to_run(all_steps, store.completed_steps(run_id))
        interrupted = False
        for step in pending:
            if crash_pending is not None and executed >= crash_pending:
                crash_pending = None
                crashed = True
                interrupted = True
                break
            if not store.record_step(run_id, step, token):
                return SimResult(
                    executed, sorted(store.completed_steps(run_id)), attempts, crashed, True
                )
            executed += 1
        if not interrupted:
            break
    return SimResult(executed, sorted(store.completed_steps(run_id)), attempts, crashed)
