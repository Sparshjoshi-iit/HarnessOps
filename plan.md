# HarnessOps — Execution Plan (v3)

Release engineering and reliability for enterprise agent automations. v3 revises v2 after the M0-B documentation pass (see `RELATED_WORK.md`, 2026-12-09). Papers were read at abstract level only, so every positioning claim below is provisional until the M0 full reads are done.

## Changelog from v1
- **Contribution reframed.** Durable runtimes with leases, fencing tokens and tool ledgers already exist (AgentLedger, Lynx, Aetheris). O5/O6 become a *reference implementation used to run E1*, not a novelty claim.
- **E1 aligned with Permission to Retry (arXiv 2610.31916).** Adds a world-side effect oracle hidden from the application, provider contracts as a factor, and its four recovery obligations as ledger vocabulary.
- **E1 gets an optional fourth arm (S4):** an existing runtime (AgentLedger, Lynx or Aetheris) tested under our chaos harness.
- **E4 and the optimizer aligned with StarHarness, AHE and Meta-Harness.** Three-way task split (search / selection / held-out), stratification by baseline failure, per-edit predictions, filesystem-style proposer access, plus the arms those papers may lack: equal-budget random edits and an automated isolation proof.
- **E3 adds a component ablation** (prompt vs. tools vs. middleware vs. memory), since AHE's ablations localize gains away from the system prompt.
- **E5 adds deterministic-execution controls** (finite-state control, forced tool choice, output validation, structured planning) because a prior study found model-dependent, sometimes negative effects.
- **Reporting at model-harness level** (Harness-Bench argument): never attribute results to the model alone.
- **External benchmarks revised:** Harness-Bench, tau2-bench and the enterprise environments used by StarHarness (ITBench SRE, EnterpriseOps-Gym ITSM, AutomationBench Finance) are first candidates.
- **M0 expanded** with a structured reading schedule, a go/no-go check on novelty, and an engine spike.

## Changelog from v2
- Applied the `RELATED_WORK.md` §4 reading-task specifics to the §3 read-order table: Permission to Retry (fault schedules, pass/fail definitions), StarHarness (any random or ablation baselines), AHE (how overfitting is checked), AgentLedger (note differences in ADR-002).

---

## 0. Ground rules
1. Full scope is kept. Objectives O1–O14 and experiments E1–E6 are tracked in `ROADMAP.md` as `working | partial | not started`, with the proving command and output.
2. Tests first, with failure cases. Never weaken a test to pass it.
3. Never fabricate results, citations or features. Never claim exactly-once; state the narrower guarantee (§5.3).
4. Verify every library, license, API and arm64 availability against official docs. Record versions and commit hashes in `docs/VERSIONS.md`.
5. Secrets only in git-ignored `.env`. Ask before creating any cloud resource or spending money.
6. Fault injection and attack tests run only against the local mock world.
7. Update `HANDOFF.md` at the end of every session.
8. Claims about prior work cite the section of the paper read, not the abstract alone.

---

## 1. Contribution statement (revised)

What this project is: a reproducible empirical comparison of engineering controls for agent harnesses, and a working release process that treats the harness as a versioned, tested, deployable artifact.

What it is not: a new durable runtime, a new harness-evolution algorithm, or a new benchmark.

Candidate contributions, each to be confirmed or dropped after M0 full reads:

| # | Candidate | Prior neighbors | Status |
|---|---|---|---|
| C1 | Recovery strategies (retry, checkpoint, durable+ledger) compared on end-to-end agent tasks with seeded fault injection and a hidden effect oracle | Permission to Retry (scripted histories, LangGraph/Temporal) | verify gap |
| C2 | Statistical power and false-alarm analysis for harness regression gates | none found yet | verify gap |
| C3 | Release controller (CI gate, shadow, canary, rollback) evaluated with seeded bad harnesses | none found yet | verify gap |
| C4 | Equal-budget comparison of human, optimizer and random-edit harnesses with enforced held-out isolation | AHE, StarHarness, Meta-Harness | check whether random-edit arm exists |
| C5 | Cost per successful task across routing, cascade, cache, code-style tools and deterministic controls in one framework | deterministic-controls study (small) | verify gap |

Go/no-go at end of M0: for each candidate, write one paragraph on the closest prior work and whether the gap holds. Drop or reframe any that do not.

---

## 2. Success criteria (frozen before experiments)

