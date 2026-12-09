# Handoff

## Current state

M0-C through M5 are complete. E1 and E2 have each been run once per their frozen preregistrations.

- M0-C: `docs/adr/ADR-001..009`; ADR-001 measured Temporal vs a Postgres lease loop; ADR-009 checked AgentLedger/Lynx (Apache-2.0, pure-Python).
- M1-A: FastAPI mock ERP/AP + IAM, seeded world, verifiers, append-only effect oracle (not exposed), three provider-contract modes.
- M1-B: seeded fault injector; schedule = f(seed, run_id, call_index).
- M2-A: Postgres lease engine (runs/steps/leases/fencing, retry, resume); S1/S2 behind one `RecoveryStrategy`; crash simulator + Hypothesis; zombie test.
- M2-B: S3 ledger (`INTENT`/`APPLIED`/`UNKNOWN`), key = sha256(run, step, canonical args), reconciler, revalidation; `none` ends `UNKNOWN`; duplicates via oracle. See `docs/ledger-guarantee.md`.
- M2-C: E1 runner, 1512 saved runs, exact CIs in `docs/results/E1.md`, `make reproduce TARGET=E1`.
- M3: `harnessops/gateway/*` (cache, budgets, rate limit, circuit breaker, fallback, priced table, fake providers); OTel GenAI spans; `docs/results/trace-export.json`; `infra/docker-compose.yml` (validated, not run).
- M4: `harnessops/evals/*` (pass@1/pass^k, bootstrap, McNemar, Holm, ICC, required trials, deterministic report, judge kappa/bias); `harnessops/experiments/e2.py`, 4000 decisions, byte-identical `docs/results/E2.md`, `make reproduce TARGET=E2`.
- M5: `harnessops/release/*` (gate on paired eval, drift alerts, shadow, canary with rollback on verifier/SLO/cost breach); three seeded bad harnesses; `make demo-gate`; CI `release-gate` job (`make gate`).
- Build: fastapi, uvicorn, psycopg[binary], httpx, hypothesis, scipy, numpy, opentelemetry-sdk.

### E1 headline (real, scripted)

- Duplicates: S1/S2 84/168 (50.0%) per contract; S3 0/168 (0.0%, CI upper 2.17%). Fisher p = 8.6e-95; McNemar b=252,c=0 p = 2.8e-76.
- Unauthorized retries (revoked): S1/S2 100%; S3 0%. Unknown: S3 `none` 100%; S3 key/natural_key 50%; S1/S2 50%. Completion 504/504; lost 0.

### E2 headline (real, simulated)

- Power: 20×0.05 = 12%, 100×0.10 = 92%, 400×0.05 = 96%, 200×0.10 = 100%, 400×0.15 = 100%. A/A false alarms 1–3%.
- ICC(1) estimate 0.159 (true 0.2); design effect (m=5) 1.635. Required trials match the plan (1531/385/171). Byte-identical report.

### M5 headline (real, scripted)

- `make demo-gate`: good PASS; prompt-regression BLOCKED (drop 0.235, p=2.4e-37); weaker-model BLOCKED (model drift + drop 0.161); schema-break BLOCKED (schema drift + drop 0.297). Block rate 100%, false-block 0%.
- `make gate` passes good; `make gate CANDIDATE=prompt-regression` exits 1 (blocks).

## Next step

M6 per `PROMPTS.md`: harness optimizer (search/selection/held-out isolation, per-edit predictions), E3 (transfer + component ablation) and E4 (equal-budget human/optimizer/random), isolation test. Scripted/no paid LLM unless approved.

## Open risks

- M5 uses scripted harnesses, not real harness artifacts; canary/shadow are simulated (no live traffic).
- E2 external benchmark not run; no real judge/human labels.
- M3/M4/M5 use fake/simulated models; no real provider or paid call. Compose validated but not run.
- O8 spans + trace-export only; dashboards/replay pending.
- E1 scripted-model only; real-LLM confirmation and S4 not run.
- Postgres tests need WSL Postgres (`localhost:5432`); CI has no PG service.
- Local Python 3.13.3 vs pinned 3.12 (CI 3.12).

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make run-e1 && make reproduce TARGET=E1`
- `make run-e2 && make reproduce TARGET=E2`
- `make demo-gate` and `make gate` / `make gate CANDIDATE=prompt-regression`
- `python -m harnessops.gateway.trace_export`
- `docker compose -f infra/docker-compose.yml config`
