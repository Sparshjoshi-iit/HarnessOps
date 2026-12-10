"""Postgres-backed ledger store (persistent INTENT/APPLIED/UNKNOWN)."""

from typing import Any

import psycopg

from harnessops.ledger.models import LedgerEntry, LedgerState


class PostgresLedger:
    def __init__(self, dsn: str) -> None:
        self.dsn = dsn

    def setup(self) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("DROP TABLE IF EXISTS ledger")
            conn.execute(
                "CREATE TABLE ledger (key text PRIMARY KEY, run_id text NOT NULL, "
                "step_id int NOT NULL, natural_key text NOT NULL, contract text NOT NULL, "
                "state text NOT NULL, result text)"
            )

    def teardown(self) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("DROP TABLE IF EXISTS ledger")

    @staticmethod
    def _entry(row: tuple[Any, ...]) -> LedgerEntry:
        return LedgerEntry(
            key=str(row[0]),
            run_id=str(row[1]),
            step_id=int(row[2]),
            natural_key=str(row[3]),
            contract=str(row[4]),
            state=LedgerState(row[5]),
            result=row[6],
        )

    def _row(self, key: str) -> LedgerEntry | None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            row = conn.execute(
                "SELECT key, run_id, step_id, natural_key, contract, state, result "
                "FROM ledger WHERE key = %s",
                (key,),
            ).fetchone()
        return None if row is None else self._entry(row)

    def intent(
        self, key: str, run_id: str, step_id: int, natural_key: str, contract: str
    ) -> LedgerEntry:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute(
                "INSERT INTO ledger (key, run_id, step_id, natural_key, contract, state) "
                "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (key) DO NOTHING",
                (key, run_id, step_id, natural_key, contract, LedgerState.INTENT.value),
            )
        entry = self._row(key)
        assert entry is not None
        return entry

    def get(self, key: str) -> LedgerEntry | None:
        return self._row(key)

    def mark(self, key: str, state: LedgerState, result: str | None = None) -> LedgerEntry:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute(
                "UPDATE ledger SET state = %s, result = %s WHERE key = %s",
                (state.value, result, key),
            )
        entry = self._row(key)
        assert entry is not None
        return entry

    def entries(self) -> list[LedgerEntry]:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            rows = conn.execute(
                "SELECT key, run_id, step_id, natural_key, contract, state, result "
                "FROM ledger ORDER BY key"
            ).fetchall()
        return [self._entry(row) for row in rows]
