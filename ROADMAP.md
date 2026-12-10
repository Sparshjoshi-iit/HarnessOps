# Roadmap

Status legend: `working` | `partial` | `not started`.

A status may only change once it is proven by a command and its captured output.

## Objectives

| # | Objective | Status | Proving command | Output |
|---|---|---|---|---|
| O1 | Mock enterprise world (ERP/AP, CRM, ticketing, email, IAM) with seeded data and verifiers | partial | `pytest tests/world` | 11 passed (ERP/AP + IAM only; CRM/ticketing/email and durable oracle pending) |
| O2 | Fault injector (latency, 429/500, duplicate webhooks, partial writes, schema drift, worker kill) | partial | `pytest tests/faults` | 9 passed |
| O3 | Workflow library (>=30 workflows, hidden variants, frozen search/selection/held-out/test splits) | working | `pytest tests/workflows` | 5 passed (32 workflows, 4 families, verifiers + forbidden effects, frozen `splits.lock`; 20% sample in `docs/results/workflow-sample.md`) |
| O4 | Harness registry (versioned prompts/tools/policies/memory/middleware/model with hashes and lineage) | working | `pytest tests/harness` | 3 passed (content-addressed hash, lineage, diff, deploy/rollback, component tags) |
| O5 | Durable execution (Temporal or lease engine; leases, fencing, retries, cancellation) — reference implementation | working | `pytest tests/exec` | 10 passed (own Postgres engine: leases/fencing/retry/resume/cancel; Temporal comparison not run) |
| O6 | Side-effect ledger (idempotency keys, intent-then-effect, unknown-outcome, reconciliation) | working | `pytest tests/ledger` | 17 passed (in-memory + Postgres stores; reconciler + revalidation) |
| O7 | Model gateway (OpenAI-compatible router, fallback, caching, budgets, rate limits, circuit breaking) | working | `pytest tests/m3` | 9 passed (fake + Groq providers; cache, budgets, rate limit, circuit breaker, fallback) |
| O8 | Observability (OTel GenAI spans, dashboards, trace replay) | partial | `pytest tests/m3` | 9 passed (spans, trace export, replay explainer); Grafana dashboard scaffold in `infra/grafana` (not wired/run) |
| O9 | Evaluation service (offline suites, repeated trials, pass^k, bootstrap, paired comparisons, judge calibration) | partial | `pytest tests/m4` | 12 passed (pass@1/pass^k, cluster+paired bootstrap, McNemar, Holm, ICC, required trials, deterministic report, judge kappa/bias; no real judge or external benchmark) |
| O10 | Release controller (CI gate, shadow, canary, rollback, drift alerts) | working | `make demo-gate` | 3/3 bad harnesses blocked (prompt/model/schema), 0% false block; CI job `make gate` (scripted harnesses) |
| O11 | Harness optimizer (trace-driven edits with per-edit predictions; held-out isolation) | working | `pytest tests/m6` | 6 passed (scripted proposer, per-edit predictions verified, split isolation + DB-role access-denied test) |
| O12 | Multi-tenancy (data, secrets, budgets, policies isolation; per-tenant reports) | working | `pytest tests/m7` | 9 passed (RLS, cache/API/budgets/traces, in-memory secrets, cost report, per-tenant policy engine) |
| O13 | Cloud and operations (Docker Compose, CI, IaC, load tests, SLOs, runbooks) | partial | `make reproduce TARGET=E6` | compose validated, Terraform plan-only, SLOs/runbooks, E6 load table; fresh-clone deploy verified (make setup && make reproduce); terraform plan not run |
| O14 | Documentation (ADRs, architecture, threat model, results, postmortems, demo) | working | `make reproduce` | README, architecture, STRIDE threat model, REPORT, 3 postmortems, demo outline, DoD audit; fresh clone passed `make setup && make reproduce` |

## Experiments

| # | Experiment | Status | Proving command | Output |
|---|---|---|---|---|
| E1 | Chaos (kill, delay, duplicate, drop across recovery strategies) | partial | `make reproduce TARGET=E1` | 1512 scripted runs; real-model confirmation run (5 calls, `openai/gpt-oss-20b`, 4/5 non-empty; one hit the 512-token reasoning budget) in `docs/results/E1-real.json`; full real-LLM chaos + S4 not run |
| E2 | Regression power (detection power and false alarms vs trial count) | working | `make reproduce TARGET=E2` | byte-identical report (same SHA256) from 4000 saved decisions; ICC≈0.16; external benchmark not run |
| E3 | Transfer (harness tuned on A run on B; component ablation) | working | `make reproduce TARGET=E3` | held-out advantage 0.162 on model-a, retained 80% on model-b; ablation table; byte-identical report |
| E4 | Evolution (human vs optimizer vs random edits under equal budget) | working | `make reproduce TARGET=E4` | optimizer held-out gain 0.162 vs random 0.118, gap 0, prediction hit rate 100%; byte-identical report |
| E5 | Cost frontier (routing/cascade/cache/code-style/deterministic controls) | working | `make reproduce TARGET=E5` | Pareto: cache, deterministic_controls, single_large; byte-identical report |
| E6 | Load (concurrent tenants, queue depth, bottleneck) | working | `make reproduce TARGET=E6` | throughput 64→1233 req/s, p95 rises at 50 concurrency (this machine); byte-identical report |
