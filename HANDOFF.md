# Handoff

## Current state

M0-C through **M8** are complete. E1–E6 have each been run once per their frozen preregistrations;
every results table regenerates from saved runs.

- M0-C: ADR-001..009; ADR-001 measured Temporal vs a Postgres lease loop; ADR-009 checked AgentLedger/Lynx.
- M1-A/B: mock ERP/AP + IAM with verifiers + effect oracle + provider contracts; seeded fault injector.
- M2-A/B/C: Postgres lease engine (S1/S2) + S3 ledger; E1 runner (1512 saved runs, exact CIs).
- M3: gateway (cache/budgets/ratelimit/circuit/fallback/pricing) + OTel GenAI spans + trace export; compose validated.
- M4: eval service (pass@1/pass^k/bootstrap/McNemar/Holm/ICC/required trials/judge) + E2 (4000 decisions).
- M5: release controller (gate/drift/shadow/canary rollback) + 3 bad harnesses + `make demo-gate` + CI `release-gate`.
- M6: scripted optimizer (split-isolated proposer, per-edit predictions, DB-role isolation) + E3/E4.
- M7: tenancy (Postgres RLS, tenant cache/API/budgets/traces) + E5 cost frontier + E6 load; Terraform plan-only; runbooks; SLOs.
- M8: `README.md`, `docs/architecture.md`, `docs/threat-model.md`, `docs/results/REPORT.md`, `docs/postmortems/` (3), `docs/demo.md`, `docs/audit.md`; `make reproduce` regenerates all E1–E6 from saved runs; a fresh clone passed `make setup && make reproduce`.
- Build: fastapi, uvicorn, psycopg[binary], httpx, hypothesis, scipy, numpy, opentelemetry-sdk.

### Experiment headlines (real, scripted/simulated)

- E1: S1/S2 duplicate 50%, S3 0% (CI upper 2.17%); unauthorized retries S1/S2 100%, S3 0%.
- E2: power 12%→100%; A/A false alarms 1–3%; ICC 0.159; required trials match the plan.
- E3: held-out advantage 0.162 on model-a, retained 80% on model-b; ablation: only `tools` mattered.
- E4: optimizer 0.162 vs random 0.118 held-out gain; gap 0; prediction hit 100% (after fixing the proposer; see postmortem 001).
- E5: Pareto = cache, deterministic_controls, single_large.
- E6: 64→1233 req/s; p95 16→47 ms (this machine).
- Tenancy: RLS isolates rows; cross-tenant insert rejected; tenant cache/API/budgets/traces isolated.

## Next step

The build plan is complete through M8. Remaining follow-ups (not done, explicitly): apply the
`RELATED_WORK.md` §4 changes to `plan.md`; real-LLM confirmation for E1; external benchmark baselines;
per-tenant secrets store and cost reports (O12); run `terraform plan` / Docker Compose / Locust-k6;
record the demo video. See `docs/audit.md`.

## Open risks

- All experiments are scripted/simulated; no real provider calls or spend. E1 real-LLM + S4 and external
  benchmarks are not run.
- O12 partial: per-tenant **secrets store** and **cost reports** not implemented.
- O13 partial: compose validated but not run; Terraform plan-only and `terraform plan` not run; E6 is an
  in-process ASGI harness, not Locust/k6. Fresh clone **verified**.
- O8 spans + trace export only (no dashboards/Collector runtime/trace replay).
- Postgres tests need WSL Postgres (`localhost:5432`); CI has no PG service.
- Local Python 3.13.3 vs pinned 3.12 (CI 3.12).

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make reproduce` (all E1–E6) or `make reproduce TARGET=E1|…|E6`
- `make run-e1 .. make run-e6`
- `make demo-gate`, `make gate`, `make gate CANDIDATE=prompt-regression`
- `python -m harnessops.gateway.trace_export`
- `docker compose -f infra/docker-compose.yml config`
