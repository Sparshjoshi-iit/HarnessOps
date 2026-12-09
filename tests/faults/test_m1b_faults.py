from harnessops.faults.injector import FaultInjector
from harnessops.faults.models import FaultKind, FaultRates


def _only(**kwargs: float) -> FaultRates:
    base = {
        "latency": 0.0,
        "rate_limit": 0.0,
        "server_error": 0.0,
        "duplicate_delivery": 0.0,
        "partial_write": 0.0,
        "schema_drift": 0.0,
        "worker_kill": 0.0,
    }
    base.update(kwargs)
    return FaultRates(**base)


def test_same_seed_same_schedule() -> None:
    injector = FaultInjector()
    assert injector.schedule(123, "run-a", 200) == injector.schedule(123, "run-a", 200)


def test_replay_regenerates_identical_schedule() -> None:
    original = FaultInjector().schedule(7, "run-x", 100)
    replay = FaultInjector().schedule(7, "run-x", 100)
    assert original == replay


def test_fault_for_matches_schedule() -> None:
    injector = FaultInjector()
    schedule = injector.schedule(5, "r", 50)
    assert [injector.fault_for(5, "r", i) for i in range(50)] == schedule


def test_different_seed_changes_schedule() -> None:
    injector = FaultInjector()
    assert injector.schedule(1, "r", 200) != injector.schedule(2, "r", 200)


def test_different_run_id_changes_schedule() -> None:
    injector = FaultInjector()
    assert injector.schedule(1, "a", 200) != injector.schedule(1, "b", 200)


def test_zero_rates_produce_no_faults() -> None:
    injector = FaultInjector(_only())
    assert all(fault is None for fault in injector.schedule(9, "r", 100))


def test_all_fault_kinds_are_reachable() -> None:
    injector = FaultInjector(
        _only(
            latency=0.2,
            rate_limit=0.1,
            server_error=0.1,
            duplicate_delivery=0.1,
            partial_write=0.1,
            schema_drift=0.1,
            worker_kill=0.1,
        )
    )
    kinds = {f.kind for f in injector.schedule(42, "observer", 2000) if f is not None}
    assert kinds == set(FaultKind)


def test_latency_parameters_are_bounded() -> None:
    injector = FaultInjector(_only(latency=1.0))
    spec = injector.fault_for(1, "r", 0)
    assert spec is not None
    assert spec.kind is FaultKind.LATENCY
    assert 50 <= spec.latency_ms <= 500


def test_error_status_codes() -> None:
    rate_limited = FaultInjector(_only(rate_limit=1.0)).fault_for(1, "r", 0)
    server_error = FaultInjector(_only(server_error=1.0)).fault_for(1, "r", 0)
    assert rate_limited is not None and rate_limited.status_code == 429
    assert server_error is not None and server_error.status_code == 500
