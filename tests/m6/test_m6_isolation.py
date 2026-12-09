import os

import psycopg
import pytest

from harnessops.optimizer.isolation import setup_isolation, teardown_isolation

DSN = os.environ.get(
    "HARNESSOPS_DSN",
    "host=localhost port=5432 dbname=harnessops user=harness password=harness",
)
RO_DSN = "host=localhost port=5432 dbname=harnessops user=optimizer_ro password=optimizer"


@pytest.fixture()
def isolated() -> object:
    try:
        with psycopg.connect(DSN) as conn:
            conn.execute("select 1")
    except psycopg.OperationalError:
        pytest.skip("Postgres not available")
    setup_isolation(DSN)
    yield
    teardown_isolation(DSN)


def test_optimizer_role_reads_search_but_not_selection_or_heldout(isolated: object) -> None:
    with psycopg.connect(RO_DSN) as conn:
        rows = conn.execute("SELECT id FROM search_tasks").fetchall()
    assert rows == [("s1",)]
    for table in ("selection_tasks", "heldout_tasks"):
        with (
            pytest.raises(psycopg.errors.InsufficientPrivilege),
            psycopg.connect(RO_DSN) as conn,
        ):
            conn.execute(f"SELECT id FROM {table}").fetchall()
