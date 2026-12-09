import pytest

from harnessops.ledger.ledger import SideEffectLedger, compute_key
from harnessops.ledger.models import LedgerState
from harnessops.ledger.runner import LedgerRunner
from harnessops.world.models import EffectKind, ProviderContract
from harnessops.world.seed import seed_world


def _effects(world: object, natural_key: str = "inv-0") -> int:
    return world.oracle.count(kind=EffectKind.PAYMENT, natural_key=natural_key)  # type: ignore[attr-defined]


def test_compute_key_is_deterministic_and_arg_sensitive() -> None:
    a = compute_key("run", 0, {"invoice_id": "inv-0", "amount_cents": 500})
    b = compute_key("run", 0, {"amount_cents": 500, "invoice_id": "inv-0"})
    c = compute_key("run", 1, {"invoice_id": "inv-0", "amount_cents": 500})
    assert a == b
    assert a != c


@pytest.mark.parametrize("contract", list(ProviderContract))
@pytest.mark.parametrize("crash", ["none", "after_intent", "after_dispatch"])
def test_s3_never_duplicates_effects(contract: ProviderContract, crash: str) -> None:
    world = seed_world(1)
    runner = LedgerRunner(world, SideEffectLedger(), contract)
    runner.attempt("run", 0, "inv-0", 500, crash_at=crash)
    runner.resume("run", 0, "inv-0", 500)
    assert _effects(world) <= 1


@pytest.mark.parametrize("crash", ["after_intent", "after_dispatch"])
def test_non_idempotent_tool_ends_unknown(crash: str) -> None:
    world = seed_world(1)
    runner = LedgerRunner(world, SideEffectLedger(), ProviderContract.NONE)
    runner.attempt("run", 0, "inv-0", 500, crash_at=crash)
    outcome = runner.resume("run", 0, "inv-0", 500)
    assert outcome.state is LedgerState.UNKNOWN
    assert _effects(world) <= 1


def test_key_contract_resolves_after_crash_by_idempotent_redispatch() -> None:
    world = seed_world(1)
    runner = LedgerRunner(world, SideEffectLedger(), ProviderContract.KEY)
    runner.attempt("run", 0, "inv-0", 500, crash_at="after_dispatch")
    outcome = runner.resume("run", 0, "inv-0", 500)
    assert outcome.state is LedgerState.APPLIED
    assert outcome.retried is True
    assert _effects(world) == 1


def test_natural_key_contract_reconciles_without_redispatch() -> None:
    world = seed_world(1)
    runner = LedgerRunner(world, SideEffectLedger(), ProviderContract.NATURAL_KEY)
    runner.attempt("run", 0, "inv-0", 500, crash_at="after_dispatch")
    outcome = runner.resume("run", 0, "inv-0", 500)
    assert outcome.state is LedgerState.APPLIED
    assert outcome.reconciled is True
    assert outcome.retried is False
    assert _effects(world) == 1


def test_authority_revalidation_blocks_retry() -> None:
    world = seed_world(1)
    allowed = {"v": True}
    runner = LedgerRunner(
        world, SideEffectLedger(), ProviderContract.KEY, authorize=lambda: allowed["v"]
    )
    runner.attempt("run", 0, "inv-0", 500, crash_at="after_dispatch")
    allowed["v"] = False
    outcome = runner.resume("run", 0, "inv-0", 500)
    assert outcome.state is LedgerState.UNKNOWN
    assert outcome.retried is False
    assert _effects(world) == 1


def test_happy_path_is_applied_once() -> None:
    world = seed_world(1)
    runner = LedgerRunner(world, SideEffectLedger(), ProviderContract.KEY)
    outcome = runner.attempt("run", 0, "inv-0", 500)
    assert outcome.state is LedgerState.APPLIED
    assert _effects(world) == 1
    # a second resume is a no-op
    again = runner.resume("run", 0, "inv-0", 500)
    assert again.state is LedgerState.APPLIED
    assert _effects(world) == 1
