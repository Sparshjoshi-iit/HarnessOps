"""Workflow spec, library, verifiers and frozen splits (O3)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Workflow:
    task_id: str
    family: str
    variant: int
    split: str
    params: dict[str, str]
