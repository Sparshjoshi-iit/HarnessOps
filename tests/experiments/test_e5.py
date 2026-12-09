from harnessops.experiments import e5


def test_e5_metrics_and_pareto() -> None:
    result = e5.run_e5()
    assert result["configs"]
    for row in result["configs"]:
        assert row["dollars_per_success"] > 0
        assert row["tokens_per_success"] > 0
    assert result["pareto"]


def test_e5_report_is_deterministic() -> None:
    result = e5.run_e5()
    assert e5.build_report(result) == e5.build_report(result)
