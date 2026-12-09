import pytest

from harnessops.optimizer import model as hmodel
from harnessops.optimizer.optimizer import run_optimizer, run_random
from harnessops.optimizer.proposer import ProposerView, SplitStore


def _store() -> SplitStore:
    return SplitStore(hmodel.make_tasks())


def test_view_exposes_search_only() -> None:
    view = ProposerView(_store())
    assert view.search_tasks()
    with pytest.raises(PermissionError):
        view.selection_tasks()
    with pytest.raises(PermissionError):
        view.heldout_tasks()


def test_optimizer_improves_selection_and_heldout() -> None:
    store = _store()
    harness, history = run_optimizer(store, model_name="model-a", rounds=5, seed=0)
    selection = store.tasks("selection", role="evaluator")
    heldout = store.tasks("heldout", role="evaluator")
    assert hmodel.success(harness, selection, "model-a") > hmodel.success(
        hmodel.HUMAN, selection, "model-a"
    )
    assert hmodel.success(harness, heldout, "model-a") > hmodel.success(
        hmodel.HUMAN, heldout, "model-a"
    )
    assert len(history) == 5


def test_optimizer_records_predictions_and_accepts_edits() -> None:
    _, history = run_optimizer(_store(), model_name="model-a", rounds=5, seed=0)
    assert all(item.predicted_family for item in history)
    assert any(item.accepted for item in history)


def test_random_arm_is_deterministic() -> None:
    assert run_random(_store(), model_name="model-a", rounds=5, seed=1) == run_random(
        _store(), model_name="model-a", rounds=5, seed=1
    )


def test_optimizer_beats_random_on_selection() -> None:
    store = _store()
    optimized, _ = run_optimizer(store, model_name="model-a", rounds=5, seed=0)
    randomized, _ = run_random(store, model_name="model-a", rounds=5, seed=0)
    selection = store.tasks("selection", role="evaluator")
    assert hmodel.success(optimized, selection, "model-a") >= hmodel.success(
        randomized, selection, "model-a"
    )
