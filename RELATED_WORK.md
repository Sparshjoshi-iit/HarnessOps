# RELATED_WORK.md — HarnessOps (v2, full-read pass)

Date: 2026-12-09. Method: full text of arXiv PDFs/HTML for 2610.31916, 2608.24804, 2604.25850, 2603.28052, 2605.27922, 2608.26197, 2609.00006; README text for AgentLedger and Lynx; abstract pages for LIMBO (2609.29095) and "Rethinking the Evaluation of Harness Evolution" (2607.12227). Aetheris was seen only as a search snippet (not read). Items marked [abstract only] still need a full read.

Correction to the earlier abstract-level pass: Harness-Bench's current version (v2, 15 Oct 2026) has 300 tasks, 7 harnesses and 10 backends. The "106 tasks / 5,194 trajectories" figures I gave earlier belong to an older abstract and must not be used.

## 1. Two papers that change the plan most

### LIMBO — "Where Does Exactly-Once Live?" (2609.29095) [abstract only]
- Deterministic sandbox of six services, twelve fault modes, every episode graded against a ledger of committed effects. 25,930 episodes across nine models, three production harnesses, two contract variants and fifteen recovery conditions.
- Findings: when a read-back can reveal what happened, the model decides (frontier models duplicated a write after a lost acknowledgement in 0.5% of cases). When it cannot (request still in flight, or delivered twice), frontier models duplicated in 56% and 74% of episodes, and the tool contract explained 81% of variance. Idempotency keys on every write lowered duplicates from 28% to 4%. The harness barely mattered. Agents reported success in 90% of episodes in which they had duplicated an effect. The authors prove no verification-only policy is exactly-once under late commits without a bound on in-flight time.
- Impact on us: this is the closest published work to E1 with real LLM agents. Our E1 cannot be framed as "which factor causes duplicates" (LIMBO did that at larger scale). Our distinct angle is a durable-execution recovery layer (checkpoint, lease, fencing, ledger with UNKNOWN state) compared against plain retry and checkpoint-resume, in the same release process. The result "harness barely matters, contract matters" is also a direct warning for E3/E4: tune where it can matter.

### Rethinking the Evaluation of Harness Evolution (2607.12227) [abstract and project page only]
- Reports that harness evolution does not consistently beat simple test-time scaling (repeated sampling) under matched feedback and inference budgets on Terminal-Bench 2.1 (GPT-5.4, Claude Opus 4.6), and generalizes only marginally to held-out tasks. Without reliable verifiable feedback, self-generated signals can hurt.
- Impact on us: E4 must include a matched-budget test-time-scaling arm (best-of-N, or repeated sampling with the verifier-free selection rule), not just "random edits". Our state verifiers give us the reliable external signal the paper says is needed, which is a legitimate difference.

## 2. Per-paper notes

### Permission to Retry (2610.31916), Arya.ai, 23 Oct 2026 — full read
- Claim: checkpoint state, permission to dispatch, evidence of an external effect and permission to reconcile are distinct obligations; recovery policies should be checked separately for safety, completion and unresolved obligations.
- Setup: 336 histories = 2 native hosts (LangGraph 1.2.16 with SQLite checkpointer; Temporal Python SDK 1.34.0 with CLI server 1.9.1) x 14 schedules x 3 provider contracts x 4 authored policies. Single synthetic refund action, no LLM involved. Provider contracts: P1 stable-key dedupe within a horizon, P2 queryable but no dedupe, P3 opaque. Scoring by a provider effect ledger hidden from the application. Campaign frozen in source revision before collection.
- Results (per host, 42 histories per policy): cached retry 30 passing, 12 repeated deliveries exceeding the effect allowance; revalidate-before-retry 36 passing, six still-authorized retries duplicated effects; stable-key retry 31 passing; ledger reconciliation 42 passing, with 21 checked completions, 15 denials and six unknown outcomes with reservations retained. All 168 paired host cells agreed. Whole replacement-worker wall time median 261 ms (LangGraph) vs 2,150 ms (Temporal), dominated by the 2 s timeout in the Temporal path.
- Threats noted by authors: same-project origin of policies, provider and checker; one canonical action; finite deterministic corpus, no frequency estimates; no public execution repository (derived tables only); AI tools assisted authoring.
- What we replicate: hidden effect oracle, three provider contracts, separate reporting of safety / completion / unresolved, frozen-before-collection discipline, unknown outcomes retained instead of resolved by guess.
- What we differ on: real agent runs with LLM-chosen actions, many workflows rather than one action, randomized fault schedules at scale (>= 500 crash runs per strategy with CIs), cost per successful task, integration with a release process.

