# Preregistration

Status: E1 (`e1-prereg-v1`), E2 (`e2-prereg-v1`), E3/E4 (`e3e4-prereg-v1`) and E5/E6 (`e56-prereg-v1`) are frozen. Later deviations are logged with dates.

## Hypotheses

### E1 — Chaos (RQ1)

- H1.1 (null): the recovery strategies do not differ in duplicate-effect rate.
- H1.2: plain retry from the start (S1) produces duplicate irreversible effects under crash and duplicate-delivery faults.
- H1.3: checkpoint-and-resume without effect protection (S2) duplicates effects when a crash lands between effect application and checkpointing.
- H1.4: durable execution + ledger (S3) produces zero duplicate effects for provider contracts that accept idempotency keys or are queryable by natural key, and surfaces UNKNOWN outcomes (never silent retry) for the "neither" contract.
- H1.5: revalidation before retry lowers the unauthorized-retry rate after authority is revoked mid-run, relative to retrying with a stale authorization.

### E1 — frozen design (v1, 2026-12-09)

- Strategies: S1 plain retry, S2 checkpoint-resume, S3 durable + ledger. S4 (existing runtime) is excluded: ADR-009 only licensed AgentLedger/Lynx as candidates, not approved for this run.
- Model: scripted/cached (deterministic; no LLM calls; cost 0).
- Factors: contract x crash point x authority. Contracts {key, natural_key, none}; crash points {after_intent, after_dispatch}; authority {stable, revoked_at_retry}.
- N: 42 seeds per cell x 3 contracts x 2 crash points x 2 authority = 504 crash runs per strategy (>= 500); 1512 runs total.
- Crash: every run injects exactly one worker kill per the fault schedule derived from (fault_seed, run_id, call_index).
- Metrics (per run, from the oracle and the run record): duplicate (oracle effect count > 1), unknown_outcome, unauthorized_retry, completed, lost_run, extra_dispatches, cost_usd.
- Analysis: Clopper-Pearson 95% CI per proportion (k/n); Fisher exact for unpaired S1-vs-S3 duplicates; McNemar (exact binomial) for paired cells. Report the upper bound when k = 0.
- Result files: `docs/results/E1-runs.json` (every run id + metrics), `docs/results/E1.md` (tables). `make reproduce TARGET=E1` regenerates E1.md from the saved runs.
- Stopping rule: run all 1512 once; no optional stopping.

### E2 — Regression power (RQ2)

- H2.1: a paired offline suite detects a seeded regression of a stated absolute drop with at least 80% power at alpha 0.05 when the trial count is computed, not guessed.
- H2.2: repeated trials on a task are correlated (ICC > 0), so effective trials must be deflated by the design effect `1 + (m - 1) * ICC`.
- H2.3: small suites over-rank and over-predict held-out/online outcomes; predictive validity (Spearman/Kendall) is positive but power and false alarms worsen as suite size shrinks.

### E2 — frozen design (v1, 2026-12-09)

- Simulated tasks (no LLM): latent per-task success `p_t ~ Beta(2.4, 1.6)` (mean 0.6, true ICC 0.2); `m = 5` trials per task.
- Suite sizes {20, 50, 100, 200, 400}; severities (absolute drop) {0.05, 0.10, 0.15}; 200 resampled gate decisions per cell; 200 A/A decisions per suite size.
- Gate: paired t-test (two-sided, alpha 0.05) on per-task success-rate difference (baseline - candidate); a regression is detected when p < 0.05 and the mean difference is positive.
- Metrics: detection power per (suite, severity); false-alarm rate per suite size; ICC(1) estimate vs true 0.2; design effect `1 + (m - 1) * ICC`; required-trial table computed from p0 = 0.6 (scipy normal approximation) and checked against the plan.
- Determinism: seeded per (suite, severity, resample); the report is byte-identical for the same inputs.
- External benchmark: excluded from this run (requires a licence/local-run check first).
- Stopping rule: fixed 200 decisions per cell; no optional stopping.

### E3/E4 — frozen design (v1, 2026-12-09)

