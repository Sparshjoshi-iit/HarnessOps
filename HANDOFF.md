# Handoff

## Current state

M0-C through M7 are complete. E1–E6 have each been run once per their frozen preregistrations.

- M0-C: ADR-001..009; ADR-001 measured Temporal vs a Postgres lease loop; ADR-009 checked AgentLedger/Lynx.
- M1-A: mock ERP/AP + IAM, seeded world, verifiers, append-only effect oracle, three provider-contract modes.
- M1-B: seeded fault injector; schedule = f(seed, run_id, call_index).
- M2-A: Postgres lease engine (runs/steps/leases/fencing, retry, resume); S1/S2; crash simulator + Hypothesis; zombie test.
- M2-B: S3 ledger (`INTENT`/`APPLIED`/`UNKNOWN`), stable key, reconciler, revalidation; `none` ends `UNKNOWN`.
- M2-C: E1 runner, 1512 saved runs, exact CIs, `make reproduce TARGET=E1`.
- M3: `harnessops/gateway/*` (cache, budgets, rate limit, circuit breaker, fallback, priced table); OTel GenAI spans; trace export; compose validated.
- M4: `harnessops/evals/*` (pass@1/pass^k, bootstrap, McNemar, Holm, ICC, required trials, deterministic report, judge kappa/bias); E2.
- M5: `harnessops/release/*` (gate, drift, shadow, canary rollback); three bad harnesses; `make demo-gate`; CI `release-gate`.
- M6: `harnessops/optimizer/*` (scripted harness model, split-isolated proposer, optimizer/random, DB-role isolation); E3/E4.
- M7: `harnessops/tenancy/*` (Postgres RLS store, tenant cache, tenant API); per-tenant gateway budgets + tenant trace attr; `harnessops/experiments/{e5,e6}.py`; Terraform plan-only; runbooks; SLOs.
- Build: fastapi, uvicorn, psycopg[binary], httpx, hypothesis, scipy, numpy, opentelemetry-sdk.

### Experiment headlines (real, scripted/simulated unless noted)

- E1: S1/S2 duplicate 50%, S3 0% (CI upper 2.17%); unauthorized retries S1/S2 100%, S3 0%.
- E2: power 12%→100% by size/severity; A/A false alarms 1–3%; ICC 0.159; required trials match the plan.
- E3: held-out advantage 0.162 on model-a, retained 80% on model-b; ablation shows only `tools` mattered (heuristic).
- E4: optimizer 0.162 vs random 0.118 held-out gain; gap 0; prediction hit 100%.
- E5: Pareto = cache, deterministic_controls, single_large; $/success 8.6e-5 … 9.5e-3.
- E6: in-process ASGI throughput 64→1233 req/s; p95 rises from 16 ms (c=1) to 47 ms (c=50) on this machine.
- Tenancy: RLS isolates rows; cross-tenant insert rejected; tenant-scoped cache/API/budgets/traces; 6 tests pass.

## Next step

M8 per `PROMPTS.md`: README (numbers link to saved run ids), architecture, STRIDE threat model, results report, >=3 postmortems, final RELATED_WORK, demo outline; audit Definition of Done; ensure a fresh clone passes `make setup && make reproduce`.

## Open risks

- O12 is partial: Postgres RLS/cache/budgets/traces are tested, but a per-tenant **secrets store** and **per-tenant cost reports** are not implemented.
- O13 is partial: compose validated but not run; Terraform is plan-only and `terraform plan` was **not run** (Terraform not installed); E6 uses an in-process ASGI harness, not Locust/k6; **fresh-clone deploy not run**.
- E3/E4 use a scripted harness model; E5/E6 scripted; E6 timing measured once.
- E2 external benchmark not run; E1 real-LLM + S4 not run; O8 spans/trace-export only.
- Postgres tests need WSL Postgres (`localhost:5432`); CI has no PG service.
- Local Python 3.13.3 vs pinned 3.12 (CI 3.12).

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make run-e1..e6` and `make reproduce TARGET=E1|E2|E3|E4|E5|E6`
- `make demo-gate`, `make gate`, `make gate CANDIDATE=prompt-regression`
- `python -m harnessops.gateway.trace_export`
- `docker compose -f infra/docker-compose.yml config`
