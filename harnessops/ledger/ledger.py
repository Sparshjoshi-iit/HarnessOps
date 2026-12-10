"""Side-effect ledger: INTENT -> EFFECT/UNKNOWN with a stable idempotency key."""

import hashlib
import json
from typing import Any, Protocol

from harnessops.ledger.models import LedgerEntry, LedgerState


class LedgerStore(Protocol):
    def intent(
        self, key: str, run_id: str, step_id: int, natural_key: str, contract: str
    ) -> LedgerEntry: ...

    def get(self, key: str) -> LedgerEntry | None: ...

    def mark(
        self, key: str, state: LedgerState, result: str | None = None
    ) -> LedgerEntry: ...

    def entries(self) -> list[LedgerEntry]: ...


def compute_key(run_id: str, step_id: int, args: dict[str, Any]) -> str:
    """Stable idempotency key: hash of (run_id, step_id, canonical args)."""
    canonical = json.dumps(
        {"run_id": run_id, "step_id": step_id, "args": args},
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


class SideEffectLedger:
    """In-memory ledger for M2-B; each key maps to at most one entry."""

    def __init__(self) -> None:
        self._entries: dict[str, LedgerEntry] = {}

    def intent(
        self,
        key: str,
        run_id: str,
        step_id: int,
        natural_key: str,
        contract: str,
    ) -> LedgerEntry:
        entry = self._entries.get(key)
        if entry is not None:
            return entry
        entry = LedgerEntry(
            key=key,
            run_id=run_id,
            step_id=step_id,
            natural_key=natural_key,
            contract=contract,
        )
        self._entries[key] = entry
        return entry

    def get(self, key: str) -> LedgerEntry | None:
        return self._entries.get(key)

    def mark(self, key: str, state: LedgerState, result: str | None = None) -> LedgerEntry:
        entry = self._entries[key]
        entry.state = state
        entry.result = result
        return entry

    def entries(self) -> list[LedgerEntry]:
        return list(self._entries.values())
