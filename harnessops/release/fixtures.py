"""Seeded good and bad harnesses plus the scripted (no LLM) evaluation knobs."""

from harnessops.release.models import HarnessSpec

SUITE_SIZE = 300
TRIALS = 5
SEED = 20261209
MIN_DROP = 0.03
ALPHA = 0.01
COST_TOLERANCE = 0.5
VERIFIER_THRESHOLD = 0.70
SLO_LATENCY_MS = 200.0


def make_harness(
    name: str,
    *,
    latent: float,
    model: str = "model-a",
    schema: str = "sha-A",
    prompt: str = "v1",
    cost: float = 0.01,
    latency: float = 100.0,
) -> HarnessSpec:
    return HarnessSpec(
        name=name,
        model=model,
        prompt=prompt,
        tool_schema_hash=schema,
        latent_success=latent,
        cost_per_task=cost,
        latency_ms=latency,
    )


GOOD = make_harness("good", latent=0.80)
PROMPT_REGRESSION = make_harness("prompt-regression", latent=0.60, prompt="v2-bad")
WEAKER_MODEL = make_harness("weaker-model", latent=0.65, model="model-b")
SCHEMA_BREAK = make_harness("schema-break", latent=0.50, schema="sha-B", latency=500.0)

HARNESSES = {
    harness.name: harness
    for harness in (GOOD, PROMPT_REGRESSION, WEAKER_MODEL, SCHEMA_BREAK)
}
