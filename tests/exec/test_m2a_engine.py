import os
from collections.abc import Iterator

import psycopg
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from harnessops.exec.engine import LeaseEngine
from harnessops.exec.simulator import MemoryStepStore, simulate
from harnessops.exec.strategies import CheckpointResume, RetryFromStart

DSN = os.environ.get(
    "HARNESSOPS_DSN",
    "host=localhost port=5432 dbname=harnessops user=harness password=harness",
)


@pytest.fixture()
def engine() -> Iterator[LeaseEngine]:
    try:
        eng = LeaseEngine(DSN)
        eng.setup()
    except psycopg.OperationalError:
        pytest.skip("Postgres not available")
    eng.reset()
    yield eng
    eng.reset()


# --- crash-point simulator (in-memory, fast) ---


@settings(max_examples=50, deadline=None)
@given(n=st.integers(min_value=1, max_value=8), crash_at=st.integers(min_value=0, max_value=7))
def test_s2_checkpoint_executes_each_step_once(n: int, crash_at: int) -> None:
    store = MemoryStepStore()
    result = simulate(store, CheckpointResume(), "run", list(range(n)), crash_at=crash_at)
    assert result.completed == list(range(n))
    assert result.executed == n


@settings(max_examples=50, deadline=None)
@given(n=st.integers(min_value=1, max_value=8), crash_at=st.integers(min_value=0, max_value=7))
def test_s1_retry_reworks_after_crash(n: int, crash_at: int) -> None:
    store = MemoryStepStore()
    result = simulate(store, RetryFromStart(), "run", list(range(n)), crash_at=crash_at)
    assert result.completed == list(range(n))
    assert result.executed >= n
    if 0 < crash_at < n:
        assert result.executed > n
    else:
        assert result.executed == n


def test_simulator_without_crash_executes_once() -> None:
    store = MemoryStepStore()
    result = simulate(store, CheckpointResume(), "run", [0, 1, 2])
    assert result.executed == 3
    assert result.completed == [0, 1, 2]
    assert result.crashed is False


# --- Postgres lease engine ---


def test_acquire_then_conflict(engine: LeaseEngine) -> None:
    engine.create_run("r")
    lease = engine.acquire("r", "worker-a", ttl_seconds=60)
    assert lease is not None
    assert lease.token == 1
    assert engine.acquire("r", "worker-b", ttl_seconds=60) is None


def test_expiry_allows_new_owner_and_bumps_token(engine: LeaseEngine) -> None:
    engine.create_run("r")
    first = engine.acquire("r", "worker-a", ttl_seconds=60)
    assert first is not None
    engine.expire("r")
    second = engine.acquire("r", "worker-b", ttl_seconds=60)
    assert second is not None
    assert second.token == first.token + 1


def test_renew_requires_matching_owner_and_token(engine: LeaseEngine) -> None:
    engine.create_run("r")
    lease = engine.acquire("r", "worker-a", ttl_seconds=60)
    assert lease is not None
    assert engine.renew("r", "worker-a", lease.token, ttl_seconds=60) is True
    assert engine.renew("r", "worker-a", lease.token + 1, ttl_seconds=60) is False
    assert engine.renew("r", "worker-b", lease.token, ttl_seconds=60) is False


def test_zombie_worker_writes_are_rejected(engine: LeaseEngine) -> None:
    engine.create_run("r")
    zombie = engine.acquire("r", "worker-a", ttl_seconds=60)
    assert zombie is not None
    engine.expire("r")
    active = engine.acquire("r", "worker-b", ttl_seconds=60)
    assert active is not None
    assert engine.record_step("r", 0, zombie.token) is False
    assert engine.record_step("r", 0, active.token) is True
    assert engine.completed_steps("r") == {0}


def test_completed_steps_resume_and_idempotent_record(engine: LeaseEngine) -> None:
    engine.create_run("r")
    lease = engine.acquire("r", "worker-a", ttl_seconds=60)
    assert lease is not None
    assert engine.record_step("r", 0, lease.token) is True
    assert engine.record_step("r", 1, lease.token) is True
    assert engine.record_step("r", 1, lease.token) is True
    assert engine.completed_steps("r") == {0, 1}
    pending = CheckpointResume().steps_to_run([0, 1, 2], engine.completed_steps("r"))
    assert pending == [2]


def test_postgres_store_drives_simulator(engine: LeaseEngine) -> None:
    engine.create_run("r")
    lease = engine.acquire("r", "worker", ttl_seconds=60)
    assert lease is not None
    result = simulate(
        engine, CheckpointResume(), "r", [0, 1, 2, 3], token=lease.token, crash_at=2
    )
    assert result.completed == [0, 1, 2, 3]
    assert result.executed == 4
