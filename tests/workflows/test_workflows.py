from dataclasses import replace

from harnessops.workflows.executor import run_workflow
from harnessops.workflows.library import FAMILIES, SPLIT_VARIANTS, build_library
from harnessops.workflows.splits import verify_lock, write_lock
from harnessops.workflows.verifiers import forbidden_effects_absent, verify
from harnessops.world.models import ProviderContract
from harnessops.world.seed import seed_world
from harnessops.world.state import apply_payment


def test_library_has_at_least_30_and_all_families() -> None:
    library = build_library()
    assert len(library) >= 30
    assert {workflow.family for workflow in library} == set(FAMILIES)
    assert {workflow.split for workflow in library} == set(SPLIT_VARIANTS)


def test_verifier_passes_on_goal_and_fails_on_empty() -> None:
    workflow = next(w for w in build_library() if w.family == "invoice_payment")
    assert run_workflow(seed_world(1), workflow) is True
    assert verify(seed_world(1), workflow) is False


def test_forbidden_duplicate_effect_detected() -> None:
    workflow = next(w for w in build_library() if w.family == "invoice_payment")
    world = seed_world(1)
    invoice_id = workflow.params["invoice_id"]
    apply_payment(world, invoice_id, 1000, None, ProviderContract.NONE)
    apply_payment(world, invoice_id, 1000, None, ProviderContract.NONE)
    assert forbidden_effects_absent(world, workflow) is False


def test_splits_lock_detects_change(tmp_path: object) -> None:
    library = build_library()
    lock = tmp_path / "splits.lock"  # type: ignore[operator]
    write_lock(library, lock)
    assert verify_lock(library, lock) is True
    mutated = list(library)
    first = mutated[0]
    mutated[0] = replace(first, split="test" if first.split != "test" else "search")
    assert verify_lock(mutated, lock) is False


def test_repo_splits_lock_is_frozen() -> None:
    assert verify_lock(build_library()) is True
