from harnessops.release.controller import ReleaseController
from harnessops.release.demo import run_demo
from harnessops.release.fixtures import (
    GOOD,
    PROMPT_REGRESSION,
    SCHEMA_BREAK,
    WEAKER_MODEL,
    make_harness,
)


def test_good_harness_passes() -> None:
    result = ReleaseController(GOOD).gate(GOOD)
    assert result.passed is True
    assert result.reasons == []


def test_prompt_regression_blocked() -> None:
    result = ReleaseController(GOOD).gate(PROMPT_REGRESSION)
    assert result.passed is False
    assert any("success" in reason for reason in result.reasons)


def test_weaker_model_blocked_by_drift() -> None:
    result = ReleaseController(GOOD).gate(WEAKER_MODEL)
    assert result.passed is False
    assert any("model" in reason for reason in result.reasons)


def test_schema_break_blocked() -> None:
    result = ReleaseController(GOOD).gate(SCHEMA_BREAK)
    assert result.passed is False
    assert any("schema" in reason for reason in result.reasons)


def test_shadow_applies_no_effects() -> None:
    result = ReleaseController(GOOD).shadow(GOOD)
    assert result.effects_applied == 0


def test_canary_rolls_back_on_verifier_breach() -> None:
    controller = ReleaseController(GOOD)
    result = controller.canary(SCHEMA_BREAK)
    assert result.rolled_back is True
    assert result.deployed == GOOD
    assert controller.deployed == GOOD


def test_canary_deploys_good_variant() -> None:
    variant = make_harness("good-v2", latent=0.80)
    controller = ReleaseController(GOOD)
    result = controller.canary(variant)
    assert result.rolled_back is False
    assert result.deployed == variant
    assert controller.deployed == variant


def test_cost_breach_blocks() -> None:
    costly = make_harness("costly", latent=0.80, cost=0.1)
    result = ReleaseController(GOOD).gate(costly)
    assert result.passed is False
    assert any("cost" in reason for reason in result.reasons)


def test_demo_reports_block_and_false_block_rates() -> None:
    summary = run_demo()
    assert summary["block_rate"] == 1.0
    assert summary["false_block_rate"] == 0.0
