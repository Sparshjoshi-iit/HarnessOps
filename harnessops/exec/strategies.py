"""Recovery strategies behind one interface (E1 arms S1 and S2)."""

from typing import Protocol


class RecoveryStrategy(Protocol):
    name: str

    def steps_to_run(self, all_steps: list[int], completed: set[int]) -> list[int]:
        """Return the steps this strategy would execute next."""
        ...


class RetryFromStart:
    """S1: retry the whole run from the start; ignores checkpoints."""

    name = "s1_retry"

    def steps_to_run(self, all_steps: list[int], completed: set[int]) -> list[int]:
        return list(all_steps)


class CheckpointResume:
    """S2: resume from the first incomplete step; skip completed steps."""

    name = "s2_checkpoint"

    def steps_to_run(self, all_steps: list[int], completed: set[int]) -> list[int]:
        return [step for step in all_steps if step not in completed]
