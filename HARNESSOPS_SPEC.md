# HarnessOps: release engineering and reliability for enterprise agent automations

## Problem statement
Teams ship agent automations (vendor onboarding, invoice matching, access requests, incident triage) by editing prompts, tools, policies and model settings in place. Regressions show up in production. Nobody can say which change caused a failure, whether a model swap is safe, whether a crash duplicated a payment, or what a successful task costs.

Build an open platform and an empirical study that treat the agent harness (prompts, tools, policies, memory and middleware, model choice) as a versioned, testable, deployable artifact. The study measures which engineering controls improve reliability per dollar, and which ones do not.

## Research questions
1. **Durability.** Under injected failures (worker crashes, timeouts, duplicate deliveries, rate limits), how do plain retries, checkpoint-and-resume, and durable execution with an idempotent side-effect ledger compare on completion, duplicate effects and unknown outcomes?
2. **Regression gating.** How many trials does an offline suite need to detect a harness or model regression with stated power? How well do small suites predict held-out and online results?
3. **Model-harness transfer.** Does a harness tuned for model A keep its advantage on model B? What does retuning cost?
4. **Automated harness evolution.** Under an equal budget, does trace-driven self-editing beat a human-written harness on held-out tasks, or does it overfit the optimization set?
5. **Cost-quality frontier.** Which combination of routing, cascading, caching and code-style tool use gives the best cost per successful task?

## Targets (fix before running experiments; report honestly if missed)
| Area | Target |
|---|---|
| Duplicate irreversible effects | 0 in at least 500 injected-crash runs, reported with the 95% upper bound (about 3/n when zero are observed) |
| Recovery | Every crashed run resumes or fails with an explicit reason; zero silent losses |
| Regression detection | Detect a stated absolute drop in task success with at least 80% power at alpha 0.05; the required trial count is computed, not guessed |
| False alarms | Measured false-regression rate on unchanged harnesses |
| Reliability | Report pass^k (all k repeated trials succeed), not only single-run pass rate |
| Overfitting | Report the dev-vs-held-out gap for every optimized harness |
| Cost | Report dollars and tokens per successful task for every configuration |
| Reproducibility | One command regenerates every results table from cached traces |

## System objectives
| # | Component | What to build | Acceptance test |
|---|---|---|---|
| 1 | Mock enterprise world | FastAPI services for ERP/AP, CRM, ticketing, email, identity and access, with seeded data and programmatic state verifiers | Every workflow has a verifier that reads final world state |
| 2 | Fault injector | Latency, 429/500 errors, duplicate webhooks, partial writes, schema drift, worker kill | Faults are seeded and replayable |
| 3 | Workflow library | At least 30 workflows with hidden variants and train/dev/test splits | Splits are frozen and hashed before tuning |
| 4 | Harness registry | Prompts, tool schemas, policies, memory rules, middleware and model config stored as files with content hashes, versions and lineage | Any run can be traced to the exact harness version and rolled back |
| 5 | Durable execution | Temporal (self-hosted) or own lease-based engine on Postgres; leases, fencing tokens, retries, cancellation | Killing a worker mid-run never loses the run |
| 6 | Side-effect ledger | Idempotency keys, intent-then-effect records, explicit unknown-outcome state, reconciliation | Duplicate-effect experiment passes the target |
| 7 | Model gateway | OpenAI-compatible router with fallback, caching, per-tenant budgets, rate limits, circuit breaking | Budget exhaustion stops a run cleanly |
| 8 | Observability | OpenTelemetry GenAI spans for runs, steps, tool calls and costs; dashboards; trace replay | Any failed run is explainable from its trace |
| 9 | Evaluation service | Offline suites, repeated trials, pass^k, bootstrap intervals, paired comparisons, judge calibration against human labels | Same inputs produce the same report |
| 10 | Release controller | CI gate on eval results, shadow mode, canary percentage, automatic rollback, drift alerts for model or tool changes | A seeded bad harness is blocked or rolled back |
| 11 | Harness optimizer | Agent proposes edits from trace analysis; each edit has a stated prediction verified on the next round | Optimizer cannot read held-out tasks |
| 12 | Multi-tenancy | Tenant isolation for data, secrets, budgets and policies; per-tenant cost reports | Cross-tenant access tests fail safely |
| 13 | Cloud and operations | Docker Compose, CI, infrastructure as code, load tests, SLOs, runbooks | Clean deploy from a fresh clone; load test report |
| 14 | Documentation | ADRs, architecture, threat model, results report, postmortems of your own failures, demo video | A stranger can reproduce one results table |

Optional integration: use the TaintGate policy engine as a harness component, so security policy is versioned and tested like everything else. Keep it behind an interface so the two projects stay separable.

