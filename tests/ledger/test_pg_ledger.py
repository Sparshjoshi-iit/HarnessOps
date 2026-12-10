import os

import psycopg
import pytest

from harnessops.ledger.models import LedgerState
from harnessops.ledger.pg import PostgresLedger

DSN = os.environ.get(
    "HARNESSOPS_DSN",
    "host=localhost port=5432 dbname=harnessops user=harness password=harness",
)


@pytest.fixture()
def ledger() -> object:
    try:
        with psycopg.connect(DSN) as conn:
            conn.execute("select 1")
    except psycopg.OperationalError:
        pytest.skip("Postgres not available")
    store = PostgresLedger(DSN)
    store.setup()
    yield store
    store.teardown()


def test_intent_mark_and_persist(ledger: PostgresLedger) -> None:
    entry = ledger.intent("k1", "run", 0, "inv-0", "key")
    assert entry.state is LedgerState.INTENT
    ledger.mark("k1", LedgerState.APPLIED, "ok")
    fresh = PostgresLedger(DSN)
    stored = fresh.get("k1")
    assert stored is not None
    assert stored.state is LedgerState.APPLIED
    assert len(fresh.entries()) == 1
