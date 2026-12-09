"""Ledger models: states and entries for the side-effect ledger (ADR-002)."""

from enum import StrEnum

from pydantic import BaseModel


class LedgerState(StrEnum):
    INTENT = "intent"
    APPLIED = "applied"
    NOT_APPLIED = "not_applied"
    UNKNOWN = "unknown"


class LedgerEntry(BaseModel):
    key: str
    run_id: str
    step_id: int
    natural_key: str
    contract: str
    state: LedgerState = LedgerState.INTENT
    result: str | None = None