## Data
- **Own mock world and workflows** are the main data. Generate by script from fixed seeds and hand-check a sample.
- **External benchmarks** (verify availability and license before use, and record commit hashes): tau-bench and tau2-bench, AutomationBench, ITBench, Terminal-Bench 2.0, Harness-Bench if released. Some need heavy setup or third-party platforms; skip any that do not run locally.
- Keep a held-out split that no optimizer, prompt tuning or threshold choice ever sees. Deduplicate across sources.
- Write the analysis plan (metrics, tests, stopping rules) in PREREGISTRATION.md before the main runs.

## Technology choices
| Layer | Choice |
|---|---|
| Core | Python 3.12, FastAPI, Pydantic |
| Durable execution | Temporal OSS or own engine on Postgres. Check memory use on the target host before committing |
| Storage | PostgreSQL with an append-only, hash-chained audit table |
| Telemetry | OpenTelemetry SDK and Collector, GenAI semantic conventions, Prometheus, Grafana, Jaeger or Tempo |
| LLM observability UI | Optional Langfuse or Phoenix. Check self-hosting resource needs first; an own eval store in Postgres is the fallback |
| Evaluation | Own harness plus pytest, Hypothesis, scipy/statsmodels for tests and intervals |
| Models | Free API tiers for development, open-weight model on a free or institute GPU for large runs; caching and spend caps required |
| Delivery | Docker Compose, GitHub Actions, Terraform, optional k3s |
| Load testing | k6 or Locust |
| UI | Streamlit or a small web app: run explorer, harness diff, eval comparison |
| Hosting | Free-tier cloud VM for control plane only (design for 2 Arm cores and 12 GB; confirm the current allowance). No model serving on it |

## Experiments
- **E1 Chaos.** Kill workers, delay and duplicate tool calls, drop responses, across the three recovery strategies. Count duplicate effects, unknown outcomes, lost runs and recovery time.
- **E2 Regression power.** Inject controlled regressions (prompt edit, weaker model, tool schema change). Measure detection power and false alarms versus trial count.
- **E3 Transfer.** Tune a harness for one model, then run unchanged on others. Measure the gap and the retuning cost.
- **E4 Evolution.** Compare human harness, optimizer-edited harness and random edits under equal budgets, on dev and held-out sets.
- **E5 Cost frontier.** Single model, cascade, router, cache, code-style tool use. Plot cost against success and mark the Pareto frontier.
- **E6 Load.** Concurrent tenants and queue depth; find the bottleneck and report limits honestly for the hosting size used.

## Metrics
State-verified task success, pass^k, duplicate-effect rate, unknown-outcome rate, mean time to recovery, p50 and p95 latency, tokens, dollars per successful task, false-alarm rate, detection power, evaluation cost, dev-versus-held-out gap. Use several seeds, bootstrap confidence intervals and paired tests, and report negative results.

## Milestones
- M0: reading, related-work notes, ADRs, preregistration draft.
- M1: mock world, workflows, verifiers, fault injector, baseline harness (objectives 1-4).
- M2: durable execution and ledger (5, 6) with E1.
- M3: model gateway and observability (7, 8).
- M4: evaluation service and baselines on at least one external benchmark (9) with E2.
- M5: release controller and CI gating (10).
- M6: optimizer, E3 and E4 (11).
- M7: cost frontier, multi-tenancy, load tests (12, 13) with E5 and E6.
- M8: documentation, report, demo (14).

## Definition of done
- Every objective is marked working, partial or not started in ROADMAP.md, with the command and output that prove it.
- Every number in the README comes from a saved run that the reproduce command regenerates.
- At least one experiment contradicts or weakens an initial assumption, and the report says so.
- You can explain every component, a failure you hit and what you changed.

## Prior work to check before claiming anything new
Temporal and its LangGraph and agent-SDK integrations; AgentLedger, Lynx and Aetheris (durable agent runtimes); the "Permission to Retry" study of authorization and recovery (arXiv 2610.31916); Agentic Harness Engineering (arXiv 2604.25850); Meta-Harness (arXiv 2603.28052); StarHarness (arXiv 2608.24804); Harness-Bench (arXiv 2605.27922); Harness Engineering for Predictable Agentic Systems (arXiv 2608.26197); Harness Engineering source-code study (arXiv 2609.00006); OpenTelemetry GenAI conventions; Langfuse and Phoenix. Write RELATED_WORK.md stating overlaps. The contribution is a careful, reproducible comparison and a working release process, not a new runtime.

## Rules for the coding agent
- Keep the full scope. Track every item in ROADMAP.md and keep HANDOFF.md current so any tool or model can continue.
- Build in milestone order. Write tests first, include failure cases, run them and show real output. Never weaken tests to pass.
- Never fabricate results, citations or completed features. Never claim exactly-once; state the narrower guarantee the ledger actually provides.
- Verify every library, license and current API against official docs before use. Flag anything paid or unavailable on arm64.
- Secrets live in a git-ignored .env. Ask before creating any cloud resource or spending money.
- Fault injection and any attack tests run only against the local mock world.
