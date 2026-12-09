import pytest

from harnessops.evals import judge, metrics, service


def test_required_trials_matches_plan_table() -> None:
    assert metrics.required_trials(0.60, 0.05) == 1531
    assert metrics.required_trials(0.60, 0.10) == 385
    assert metrics.required_trials(0.60, 0.15) == 171
    assert metrics.required_trials(0.80, 0.05) == 1091
    assert metrics.required_trials(0.80, 0.10) == 291
    assert metrics.required_trials(0.80, 0.15) == 136


def test_pass_hat_k_matches_combinatorics() -> None:
    trials = {"t1": [True, True, True, True, False]}
    assert metrics.pass_hat_k(trials, 2) == pytest.approx(0.6)
    assert metrics.pass_hat_k(trials, 4) == pytest.approx(0.2)


def test_pass_at_1() -> None:
    trials = {"a": [True, False], "b": [True, True]}
    assert metrics.pass_at_1(trials) == pytest.approx(0.75)


def test_holm_adjustment() -> None:
    assert metrics.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])


def test_design_effect() -> None:
    assert metrics.design_effect(5, 0.2) == pytest.approx(1.8)


def test_icc_oneway_high_and_low() -> None:
    high = metrics.icc_oneway([[1.0, 1.0, 1.0], [9.0, 9.0, 9.0]])
    low = metrics.icc_oneway([[1.0, 5.0, 9.0], [2.0, 6.0, 10.0]])
    assert high > low


def test_cluster_bootstrap_ci_brackets_estimate() -> None:
    trials = {f"t{i}": [True, False, True] for i in range(50)}
    lo, hi = metrics.cluster_bootstrap_ci(trials, metrics.pass_at_1, n_resamples=200, seed=1)
    assert 0.0 <= lo <= hi <= 1.0


def test_paired_bootstrap_ci_positive_shift() -> None:
    diffs = [0.2, 0.3, 0.25, 0.15, 0.22, 0.28, 0.21, 0.19]
    lo, hi = metrics.paired_bootstrap_ci(diffs, n_resamples=200, seed=1)
    assert lo > 0
    assert lo <= hi


def test_mcnemar_is_bounded_and_symmetric() -> None:
    assert 0.0 <= metrics.mcnemar(10, 2) <= 1.0
    assert metrics.mcnemar(10, 2) == pytest.approx(metrics.mcnemar(2, 10))
    assert metrics.mcnemar(0, 0) == 1.0


def test_render_summary_is_deterministic() -> None:
    trials = {"a": [True, False, True], "b": [True, True, False]}
    summary = service.summarize(trials, ks=(1, 2))
    assert service.render_summary(summary) == service.render_summary(summary)
    assert "pass@1" in service.render_summary(summary)


def test_kappa_perfect_and_chance() -> None:
    assert judge.cohens_kappa(["a", "b", "a"], ["a", "b", "a"]) == pytest.approx(1.0)
    assert judge.cohens_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]) == pytest.approx(0.0)


def test_bias_by_group_means() -> None:
    means = judge.bias_by_group({"first": [1.0, 2.0], "second": [3.0, 4.0]})
    assert means["first"] == pytest.approx(1.5)
    assert means["second"] == pytest.approx(3.5)
