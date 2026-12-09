# Preregistration

Status: draft (M0-B). E1 and E2 are preregistered below; E3–E6 are pending. This file is tagged in git before any main run; later deviations are logged with dates.

## Hypotheses

### E1 — Chaos (RQ1)

- H1.1 (null): the recovery strategies do not differ in duplicate-effect rate.
- H1.2: plain retry from the start (S1) produces duplicate irreversible effects under crash and duplicate-delivery faults.
- H1.3: checkpoint-and-resume without effect protection (S2) duplicates effects when a crash lands between effect application and checkpointing.
- H1.4: durable execution + ledger (S3) produces zero duplicate effects for provider contracts that accept idempotency keys or are queryable by natural key, and surfaces UNKNOWN outcomes (never silent retry) for the "neither" contract.
- H1.5: revalidation before retry lowers the unauthorized-retry rate after authority is revoked mid-run, relative to retrying with a stale authorization.

### E2 — Regression power (RQ2)

- H2.1: a paired offline suite detects a seeded regression of a stated absolute drop with at least 80% power at alpha 0.05 when the trial count is computed, not guessed.
- H2.2: repeated trials on a task are correlated (ICC > 0), so effective trials must be deflated by the design effect `1 + (m - 1) * ICC`.
- H2.3: small suites over-rank and over-predict held-out/online outcomes; predictive validity (Spearman/Kendall) is positive but power and false alarms worsen as suite size shrinks.

## Primary metrics

- E1: duplicate-effect rate, unknown-outcome rate (resolved vs unresolved), unauthorized-retry rate, lost runs, completion, mean time to recovery (median and p95), and extra cost — all read from the hidden effect oracle, never from the application's own ledger.
- E2: detection power per suite size and severity; false-alarm rate on unchanged harnesses; ICC and design effect; Spearman/Kendall between small-suite, held-out, and simulated-canary results.

## Statistical tests

- E1: exact binomial confidence intervals; Fisher or McNemar between strategies; safety, completion, and unresolved obligations reported separately.
- E2: two-sided two-proportion test at alpha 0.05 and 80% power (normal approximation, computed with scipy); paired bootstrap and McNemar for paired comparisons; Holm correction for multiple comparisons.

## Sample sizes and stopping rules

- E1: at least 500 crash runs per strategy (design target). Bulk runs use a scripted/cached model; the smaller real-LLM confirmation size is TBD after pilot. World/fault/sampling seed counts are TBD after pilot (plan: at least 5 world seeds and at least 3 sampling seeds where budget allows).
- E2: the per-arm trial count is computed at pilot time from the measured baseline success and the chosen absolute drop — TBD after pilot. Suite sizes {20, 50, 100, 200, 400}; at least 200 resampled gate decisions per severity; at least 200 A/A runs per suite size for false alarms. Repeated trials per task `m` is TBD after pilot (chosen from the measured ICC).

## Exclusions

- Exclusions are decided on metadata only (seed, fault, strategy) and recorded before outcomes are observed. Runs that fail for reasons unrelated to the injected fault are recorded and excluded from headline per-strategy comparisons, with the count reported. Final criteria TBD after pilot.

## Deviations log

(empty)
