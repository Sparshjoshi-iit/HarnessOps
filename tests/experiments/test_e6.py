from harnessops.experiments import e6


def test_e6_load_levels() -> None:
    result = e6.run_e6(levels=(1, 5), requests=20)
    assert len(result["levels"]) == 2
    for level in result["levels"]:
        assert level["throughput"] > 0
        assert level["p95_ms"] >= level["p50_ms"]


def test_e6_report_is_deterministic() -> None:
    result = e6.run_e6(levels=(1,), requests=10)
    assert e6.build_report(result) == e6.build_report(result)
