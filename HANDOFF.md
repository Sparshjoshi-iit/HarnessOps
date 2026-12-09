# Handoff

## Current state

M0-C through M6 are complete. E1–E4 have each been run once per their frozen preregistrations.

- M0-C: `docs/adr/ADR-001..009`; ADR-001 measured Temporal vs a Postgres lease loop; ADR-009 checked AgentLedger/Lynx.
- M1-A: FastAPI mock ERP/AP + IAM, seeded world, verifiers, append-only effect oracle (not exposed), three provider-contract modes.
- M1-B: seeded fault injector; schedule = f(seed, run_id, call_index).
- M2-A: Postgres lease engine (runs/steps/leases/fencing, retry, resume); S1/S2; crash simulator + Hypothesis; zombie test.
- M2-B: S3 ledger (`INTENT`/`APPLIED`/`UNKNOWN`), key = sha256(run, step, canonical args), reconciler, revalidation; `none` ends `UNKNOWN`.
- M2-C: E1 runner, 1512 saved runs, exact CIs, `make reproduce TARGET=E1`.
- M3: `harnessops/gateway/*` (cache, budgets, rate limit, circuit breaker, fallback, priced table); OTel GenAI spans; `docs/results/trace-export.json`; compose validated.
- M4: `harnessops/evals/*` (pass@1/pass^k, bootstrap, McNemar, Holm, ICC, required trials, deterministic report, judge kappa/bias); E2, 4000 decisions, `make reproduce TARGET=E2`.
- M5: `harnessops/release/*` (gate, drift, shadow, canary rollback); three bad harnesses; `make demo-gate`; CI `release-gate`.
- M6: `harnessops/optimizer/*` (scripted harness model, split-isolated proposer, optimizer + random arms, DB-role isolation); `harnessops/experiments/{e3,e4}.py`; `make reproduce TARGET=E3|E4`.
- Build: fastapi, uvicorn, psycopg[binary], httpx, hypothesis, scipy, numpy, opentelemetry-sdk.

### E1 headline (scripted)
S1/S2 duplicate 84/168 (50%); S3 0/168 (CI upper 2.17%). Unauthorized retries: S1/S2 100%, S3 0%. Completion 504/504; lost 0.

### E2 headline (simulated)
Power 20×0.05=12% … 400×0.15=100%; A/A false alarms 1–3%; ICC(1) 0.159 (true 0.2); required trials match the plan; byte-identical report.

### M5 headline (scripted)
`make demo-gate`: good PASS; prompt/model/schema regressions BLOCKED; 100% block, 0% false block.

### M6 headline (scripted)
- Isolation: `ProposerView` denies selection/held-out; Postgres `optimizer_ro` reads search but gets `InsufficientPrivilege` on selection/held-out (test passes).
- E3: held-out advantage 0.162 on model-a; retained 80% on model-b; retune gain 0.130; ablation: tools 0.162/0.130, others 0 (the heuristic only raised tools).
- E4: optimizer gain 0.162 (search/selection/held-out), random 0.118, gap 0.000, prediction hit rate 100%, no failed predictions. E3/E4 reports are byte-identical on reproduce.

## Next step

M7 per `PROMPTS.md`: multi-tenancy (Postgres RLS, per-tenant secrets/budgets/policies, cross-tenant negative tests) and E5 (cost frontier) + E6 (load with a fixed-latency mock); Terraform plan-only, runbooks, SLOs.

## Open risks

- The optimizer and E3/E4 use a scripted harness-quality model, not real harness artifacts or an LLM. The ablation shows only `tools` tuned (heuristic convergence).
- The DB-role isolation test creates `optimizer_ro`; `harness` needed CREATEROLE (granted locally). Container isolation is represented by the read-only view + DB role, not a live container.
- M3/M4/M5/M6 use fake/simulated models; no real provider or paid call.
- E2 external benchmark not run. O8 spans/trace-export only.
- E1 scripted-model only; real-LLM + S4 not run.
- Postgres tests need WSL Postgres (`localhost:5432`); CI has no PG service.
- Local Python 3.13.3 vs pinned 3.12 (CI 3.12).

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make run-e1 && make reproduce TARGET=E1`, `make run-e2 && make reproduce TARGET=E2`
- `make run-e3 && make reproduce TARGET=E3`, `make run-e4 && make reproduce TARGET=E4`
- `make demo-gate`, `make gate`, `make gate CANDIDATE=prompt-regression`
- `python -m harnessops.gateway.trace_export`