| Area | Target | Measurement |
|---|---|---|
| Duplicate irreversible effects | 0 in >= 500 injected-crash runs for the ledger strategy | Compared against the world-side effect oracle; report 95% upper bound (0/500 gives about 0.6%) |
| Recovery | Every crashed run resumes or ends with an explicit reason; zero silent losses | Terminal-state audit with reason codes |
| Regression detection | Detect a stated absolute drop with >= 80% power at alpha 0.05 | Computed trial counts (§6.2), checked empirically |
| False alarms | Measured on unchanged harnesses | A/A tests, >= 200 per suite size |
| Reliability | pass^k reported with pass@1 | k in {1,2,4,8} |
| Overfitting | Dev-vs-held-out gap for every optimized harness | Paired bootstrap CI |
| Cost | Dollars and tokens per successful task for every configuration | Gateway accounting reconciled to bills |
| Reproducibility | One command regenerates every table from cached traces | `make reproduce`, CI-checked on a clean clone |

Negative results are reported. Definition of done requires at least one result that weakens an initial assumption.

---

## 3. Prior-art review and M0 reading plan

Deliverable: `RELATED_WORK.md` upgraded from abstract-level to full-read, plus one-page notes per paper in `notes/`. Per paper record: claim, setup, metrics, data and licence, threats to validity, what to replicate, what to differ on.

Read order and what to extract:

| Order | Source | Extract |
|---|---|---|
| 1 | Permission to Retry (2610.31916) + ancillary CSVs and `software-versions.json` | fault schedules (14), pass/fail definitions, three provider contracts, four application policies, definition of "unknown outcome", scoring against a hidden ledger, replacement-worker timing |
| 2 | StarHarness (2608.24804) | Failure-stratified evolution pool, split sizes, number of accepted changes, selection-set use, held-out protocol, any random or ablation baselines |
| 3 | Agentic Harness Engineering (2604.25850) | Prediction-verification protocol, component file layout, ablation design, transfer protocol, how overfitting is checked |
| 4 | Meta-Harness (2603.28052) | Proposer filesystem access rules, held-out evaluation, context cost |
| 5 | Harness-Bench (2605.27922) | Task format, validators, harness configurations, availability and licence |
| 6 | Source-code study (2609.00006) | Subsystem taxonomy for the registry layout; adopt only if it fits |
| 7 | Deterministic-execution study (2608.26197) | Controls tested, reproducibility metrics, caveats (small, two synthetic tasks) |
| 8 | AgentLedger `RUNTIME_SPEC.md`, `DESIGN_AND_IMPLEMENTATION.md`; Lynx and Aetheris source | Lease/fencing semantics, journaling path, claims to test; note differences in ADR-002 |
| 9 | tau-bench, tau2-bench, OTel GenAI semconv, Temporal docs | Verifier and pass^k design; span names; activity idempotency |

