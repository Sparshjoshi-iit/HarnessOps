import os

import psycopg
import pytest

from harnessops.exec.engine import LeaseEngine

DSN = os.environ.get(
    "HARNESSOPS_DSN",
    "host=localhost port=5432 dbname=harnessops user=harness password=harness",
)


@pytest.fixture()
def engine() -> object:
    try:
        with psycopg.connect(DSN) as conn:
            conn.execute("select 1")
    except psycopg.OperationalError:
        pytest.skip("Postgres not available")
    instance = LeaseEngine(DSN)
    instance.setup()
    instance.reset()
    yield instance
    instance.reset()


def test_cancelled_run_rejects_steps(engine: LeaseEngine) -> None:
    engine.create_run("r")
    lease = engine.acquire("r", "worker", ttl_seconds=60)
    assert lease is not None
    engine.cancel("r")
    assert engine.is_cancelled("r") is True
    assert engine.record_step("r", 0, lease.token) is False