- Scripted harness-quality model (no LLM): components {prompt, tools, middleware, memory}, `success = clip(BASE + model_factor * sum(family_weight[c] * harness[c]))`; model factors {model-a: 1.0, model-b: 0.8, model-c: 0.6}; human components fixed.
- Tasks: 4 families x variants; per family search = variants 0-3, selection = 4-6, held-out = 7-8, test = 9. Frozen by construction; the optimizer view may read only search.
- Optimizer: scripted proposer picks the worst search family and a high-weight component, +0.1 step; each edit states a predicted family; accepted only on selection improvement; prediction verified next round. Isolation: `SplitStore` denies the optimizer role access to selection/held-out; a Postgres `optimizer_ro` role has SELECT only on search tables (automated access-denied test).
- Arms (E4): human (no edits), optimizer, random edits; equal edit budget (5 rounds); 3 seeds each; report dev/search, selection, held-out gains, gap, prediction hit rate, failed predictions.
- E3: tune on model-a, run unchanged on model-b (advantage retained), retune on model-b (cost), and component ablation (revert prompt/tools/middleware/memory one at a time; loss on a and b). 3 optimizer seeds.
- Determinism and reproduction: results saved to `docs/results/E3-runs.json` / `E4-runs.json`; `make reproduce TARGET=E3|E4` regenerates the tables.
- No paid LLM is used; all arms are scripted.

### E5/E6 — frozen design (v1, 2026-12-09)

- E5 configurations: single_small, single_large, cascade, router, cache, code_style_tool, deterministic_controls. Success, tokens and tool cost per configuration are scripted (no LLM, no paid calls). Metrics: dollars and tokens per successful task per model; Pareto frontier over (cost per successful task, success).
- E6: in-process ASGI load harness with a fixed 5 ms mock-model latency; concurrency {1, 5, 20, 50}, 200 requests each; report throughput and p50/p95 latency for this machine. Locust/k6 are not installed; the Python async harness is the substitute, recorded as a deviation from the literal milestone text.
- Determinism: E5 is fully scripted; E6 timing is measured once and saved. `make reproduce TARGET=E5|E6` regenerates the tables from saved runs (byte-identical).
- Terraform is plan-only (files provided); no cloud resources are created and nothing is applied.

## Primary metrics

- E1: duplicate-effect rate, unknown-outcome rate (resolved vs unresolved), unauthorized-retry rate, lost runs, completion, mean time to recovery (median and p95), and extra cost — all read from the hidden effect oracle, never from the application's own ledger.
- E2: detection power per suite size and severity; false-alarm rate on unchanged harnesses; ICC and design effect; Spearman/Kendall between small-suite, held-out, and simulated-canary results.

## Statistical tests

- E1: exact binomial confidence intervals; Fisher or McNemar between strategies; safety, completion, and unresolved obligations reported separately.
- E2: two-sided two-proportion test at alpha 0.05 and 80% power (normal approximation, computed with scipy); paired bootstrap and McNemar for paired comparisons; Holm correction for multiple comparisons.

## Sample sizes and stopping rules

- E1 (frozen v1): 504 crash runs per strategy (42 seeds x 3 contracts x 2 crash points x 2 authority), 1512 total; scripted model, no paid LLM. Seed count fixed at 42 per cell; no pilot needed for this scripted run.
- E2 (frozen v1): simulated tasks with latent `p_t ~ Beta(2.4, 1.6)` (mean 0.6, true ICC 0.2), `m = 5` trials/task; suite sizes {20,50,100,200,400}; severities {0.05,0.10,0.15}; 200 resampled decisions per cell; 200 A/A decisions per suite size; gate = paired t-test (two-sided alpha 0.05) on per-task success-rate difference. Required-trial table computed from p0 = 0.6 (scipy normal approximation) and validated against the plan.

## Exclusions

- Exclusions are decided on metadata only (seed, fault, strategy) and recorded before outcomes are observed. Runs that fail for reasons unrelated to the injected fault are recorded and excluded from headline per-strategy comparisons, with the count reported. Final criteria TBD after pilot.

## Deviations log

(empty)
