from harnessops.experiments import e3


def test_e3_transfer_and_ablation() -> None:
    result = e3.run_e3(rounds=5, seeds=(0,))
    assert result["advantage_a"] > 0
    assert result["retained"] > 0
    assert set(result["ablation"]) == {"prompt", "tools", "middleware", "memory"}


def test_e3_report_is_deterministic() -> None:
    result = e3.run_e3(rounds=3, seeds=(0,))
    assert e3.build_report(result) == e3.build_report(result)
