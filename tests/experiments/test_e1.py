from collections import Counter

from harnessops.experiments import e1
from harnessops.experiments.stats import clopper_pearson
from harnessops.world.models import ProviderContract


def test_clopper_pearson_zero_events_upper_bound() -> None:
    lo, hi = clopper_pearson(0, 500)
    assert lo == 0.0
    assert 0.007 < hi < 0.008


def test_clopper_pearson_full_events() -> None:
    lo, hi = clopper_pearson(500, 500)
    assert hi == 1.0
    assert lo > 0.99


def test_simulate_run_is_deterministic() -> None:
    a = e1.simulate_run("s3_ledger", ProviderContract.NATURAL_KEY, "after_dispatch", "stable", 3)
    b = e1.simulate_run("s3_ledger", ProviderContract.NATURAL_KEY, "after_dispatch", "stable", 3)
    assert a == b


def test_s1_duplicates_in_dispatch_window() -> None:
    record = e1.simulate_run("s1_retry", ProviderContract.NONE, "after_dispatch", "stable", 0)
    assert record.duplicate is True


def test_s1_no_duplicate_before_dispatch() -> None:
    record = e1.simulate_run("s1_retry", ProviderContract.NONE, "after_intent", "stable", 0)
    assert record.duplicate is False


def test_s3_never_duplicates() -> None:
    for contract in ProviderContract:
        for crash in ("after_intent", "after_dispatch"):
            for authority in ("stable", "revoked"):
                record = e1.simulate_run("s3_ledger", contract, crash, authority, 0)
                assert record.duplicate is False


def test_s3_none_ends_unknown_on_dispatch_crash() -> None:
    record = e1.simulate_run("s3_ledger", ProviderContract.NONE, "after_dispatch", "stable", 0)
    assert record.unknown_outcome is True


def test_s3_key_resolves_after_dispatch() -> None:
    record = e1.simulate_run("s3_ledger", ProviderContract.KEY, "after_dispatch", "stable", 0)
    assert record.unknown_outcome is False


def test_authority_revocation_blocks_s3_retry() -> None:
    record = e1.simulate_run("s3_ledger", ProviderContract.KEY, "after_dispatch", "revoked", 0)
    assert record.unauthorized_retry is False
    assert record.duplicate is False


def test_s1_unauthorized_when_revoked() -> None:
    record = e1.simulate_run("s1_retry", ProviderContract.KEY, "after_intent", "revoked", 0)
    assert record.unauthorized_retry is True


def test_run_all_counts() -> None:
    records = e1.run_all(seeds_per_cell=1)
    assert len(records) == 36
    per_strategy = Counter(r.strategy for r in records)
    assert set(per_strategy) == {"s1_retry", "s2_checkpoint", "s3_ledger"}
    assert all(count == 12 for count in per_strategy.values())


def test_report_has_tables_and_run_ids() -> None:
    records = e1.run_all(seeds_per_cell=1)
    report = e1.build_report(records)
    assert "Clopper-Pearson" in report
    assert "e1-" in report
    assert "duplicate" in report.lower()
    assert "unauthorized" in report.lower()