### StarHarness (2608.24804), ServiceNow — full read
- Method: frozen model, edit the Stirrup harness (prompts, tool schemas, MCP, skills, subagents). Evolution pool K about N/2, stratified by baseline failure mode, score and verifier pass rate; split into proposer-visible search tasks and proposer-hidden selection tasks with matched distributions; remaining tasks are held out. Per round: proposal, scoped validation (no task-ID branching, no verifier content in prompts), single-task test flip, hidden selection evaluation, accept only on selection improvement. Hill climbing and tree search on one benchmark.
- Benchmarks: ITBench SRE (40 scenarios), EnterpriseOps-Gym ITSM (103 tasks), AutomationBench Finance (100 tasks).
- Results with GPT-5.4: full-benchmark gains of +35.0, +20.4, +26.1 points (40.0 to 75.0; 23.3 to 43.7; 57.1 to 83.2) after 4, 12 and 5 accepted patches. Held-out gains +31.7, +15.1, +29.3 points. Frozen transfer to GPT-5.4-mini, GPT-5.5 and Qwen models gave gains of roughly +10 to +46 points. Cost per task fell 17%, 53%, 29%. Authors say they cannot isolate the causal effect of individual patches. The comparison to GEPA on Pi is descriptive because systems differ.
- Notes: single runs per configuration, no random-edit or matched-budget resampling arm reported; evolution and transfer used one family of proposer/agent models.
- What we replicate: three-way split with proposer-hidden selection, failure stratification, scoped patch guardrails, test-flip gate.
- Where we add: matched-budget test-time-scaling and random-edit arms, repeated trials with pass^k, power analysis for selection decisions.

### Agentic Harness Engineering (2604.25850), Fudan — full read
- Method: seven component types as files (system prompt, tool description, tool implementation, middleware, skill, sub-agent configuration, long-term memory); an Agent Debugger distills traces into layered evidence; each edit carries a change manifest with predicted fixes and at-risk regressions; the next round verifies and reverts at file level. Minimal bash-only seed. At least 2 rollouts per task.
- Results: Terminal-Bench 2 pass@1 69.7% to 77.0% in ten iterations (about 32 hours). Evolved on all 89 tasks (no within-benchmark held-out); transfer to SWE-bench-verified: 75.6% vs 75.2% seed with about 12% fewer tokens; cross-model gains of +2.3 to +10.1 points. Ablation: memory only 75.3%, tool only 73.0%, middleware only 71.9%, system prompt only 67.4% (below the 69.7% seed). Single-component gains sum to more than the full gain (components interact non-additively). Fix prediction precision 33.7% and recall 51.4% vs random baselines 6.5% and 10.6%; regression prediction only 11.8% and 11.1% vs 5.6% and 5.4%.
- Authors' limits: step budget and timeout were fitted to the evolution model, which confounds transfer; governance of self-modification is incomplete.
- What we adopt: file-level components with tags, change manifest with predictions, scoring predictions against random baselines, component ablations, minimal seed to keep attribution clean.
- Note: the source-code study (2609.00006) cites a different SWE-bench figure (71.9%) for AHE; use the AHE paper's own numbers.

### Meta-Harness (2603.28052), Stanford — full read
- Method: a coding-agent proposer (Claude Code with Opus 4.6 in their runs) reads all prior candidates' code, scores and traces through a filesystem (median 82 files per iteration); about 60 harnesses over 20 iterations; Pareto frontier output.
- Results: text classification 48.6% vs 40.9% for ACE with 11.4k vs 50.8k context tokens; compared with OpenEvolve, TTT-Discover, GEPA and a Best-of-N control on a search set; ablation: scores-only median 34.6, scores plus summary 34.9, full traces median 50.0. Math retrieval: +4.7 points on average over five held-out models. TerminalBench-2: 76.4% on Opus 4.6, 37.6% on Haiku 4.5, but search and final evaluation use the same 89 tasks, which the authors call a discovery setting.
- What we adopt: raw-trace filesystem access for the proposer, Pareto reporting of accuracy vs cost, Best-of-N-style compute-matched control, regex audits for task-string leakage.
- Note: a compute-matched Best-of-N control already exists here, so "equal-budget baseline" is not new by itself.

