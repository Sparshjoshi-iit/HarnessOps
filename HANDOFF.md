# Handoff

## Current state

M0-C through M3 are complete. E1 (chaos) has been run once, scripted model, per preregistration `e1-prereg-v1`.

- M0-C: `docs/adr/ADR-001..009`. ADR-001 measured Temporal CLI 1.10.2 vs a Postgres lease loop; ADR-009 checked AgentLedger 1.6.1 and Lynx 2.11.1 (Apache-2.0, pure-Python wheels).
- M1-A: FastAPI mock ERP/AP + IAM, seeded deterministic world, verifiers, append-only effect oracle not exposed via the agent API, three provider-contract modes (key / natural_key / none).
- M1-B: seeded fault injector; schedule = f(seed, run_id, call_index).
- M2-A: Postgres lease engine (runs, steps, leases, fencing tokens, retry, resume); S1 retry and S2 checkpoint behind one `RecoveryStrategy`; crash-point simulator + Hypothesis; zombie-worker test.
- M2-B: S3 side-effect ledger (`INTENT`/`APPLIED`/`UNKNOWN`), key = sha256(run, step, canonical args), reconciler by natural key, revalidation before retry; `none` ends `UNKNOWN`; duplicates via the oracle only. See `docs/ledger-guarantee.md`.
- M2-C: E1 runner (`harnessops/experiments/{e1,stats,reproduce}.py`), 1512 saved runs (`docs/results/E1-runs.json`), exact binomial CIs in `docs/results/E1.md`, `make reproduce TARGET=E1`.
- M3: `harnessops/gateway/*` — content cache, per-tenant budgets (`BudgetExceeded`), token-bucket rate limit, circuit breaker, fallback, dated price table, fake/failing providers; OTel GenAI spans (semconv verified) with `chat {model}` + `harnessops.*` attributes; `docs/results/trace-export.json`; `infra/docker-compose.yml` (syntax-validated, not run).
- Build: fastapi, uvicorn, psycopg[binary], httpx, hypothesis, scipy, numpy, opentelemetry-sdk.

### E1 headline (real, scripted model)

- Duplicate effects: S1/S2 84/168 (50.0%) per contract; S3 0/168 (0.0%, 95% CI upper 2.17%). Fisher S1 vs S3 p = 8.6e-95; McNemar b=252,c=0 p = 2.8e-76.
- Unauthorized retries (revoked authority): S1/S2 252/252 (100%); S3 0/252 (0%).
- Unknown outcomes: S3 `none` 168/168 (100%); S3 `key`/`natural_key` 84/168 (50%, revoked half); S1/S2 50%.
- Completion 504/504 per strategy; lost runs 0.

## Next step

M4 per `PROMPTS.md`: evaluation service (repeated seeded trials, pass@1/pass^k, cluster bootstrap, McNemar/paired bootstrap, Holm; deterministic report) and E2 (graded regressions, suite sizes {20,50,100,200,400}, A/A false alarms, ICC). External benchmark only after licence/local-run check.

## Open risks

- M3 uses fake/failing providers only; no real provider added (rule 6). Docker Compose is syntax-validated but **not run**; container memory use not measured.
- O8 has spans and trace export only; dashboards, Collector wiring at runtime, and trace replay are pending.
- E1 is scripted-model only; the real-LLM confirmation and S4 comparison are not run.
- Postgres tests run against WSL Postgres 16 (`localhost:5432`, db `harnessops`, role `harness`); CI has no Postgres service, so those tests skip when unavailable.
- Local Python is 3.13.3, not the pinned 3.12 (CI runs 3.12). See `docs/VERSIONS.md`.
- The effect oracle and the ledger are in-memory (append-only but not durable); persistence is pending.
- Git `core.autocrlf` emits LF→CRLF warnings on checkout; a `.gitattributes` pin may be needed.

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make run-e1` then `make reproduce TARGET=E1`.
- `python -m harnessops.gateway.trace_export` (writes `docs/results/trace-export.json`).
- `docker compose -f infra/docker-compose.yml config` (syntax check).
- Postgres tests read `HARNESSOPS_DSN` (default `host=localhost port=5432 dbname=harnessops user=harness password=harness`).
