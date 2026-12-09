"""Append-only effect oracle: ground truth for what actually happened.

The oracle is deliberately never mounted on the agent-facing FastAPI apps.
Verifiers and tests read it; the mock world's HTTP API cannot.
"""

from harnessops.world.models import EffectKind, EffectRecord


class EffectOracle:
    """An append-only list of applied effects."""

    def __init__(self) -> None:
        self._records: list[EffectRecord] = []

    def record(
        self,
        kind: EffectKind,
        natural_key: str,
        idempotency_key: str | None = None,
        detail: str = "",
    ) -> EffectRecord:
        rec = EffectRecord(
            seq=len(self._records),
            kind=kind,
            natural_key=natural_key,
            idempotency_key=idempotency_key,
            detail=detail,
        )
        self._records.append(rec)
        return rec

    def records(self) -> list[EffectRecord]:
        return list(self._records)

    def count(
        self,
        kind: EffectKind | None = None,
        natural_key: str | None = None,
        idempotency_key: str | None = None,
    ) -> int:
        return sum(
            1
            for r in self._records
            if (kind is None or r.kind == kind)
            and (natural_key is None or r.natural_key == natural_key)
            and (idempotency_key is None or r.idempotency_key == idempotency_key)
        )