### Harness-Bench (2605.27922, v2), Peking University — full read
- 300 sandboxed tasks (274 general, 26 multimodal), 1,408 scored modules, artifact-only oracles with partial credit and safety gates; 7 harnesses x 10 backends, each combination run once; metrics: mean score, R0.8, R1 (full credit), cost.
- Findings: general-task R0.8 about 50.8% vs R1 about 26.2%; no harness best across all backends; interaction residual analysis; choosing a harness per model on training tasks improved held-out full-credit rate by 2.5 to 2.7 points; higher cost does not imply better delivery (one harness cost 2.97 times another with lower full credit); the quality-cost frontier changes with the completion standard. DeepSeek V4 Pro and Flash are among the backends.
- Limits stated: single run per combination; 300 tasks from selected workflows.
- What we adopt: report mean score, a threshold metric and full-credit rate separately; interaction residuals for E3; frontier plotted under each completion standard for E5. Candidate external benchmark (code at github.com/Qihoo360/harness-bench per the paper; check licence).

### Harness Engineering for Predictable Agentic Systems (2608.26197), independent researcher — full read
- Four model x task cells (Qwen-2.5-7B, Gemma-3-27B; finance ECL and legal clause), N=100 per cell. First-pass harness (finite state, forced tool choice, validation, bounded retry): reproducibility improved in one cell, worsened in two. Cause traced to free-text plan wording; adding schema-validated Structured Planning gave reproducibility 1.000 in three of four cells (0.98 in the fourth). Token use down 15 to 17% vs baseline; latency down for Qwen, up 41 to 47% for Gemma.
- Limits: two synthetic linear pipelines, two small open-weight models, third-party aggregator infrastructure, no mechanism for the Gemma latency effect.
- Use: motivates per-layer diagnostics and per-model cost reporting in E5; weak external validity, so treat as a hypothesis source only.

### Harness Engineering source-code study (2609.00006) — read (intro, definitions, related work)
- Eleven coding harnesses at pinned July 2026 sources. Seven subsystems: agent loop, LLM integration, tools and actions, memory and context, safety and permissions, orchestration, extensibility. Thirteen observations and a 29-pattern catalog. Not a benchmark; no ranking.
- Use: vocabulary and a sanity check for the registry layout. For editable-file tags, AHE's seven component types are closer to what an optimizer edits, so use those as primary tags and this taxonomy for documentation.

### AgentLedger (github.com/yaogdu/AgentLedger) — README read
- Apache-2.0. Python reference runtime (3.11 or newer), Go/TypeScript/Rust baselines under a shared contract; SQLite default, Postgres/MySQL and S3/MinIO optional. Provides durable runs, steps, leases, fencing tokens, retries, cancellation, checkpoint resume, Tool Ledger with idempotency keys and pending-verification state, evidence bundles, replay, cost and failure attribution, inspector HTML. States explicitly that it is not exactly-once and gives a narrower guarantee (ledger entry, idempotency key, audit trail, explicit unknown-state handling). Designed to compose with Temporal, LangGraph and Langfuse.
- Impact: O5/O6 duplicate its design. Use as S4 candidate and as a design reference for ADR-002; do not present our ledger as new.
- Not yet checked: arm64 behaviour, test coverage, whether the Tool Ledger resolves unknowns by reconciliation or only by manual `ledger-resolve`.

### Lynx (github.com/hadihonarvar/lynx) — README read
- Apache-2.0, small project (12 stars at read time). Stateless policy kernel with five verdicts, budgets, kill switch, repetition gate, hash-chained audit sink, and opt-in durable runs through a user-supplied RunStore (unique key on run and sequence acts as the claim; no leases). Flags a retried action with `uncertain_retry` after a crash between execution and journaling so policy can deny or escalate.
- Use: S4 candidate; design reference for the hash-chained audit table and policy-gated retry.

### Aetheris — snippet only [not read]
- Search snippets describe an event-sourced durable execution runtime with at-most-once side-effect claims. Treat as unverified vendor claim; read source before including in S4.

## 3. Go/no-go on contribution candidates

