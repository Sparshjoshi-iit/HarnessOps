"""Frozen split protocol: hash the task->split mapping in a lock file (ADR-008)."""

import hashlib
import json
from collections.abc import Sequence
from pathlib import Path

from harnessops.workflows.spec import Workflow

LOCK_PATH = Path("splits.lock")


def splits_payload(workflows: Sequence[Workflow]) -> dict[str, str]:
    return {workflow.task_id: workflow.split for workflow in workflows}


def splits_hash(workflows: Sequence[Workflow]) -> str:
    canonical = json.dumps(
        splits_payload(workflows), sort_keys=True, separators=(",", ":")
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


def write_lock(workflows: Sequence[Workflow], path: Path = LOCK_PATH) -> None:
    payload = {"hash": splits_hash(workflows), "splits": splits_payload(workflows)}
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def verify_lock(workflows: Sequence[Workflow], path: Path = LOCK_PATH) -> bool:
    if not path.exists():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    matches_hash = data.get("hash") == splits_hash(workflows)
    matches_splits = data.get("splits") == splits_payload(workflows)
    return bool(matches_hash and matches_splits)