Already verified from sources:
- tau-bench scores by comparing final database state to a goal state and introduced pass^k ([ICLR 2025](https://iclr.cc/virtual/2025/poster/28170)).
- Temporal activities are at-least-once, so side effects need stable idempotency keys such as Run ID plus Activity ID ([Temporal docs](https://docs.temporal.io/ai/featured/memory-state-stripe.md)).
- OTel GenAI agent conventions define `invoke_agent`, `create_agent` and `execute_tool` and are still in Development status ([OTel](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md)).

---

## 4. Architecture

```
            +-----------------+       +--------------------+
 CLI / UI -->|  Control plane  |<----->| Postgres           |
 (Streamlit) |  (FastAPI)      |       | runs, ledger,      |
            +----+------+-----+       | audit(hash chain), |
                 |      |             | eval store         |
     +-----------+      +---------+   +--------------------+
     v                            v
+-----------+            +------------------+      +------------------+
| Harness   |            | Durable exec     |----->| Model gateway    |--> providers
| registry  |            | (Temporal OR     |      | (OpenAI-compat)  |    / local GPU
| (files +  |            |  lease engine)   |      +------------------+
|  hashes)  |            +--------+---------+
+-----------+                     v
                         +------------------+      +-------------------+
                         | Tool layer       |----->| Mock enterprise   |
                         | + Side-effect    |      | world + fault inj.|
                         |   ledger         |      | + EFFECT ORACLE   |
                         +------------------+      | (hidden from app) |
                                                   +-------------------+
 OTel Collector -> Prometheus/Grafana + Tempo/Jaeger     Eval service -> Release controller
```

New in v2: the **effect oracle** is an append-only record kept inside the mock world, written by the world on every state change and unreadable by the agent, ledger or executor. All duplicate-effect and unknown-outcome counts come from the oracle, never from the application's own ledger. This mirrors the hidden-ledger scoring described in Permission to Retry.

### 4.1 ADRs to write (`docs/adr/`)
- ADR-001 Durable engine: Temporal vs. own Postgres lease engine (2-day spike on a 2-core, 12 GB Arm host; measure RAM and CPU).
- ADR-002 Ledger semantics and vocabulary (§5.3), including adoption or rejection of the four-obligation split.
- ADR-003 Harness artifact layout and hashing (§5.1).
- ADR-004 Eval store in Postgres; Langfuse/Phoenix only if the resource check passes.
- ADR-005 Seeding and determinism (§5.4).
- ADR-006 Model access, caching and spend caps.
- ADR-007 Tenancy model.
- ADR-008 Split protocol (three-way, failure-stratified; §5.2).
- ADR-009 Comparison runtimes: which of AgentLedger, Lynx, Aetheris to include, and how.

### 4.2 Repository layout
```
harnessops/
  world/ faults/ workflows/ harness/ exec/ ledger/ gateway/ obs/
  evals/ release/ optimizer/ tenancy/ ui/ infra/ experiments/
docs/ (adr, threat-model, runbooks, report)
notes/ (one page per paper)
PREREGISTRATION.md RELATED_WORK.md ROADMAP.md HANDOFF.md Makefile
```

---

## 5. Component engineering

### 5.1 Harness registry (O4)
- Harness = directory of files: `prompts/`, `tools/*.json`, `policies/`, `memory.yaml`, `middleware.yaml`, `model.yaml`. File-level components make each edit explicit and revertible, matching the AHE component-observability idea.
- Hash = SHA-256 over a sorted manifest of file hashes; parent hash gives lineage. Runs store `harness_hash`, `world_seed`, `fault_seed`, `model_id`, `gateway_config_hash`.
- Rollback is a pointer move in `deployments`.
- Component tags (prompt / tool / middleware / memory / model / policy) on every file enable the E3 and E4 ablations. Revisit the tags after reading the source-code taxonomy study.
- Report results per model-harness configuration, never per model alone.

### 5.2 Mock world, workflows, splits (O1–O3)
- Services: ERP/AP, CRM, ticketing, email (outbox only), IAM, plus the effect oracle.
- >= 30 workflows across 4+ families with hidden variants; verifier reads final world state and checks forbidden effects.
- **Splits (revised):** three-way plus test.
  - *Search* tasks: visible to the optimizer (traces and results).
  - *Selection* tasks: hidden from the proposer; used only to accept or reject candidates.
  - *Held-out* tasks: never seen by optimizers, prompt tuning or thresholds.
  - Split by template family and variant to avoid near-duplicate leakage; freeze and hash in `splits.lock` before tuning.
  - The search pool may be stratified by baseline failure behavior (StarHarness-style). Run both stratified and random pools in a small ablation to see whether stratification matters here.
- Hand-check a 20% sample of generated tasks and log disagreements.
- Fault injector (O2): seeded PRNG keyed by `(run_id, call_index)`; faults: latency, 429/500, duplicate webhook, partial write (effect applied, response dropped), schema drift, worker kill at named lifecycle points. Same seed gives the same schedule.
- **Provider contracts (new):** each mock tool is configured as one of (a) accepts idempotency key and dedupes, (b) no key but queryable by natural key, (c) neither. This is a factor in E1.

### 5.3 Durable execution and ledger (O5, O6)
Strategies compared in E1:
- **S1 plain retry** from the start with backoff.
- **S2 checkpoint-and-resume**, no effect protection.
- **S3 durable execution + ledger** (our reference implementation).
- **S4 (optional) existing runtime** (AgentLedger, Lynx or Aetheris) wrapped behind the same tool interface and run through the identical chaos schedule. Include only if licence, arm64 install and maintenance check out.

Ledger vocabulary (candidate, confirm against the full paper): keep four obligations distinct in code and docs: checkpoint state; permission to dispatch (is the actor still authorized now?); evidence of external effect; permission to reconcile. Add a **revalidation before retry** step that re-checks current authority (IAM state in the mock world can change mid-run), since the prior study evaluates cached retry, revalidation and stable-key retry as separate policies.

Protocol:
1. Write `INTENT(key, tool, args)` in the same transaction as step state.
2. Check authority and call the tool with the key.
3. Write `EFFECT(key, result)`; if the process dies or the response is lost between 2 and 3, mark `UNKNOWN` and retain the reservation.
4. Reconciler queries the target by natural key; resolves to `APPLIED` or `NOT_APPLIED`; otherwise escalates with a reason.
- Idempotency key = hash of `(run_id, step_id, canonical_args)`, stable across attempts, never a fresh UUID.
- Fencing tokens reject writes from workers whose lease expired.

Stated guarantee (not exactly-once): for tools that accept keys or can be queried by natural key, the ledger prevents duplicate effects across crashes and retries; for tools with neither, outcomes may remain UNKNOWN and are surfaced, never silently retried.

Verification: Hypothesis property tests; exhaustive crash-point enumeration in a deterministic simulator; then the chaos run. Optional TLA+/Alloy sketch of lease + fencing.

### 5.4 Determinism and caching
Content-addressed LLM cache keyed by `(model, params, messages, tools)`. Reproduce mode reads only from cache. Fresh runs are new samples, with several seeds.

### 5.5 Model gateway (O7)
OpenAI-compatible; fallback; cache; per-tenant dollar and token budgets with typed `BudgetExceeded` that ends the run cleanly; token-bucket rate limits; circuit breakers; dated price table so cached traces can be re-priced.

### 5.6 Observability (O8)
Spans: `invoke_agent` > step > `chat <model>` and `execute_tool`; custom `harnessops.*` attributes (`harness.hash`, `ledger.key`, `fault.type`, `cost.usd`, `outcome.oracle_state`). Pin the semconv version. Dashboards for success, p50/p95, cost, retries, unknown-outcome rate. Trace replay from stored spans plus cache.

### 5.7 Evaluation service (O9)
- Repeated seeded trials; outputs pass@1, pass^k (unbiased estimator `C(c,k)/C(n,k)`), per-task vectors, tokens, dollars, latency.
- Cluster bootstrap over workflow families; McNemar and paired bootstrap; Holm correction.
- LLM judge only where verifiers cannot decide; calibrate on >= 150 human labels, report kappa and position/length bias; never for headline success.

### 5.8 Release controller (O10)
PR changes harness > offline paired suite vs. production > gate rule > shadow > canary (5%, 25%, 100%) > auto-rollback on verifier, SLO or cost breach; drift alerts on provider model version or tool schema hash change. Evaluate with seeded bad harnesses (prompt regression, weaker model, schema break); record time-to-detect, blocked rate and false blocks.

### 5.9 Optimizer (O11)
Loop per round:
1. Proposer gets filesystem access to source, scores and traces of prior candidates, from the **search** pool only (Meta-Harness-style rich history).
2. Each edit declares a prediction (which task classes improve, which stay unchanged), as in AHE.
3. Candidate evaluated on search and then **selection** tasks; accepted only on paired improvement with no guard-set regression.
4. Next round verifies the prediction; unverified predictions are counted and reported.
Isolation: optimizer runs under a DB role and container with no access to selection or held-out data; an automated test proves access is denied.
Arms in E4: human harness, optimizer, random edits (same edit count and token/dollar budget), and optionally a re-implemented simplified Meta-Harness or AHE loop if code is available.

### 5.10 Tenancy and operations (O12, O13)
Postgres row-level security by `tenant_id`; per-tenant secrets, budgets, policies; cross-tenant negative tests across API, DB, cache keys and traces. Docker Compose; GitHub Actions (lint, types, unit, property, e2e, reproduce-from-cache, secret scan, dependency audit); Terraform plan only until you approve; Locust or k6; SLOs; runbooks (worker crash, DB failover, provider outage, budget runaway).

### 5.11 Security
STRIDE threat model; prompt injection via mock email and tickets; hash-chained audit table verified in CI. Optional TaintGate behind a `PolicyEngine` interface.

---

## 6. Experiments

All of this goes into `PREREGISTRATION.md` (hypotheses, primary metrics, tests, sample sizes, stopping rules, exclusions) and is tagged in git before main runs. Deviations are logged with dates.

### 6.1 E1 Chaos (RQ1)
- Factors: strategy (S1, S2, S3, optional S4) x fault (kill at each lifecycle point, timeout, duplicate delivery, dropped response, 429) x provider contract (key / natural-key / neither) x authority change mid-run (none / revoked).
- >= 500 crash runs per strategy. Bulk runs use a scripted or cached model for determinism; a smaller real-LLM confirmation follows.
- Outcomes from the effect oracle: duplicate effects, unknown outcomes (resolved vs. unresolved), unauthorized retries, lost runs, completion, time to recovery with replacement worker, extra cost.
- Analysis: exact binomial CIs; Fisher or McNemar between strategies; report safety, completion and unresolved obligations separately.
- Expectation to test, not assume: S1 duplicates; S2 duplicates at the crash window; S3 gives zero duplicates for key/natural-key tools and surfaces UNKNOWN otherwise. Compare against Permission to Retry's reported patterns once fully read.

### 6.2 E2 Regression power (RQ2)
Per-arm trials for two independent proportions (two-sided alpha 0.05, 80% power, normal approximation, computed with scipy):

| Baseline success | Absolute drop | Trials per arm |
|---|---|---|
| 0.60 | 0.05 | 1531 |
| 0.60 | 0.10 | 385 |
| 0.60 | 0.15 | 171 |
| 0.80 | 0.05 | 1091 |
| 0.80 | 0.10 | 291 |
| 0.80 | 0.15 | 136 |

Paired designs over the same tasks need fewer tasks, but repeated trials on one task are correlated; estimate ICC and report effective trials with design effect `1+(m-1)*ICC`.
- Inject graded regressions (prompt edit, weaker model, tool schema change). Suite sizes {20, 50, 100, 200, 400}; >= 200 resampled gate decisions per severity; A/A runs for false alarms.
- Predictive validity: Spearman and Kendall between small-suite, held-out and simulated-canary results.
- Add a run on one external benchmark (tau2-bench or Harness-Bench) as a cross-check of ICC and variance.

### 6.3 E3 Transfer (RQ3)
- Tune on model A using search and selection tasks; run unchanged on >= 2 other models (closed API, mid open-weight, small open-weight).
- Metrics: advantage retained, retune cost (dollars, tokens, rounds).
- **Component ablation (new):** starting from the tuned harness, revert one component class at a time (prompt, tools, middleware, memory) and measure the loss on A and on B. Hypothesis from prior work (to test): structural components transfer better than prose. Report if false.
- Analysis: paired bootstrap; harness x model interaction test.

### 6.4 E4 Evolution (RQ4)
- Arms: human, optimizer, random edits, optional re-implemented published loop; equal budgets; >= 3 optimizer seeds.
- Report dev (search) gain, selection gain, held-out gain, gap, prediction hit rate, accepted-edit failure analysis.
- Winner's-curse check by resampling held-out tasks. Ablation: stratified vs. random search pool.
- Compare gain magnitude with published numbers only as context; our benchmarks differ.

### 6.5 E5 Cost frontier (RQ5)
Configurations: single small, single large, cascade, router, cache, code-style tool use, and **deterministic controls** (finite-state control, forced tool selection, output validation, bounded retry, structured planning). Metrics: dollars and tokens per successful task, latency, run-to-run consistency (pass^k, plus a reproducibility measure for tool and state sequences). Pareto frontier; sensitivity to price changes through re-pricing cached traces. Per-model reporting is mandatory since earlier work found model-dependent effects.

### 6.6 E6 Load
Tenants {1, 5, 20, 50} x queue depths; fixed-latency mock model to isolate the control plane; find bottleneck; report limits for the actual host (confirm the current free-tier allowance first).

---

## 7. Metrics

| Metric | Definition |
|---|---|
| State-verified success | Verifier passes and no forbidden effect occurred |
| pass@1, pass^k | Mean success; probability that all k trials succeed, averaged over tasks |
| Duplicate-effect rate | Runs with an irreversible effect applied more than once, per oracle |
| Unknown-outcome rate | Effects unresolved after reconciliation |
| Unauthorized-retry rate | Retries dispatched after authority was revoked |
| MTTR | Crash to resumed progress, median and p95 |
| Latency | p50 and p95 per run and per step |
| Tokens, dollars, dollars per success | From gateway; bootstrap CI |
| Detection power, false-alarm rate | Per suite size and severity |
| Dev/selection/held-out gap | Difference in success |
| Prediction hit rate | Share of optimizer predictions confirmed next round |
| Eval cost | Dollars and wall-clock per gate run |

>= 5 world seeds and >= 3 sampling seeds where budget allows; report all.

---

## 8. Data and benchmarks
- Primary: own generated world with fixed seeds.
- External candidates (verify availability, licence, local run; pin commits): tau-bench and tau2-bench; Harness-Bench (106 offline tasks); ITBench SRE, EnterpriseOps-Gym ITSM and AutomationBench Finance (used by StarHarness); Terminal-Bench 2 (heavy; skip if not local).
- Never tune on external test splits. Deduplicate across sources.

---

## 9. Schedule

| M | Weeks | Objectives | Exit gate |
|---|---|---|---|
| M0 | 1–2 (extend to 3 if needed) | Full reads, `RELATED_WORK.md` v2, contribution go/no-go (§1), ADRs, preregistration draft, engine spike | Each candidate contribution confirmed, reframed or dropped in writing |
| M1 | 3–4 | O1–O4 incl. effect oracle, provider contracts, three-way splits | Verifier per workflow; splits frozen and hashed; fault replay is bit-identical |
| M2 | 5–7 | O5, O6, E1 (S1–S3, S4 if feasible) | >= 500 crash runs per strategy; oracle-based report |
| M3 | 8 | O7, O8 | Failed run explainable from trace; budget stop works |
| M4 | 9–10 | O9, E2, external baseline | Same inputs give same report; power curves |
| M5 | 11 | O10 | Seeded bad harness blocked or rolled back |
| M6 | 12–13 | O11, E3, E4 | Isolation test passes; gaps reported |
| M7 | 14 | O12, O13, E5, E6 | Cross-tenant tests fail safely; load report |
| M8 | 15 | O14 | Stranger reproduces one table |

Cut order if behind: Langfuse/Phoenix, k3s, TaintGate, S4, stratified-pool ablation. Never cut verifiers, effect oracle, preregistration or held-out discipline.

---

## 10. Quality gates
Python 3.12, ruff, strict typing on core packages, pytest, Hypothesis; coverage >= 85% on ledger, executor, gateway, stats; stats code validated against scipy/statsmodels and simulated data with known power; CI as in §5.10; every PR links a ROADMAP item.

## 11. Risks

| Risk | Mitigation |
|---|---|
| Novelty overlap with 2610.31916, AHE, StarHarness | M0 go/no-go; frame as comparison and process; cite sections read |
| Existing runtimes undermine O5/O6 | Treat as reference implementation; add S4 comparison |
| Vendor claims (at-most-once, no double charges) fail or hold | Test under our chaos harness; report either way |
| Temporal too heavy for host | Lease engine; Temporal only for comparison |
| LLM nondeterminism | Cache-first analysis |
| Test leakage | Frozen splits, DB role isolation, automated access-denied test |
| Underpowered claims | Computed sizes, CIs, ICC-adjusted counts |
| Provider drift | Pin versions, log provider versions, drift alerts |
| OTel convention changes | Pin version; adapter layer |
| Scope creep | Cut order in §9 |

## 12. Documentation and delivery (O14)
ADRs, architecture, threat model, runbooks, `RESULTS.md` with run IDs, >= 3 postmortems, 5–8 minute demo (live worker kill; bad harness blocked; trace explains a failure), and a reproduction test by someone else. Final audit against the Definition of Done in the spec.

## 13. First 10 actions
1. Create repo, `ROADMAP.md`, `HANDOFF.md`, `Makefile`, CI skeleton.
2. Full-read Permission to Retry and download its ancillary data.
3. Full-read StarHarness and AHE; write the E4 protocol note.
4. Run the engine spike (ADR-001) and decide on S4 candidates (ADR-009).
5. Build ERP/AP and IAM mock services with verifiers and the effect oracle.
6. Implement the seeded fault injector and provider-contract modes with replay tests.
7. Write 5 workflows with three-way splits and hash lock; scale to 30.
8. Implement the ledger state machine with Hypothesis crash-point tests before wiring any LLM.
9. Upgrade `RELATED_WORK.md` to full-read and run the contribution go/no-go.
10. Set up gateway cost tracking and spend caps.