| # | Candidate | Closest prior work | Verdict |
|---|---|---|---|
| C1 | Recovery strategies on end-to-end agent tasks with hidden effect oracle | Permission to Retry (scripted, one action); LIMBO (25,930 LLM episodes, but studies model/harness/contract factors, not durable recovery layers) | Keep, reframed: compare recovery strategies (retry, checkpoint, durable plus ledger, optionally existing runtimes) and report completion, duplicates and unresolved outcomes together with cost. Do not claim new insights about contracts or models; cite LIMBO for those |
| C2 | Power and false-alarm analysis for harness regression gates | None found in this pass | Keep as primary candidate, pending a targeted search on regression testing for LLM agents |
| C3 | Release controller with shadow, canary, rollback evaluated on seeded bad harnesses | None found in this pass | Keep, pending targeted search |
| C4 | Equal-budget human vs optimizer vs random edits with held-out isolation | Meta-Harness (Best-of-N control, same-task discovery setting for TB2); Rethinking (matched test-time scaling, held-out); StarHarness (held-out, no matched control reported); AHE (no within-benchmark held-out) | Reframe as a replication on enterprise workflows with state verifiers: add matched test-time-scaling arm, random-edit arm and prediction scoring. Not a novelty claim |
| C5 | Cost per successful task across routing, cascade, cache, code-style tools and deterministic controls | Harness-Bench (cost per harness-model), predictable-systems study (small), StarHarness (cost reductions as byproduct) | Keep as a measurement contribution; low novelty risk if framed as a frontier study |

## 4. Required changes to plan.md (apply as v3)

1. Section 1 (contribution): replace C1 and C4 wording with the reframed versions above; add LIMBO and Rethinking to the prior-art table; add a sentence that O5/O6 follow AgentLedger-style design.
2. E1: add a factor "tool contract with in-flight late commits and duplicated delivery" because LIMBO shows these are the faults where models and verification-only policies fail; make the ledger's UNKNOWN state and a bounded-wait reconciliation an explicit condition; report agent-claimed success vs oracle-verified outcome (LIMBO: agents claimed success in 90% of duplicate episodes). Add an arm with idempotency keys attached by the gateway (a "key-guard"), since LIMBO found it transfers across harnesses.
3. E1 claims: do not state that the ledger prevents duplicates under late commits for tools without keys or natural-key lookup; state that outcomes remain UNKNOWN.
4. E2: add a cross-check run on Harness-Bench or tau2-bench after licence check; adopt the three-metric reporting (mean score, threshold, full credit).
5. E3: add interaction-residual analysis (model x harness) following Harness-Bench; keep the component ablation (prompt, tools, middleware, memory) and pre-register the hypothesis that the system prompt alone transfers worst, with the AHE result as context, not as expectation.
6. E4: arms become human, optimizer, random edits, matched test-time scaling (best-of-N or repeated sampling) and, if feasible, a StarHarness-style stratified pool vs random pool. Score the optimizer's predictions against random-prediction baselines (precision and recall for fixes and regressions, as AHE does). Reserve the held-out set and run a leakage audit (regex for task IDs and answer strings, as in Meta-Harness and StarHarness guardrails).
7. Optimizer guardrails: forbid task-ID branching and verifier text in prompts; require a single-task test flip before full evaluation (StarHarness).
8. Seed harness: start from a minimal harness so every added component earns its place (AHE).
9. Add `pass^k` and repeated trials everywhere; Harness-Bench ran each combination once, so repeated trials are an upgrade.
10. ADR-009: S4 candidates are AgentLedger (Python, Apache-2.0) and Lynx (Apache-2.0); Aetheris only after reading its source.
11. M0: add a targeted literature search for regression testing and canary release of LLM agents (for C2 and C3) before committing to those claims.

## 5. Open reading items
- LIMBO full text (fault catalog, contract variants, guard design).
- Rethinking the Evaluation of Harness Evolution full text (budget matching and held-out protocol).
- CapLease (2608.01710), AID-Guard (2608.21159), ACRFence (2603.20625), ZeroGate (2609.25443), Matoi (2610.21394), ResidualAuth (2609.08062) as cited by Permission to Retry; relevant to authority-aware retry in E1.
- tau2-bench, AutomationBench, ITBench, EnterpriseOps-Gym licences and local run requirements.
- Aetheris source; AgentLedger `RUNTIME_SPEC.md` and `DESIGN_AND_IMPLEMENTATION.md`.
- Langfuse and Phoenix resource requirements.
