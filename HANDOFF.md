# Handoff

## Current state

M0-C through M2-C are complete. E1 (chaos) has been run once, scripted model, per preregistration `e1-prereg-v1`.

- M0-C: `docs/adr/ADR-001..009`. ADR-001 measured Temporal CLI 1.10.2 vs a Postgres lease loop; ADR-009 checked AgentLedger 1.6.1 and Lynx 2.11.1 (Apache-2.0, pure-Python wheels).
- M1-A: FastAPI mock ERP/AP + IAM, seeded deterministic world, verifiers, append-only effect oracle not exposed via the agent API, three provider-contract modes (key / natural_key / none).
- M1-B: seeded fault injector; schedule = f(seed, run_id, call_index).
- M2-A: Postgres lease engine (runs, steps, leases, fencing tokens, retry, resume); S1 retry and S2 checkpoint behind one `RecoveryStrategy`; crash-point simulator + Hypothesis; zombie-worker test.
- M2-B: S3 side-effect ledger (`INTENT`/`APPLIED`/`UNKNOWN`), key = sha256(run, step, canonical args), reconciler by natural key, revalidation before retry; `none` ends `UNKNOWN`; duplicates via the oracle only. See `docs/ledger-guarantee.md`.
- M2-C: E1 runner (`harnessops/experiments/{e1,stats,reproduce}.py`), 1512 saved runs (`docs/results/E1-runs.json`), exact binomial CIs in `docs/results/E1.md`, `make reproduce TARGET=E1`.
- Build: fastapi, uvicorn, psycopg[binary], httpx, hypothesis, scipy, numpy.

### E1 headline (real, scripted model)

- Duplicate effects: S1/S2 84/168 (50.0%) per contract; S3 0/168 (0.0%, 95% CI upper 2.17%). Fisher S1 vs S3 p = 8.6e-95; McNemar b=252,c=0 p = 2.8e-76.
- Unauthorized retries (revoked authority): S1/S2 252/252 (100%); S3 0/252 (0%).
- Unknown outcomes: S3 `none` 168/168 (100%); S3 `key`/`natural_key` 84/168 (50%, the revoked half, because revalidation blocks retry); S1/S2 50% (the after-dispatch window).
- Completion 504/504 per strategy; lost runs 0.

## Next step

M3 per `PROMPTS.md`: OpenAI-compatible model gateway (fake + cached providers, cache, budgets with typed `BudgetExceeded`, rate limits, circuit breaker, dated price table) and OpenTelemetry spans with pinned semconv; Docker Compose. Ask before any real provider or paid spend.

## Open risks

- E1 is scripted-model only; the real-LLM confirmation and S4 comparison are not run.
- Postgres tests run against WSL Postgres 16 (`localhost:5432`, db `harnessops`, role `harness`); CI has no Postgres service, so those tests skip when unavailable.
- Local Python is 3.13.3, not the pinned 3.12 (CI runs 3.12). See `docs/VERSIONS.md`.
- ADR-001 numbers are from x64 Windows + WSL2, not the 2-core/12 GB arm64 target.
- The effect oracle and the ledger are in-memory (append-only but not durable); persistence is pending.
- Git `core.autocrlf` emits LF→CRLF warnings on checkout; a `.gitattributes` pin may be needed for the Makefile later.

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make run-e1` then `make reproduce TARGET=E1` (regenerates `docs/results/E1.md` from saved runs).
- Postgres tests read `HARNESSOPS_DSN` (default `host=localhost port=5432 dbname=harnessops user=harness password=harness`).
