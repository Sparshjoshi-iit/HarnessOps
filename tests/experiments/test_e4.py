from harnessops.experiments import e4


def test_e4_optimizer_beats_random_on_heldout() -> None:
    result = e4.run_e4(rounds=5, seeds=(0, 1, 2))
    assert result["optimizer"]["heldout_gain"] > 0
    assert result["optimizer"]["heldout_gain"] >= result["random"]["heldout_gain"]
    assert 0.0 <= result["optimizer"]["prediction_hit_rate"] <= 1.0
    assert isinstance(result["optimizer"]["failed_predictions"], list)


def test_e4_report_is_deterministic() -> None:
    result = e4.run_e4(rounds=3, seeds=(0,))
    assert e4.build_report(result) == e4.build_report(result)
