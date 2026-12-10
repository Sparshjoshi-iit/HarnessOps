"""Postgres-backed lease engine: runs, steps, leases and fencing tokens (ADR-001)."""

import time
from dataclasses import dataclass

import psycopg

_SCHEMA = [
    "CREATE TABLE IF NOT EXISTS runs ("
    "run_id text PRIMARY KEY, status text NOT NULL DEFAULT 'running')",
    "CREATE TABLE IF NOT EXISTS steps ("
    "run_id text NOT NULL, step_id int NOT NULL, PRIMARY KEY (run_id, step_id))",
    "CREATE TABLE IF NOT EXISTS leases ("
    "run_id text PRIMARY KEY, owner text NOT NULL, "
    "fencing_token bigint NOT NULL, expires_at timestamptz NOT NULL)",
]


@dataclass(frozen=True)
class Lease:
    run_id: str
    owner: str
    token: int
    expires_at: float


class LeaseEngine:
    """Lease-based durable engine on Postgres; a StepStore for the simulator."""

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn

    def setup(self) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            for stmt in _SCHEMA:
                conn.execute(stmt)

    def reset(self) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute("TRUNCATE runs, steps, leases")

    def create_run(self, run_id: str) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute(
                "INSERT INTO runs (run_id) VALUES (%s) ON CONFLICT (run_id) DO NOTHING",
                (run_id,),
            )

    def cancel(self, run_id: str) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute(
                "UPDATE runs SET status = 'cancelled' WHERE run_id = %s", (run_id,)
            )

    def is_cancelled(self, run_id: str) -> bool:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            row = conn.execute(
                "SELECT status FROM runs WHERE run_id = %s", (run_id,)
            ).fetchone()
        return row is not None and row[0] == "cancelled"

    def acquire(self, run_id: str, owner: str, ttl_seconds: float) -> Lease | None:
        expires = time.time() + ttl_seconds
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            row = conn.execute(
                "INSERT INTO leases (run_id, owner, fencing_token, expires_at) "
                "VALUES (%s, %s, 1, to_timestamp(%s)) "
                "ON CONFLICT (run_id) DO UPDATE SET "
                "owner = EXCLUDED.owner, "
                "fencing_token = leases.fencing_token + 1, "
                "expires_at = EXCLUDED.expires_at "
                "WHERE leases.expires_at < now() "
                "RETURNING owner, fencing_token, expires_at",
                (run_id, owner, expires),
            ).fetchone()
        if row is None:
            return None
        return Lease(
            run_id=run_id,
            owner=str(row[0]),
            token=int(row[1]),
            expires_at=float(row[2].timestamp()),
        )

    def renew(self, run_id: str, owner: str, token: int, ttl_seconds: float) -> bool:
        expires = time.time() + ttl_seconds
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            cur = conn.execute(
                "UPDATE leases SET expires_at = to_timestamp(%s) "
                "WHERE run_id = %s AND owner = %s AND fencing_token = %s",
                (expires, run_id, owner, token),
            )
            return cur.rowcount == 1

    def release(self, run_id: str, owner: str, token: int) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute(
                "DELETE FROM leases WHERE run_id = %s AND owner = %s AND fencing_token = %s",
                (run_id, owner, token),
            )

    def expire(self, run_id: str) -> None:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            conn.execute(
                "UPDATE leases SET expires_at = now() - interval '1 second' WHERE run_id = %s",
                (run_id,),
            )

    def completed_steps(self, run_id: str) -> set[int]:
        with psycopg.connect(self.dsn, autocommit=True) as conn:
            rows = conn.execute(
                "SELECT step_id FROM steps WHERE run_id = %s", (run_id,)
            ).fetchall()
        return {int(r[0]) for r in rows}

    def record_step(self, run_id: str, step_id: int, token: int) -> bool:
        with psycopg.connect(self.dsn) as conn:
            status_row = conn.execute(
                "SELECT status FROM runs WHERE run_id = %s", (run_id,)
            ).fetchone()
            if status_row is not None and status_row[0] == "cancelled":
                return False
            row = conn.execute(
                "SELECT fencing_token FROM leases WHERE run_id = %s FOR UPDATE",
                (run_id,),
            ).fetchone()
            if row is None or int(row[0]) != token:
                return False
            conn.execute(
                "INSERT INTO steps (run_id, step_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                (run_id, step_id),
            )
        return True
