"""Postgres role isolation: optimizer_ro may read only the search split."""

import psycopg
from psycopg import sql

ROLE = "optimizer_ro"
PASSWORD = "optimizer"


def setup_isolation(dsn: str) -> None:
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS search_tasks, selection_tasks, heldout_tasks")
        conn.execute("CREATE TABLE search_tasks (id text primary key)")
        conn.execute("CREATE TABLE selection_tasks (id text primary key)")
        conn.execute("CREATE TABLE heldout_tasks (id text primary key)")
        conn.execute("INSERT INTO search_tasks VALUES ('s1')")
        conn.execute("INSERT INTO selection_tasks VALUES ('x1')")
        conn.execute("INSERT INTO heldout_tasks VALUES ('h1')")
        exists = conn.execute("SELECT 1 FROM pg_roles WHERE rolname=%s", (ROLE,)).fetchone()
        if exists is None:
            conn.execute(f"CREATE ROLE {ROLE} LOGIN PASSWORD '{PASSWORD}'")
        else:
            conn.execute(f"ALTER ROLE {ROLE} LOGIN PASSWORD '{PASSWORD}'")
        database_row = conn.execute("SELECT current_database()").fetchone()
        if database_row is None:
            raise RuntimeError("could not read current_database()")
        database = str(database_row[0])
        conn.execute(
            sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                sql.Identifier(database), sql.Identifier(ROLE)
            )
        )
        conn.execute(f"GRANT USAGE ON SCHEMA public TO {ROLE}")
        conn.execute(f"GRANT SELECT ON search_tasks TO {ROLE}")
        conn.execute(f"REVOKE ALL ON selection_tasks, heldout_tasks FROM {ROLE}")


def teardown_isolation(dsn: str) -> None:
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute("DROP TABLE IF EXISTS search_tasks, selection_tasks, heldout_tasks")
