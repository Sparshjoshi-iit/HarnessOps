# Handoff

## Current state

M0-C, M1-A, M1-B, M2-A and M2-B are complete; no experiments (E1–E6) run yet.

- M0-C: `docs/adr/ADR-001..009`. ADR-001 measured Temporal CLI 1.10.2 vs a Postgres lease loop; ADR-009 checked AgentLedger 1.6.1 and Lynx 2.11.1 (both Apache-2.0, pure-Python wheels).
- M1-A: FastAPI mock ERP/AP + IAM, seeded deterministic world, state verifiers, append-only effect oracle not exposed via the agent API, three provider-contract modes (key / natural_key / none).
- M1-B: seeded fault injector; schedule = f(seed, run_id, call_index).
- M2-A: Postgres lease engine (runs, steps, leases, fencing tokens, retry, resume); S1 retry and S2 checkpoint behind one `RecoveryStrategy` interface; crash-point simulator + Hypothesis tests; zombie-worker fencing test.
- M2-B: S3 side-effect ledger (`INTENT`/`APPLIED`/`UNKNOWN`), key = sha256(run, step, canonical args), reconciler by natural key, authority revalidation before retry; tests per crash point x provider contract; `none` tool ends `UNKNOWN`; duplicates counted via the oracle only. See `docs/ledger-guarantee.md`.
- Build: added fastapi, uvicorn, psycopg[binary], httpx, hypothesis.

## Next step

M2-C: E1 runner per `PREREGISTRATION.md` (tag it first): >= 500 crash runs per strategy with a scripted/cached model, exact binomial CIs to `docs/results/E1.md`, each number tied to a saved run id, `make reproduce TARGET=E1`. After that, M3–M8 — **blocked**: `prompt.md` is not present in the repo.

## Open risks

- M3–M8 sources are referenced as `prompt.md`, which does not exist in the repository; those milestones cannot start until it is provided.
- Postgres tests run against WSL Postgres 16 at `localhost:5432` (db `harnessops`, role `harness`); CI has no Postgres service yet, so those tests skip when unavailable.
- Local Python is 3.13.3, not the pinned 3.12 (CI runs 3.12). See `docs/VERSIONS.md`.
- ADR-001 numbers are from x64 Windows + WSL2, not the 2-core/12 GB arm64 target.
- The effect oracle and the ledger are in-memory (append-only but not durable); persistence is pending.
- `reproduce` is an intentional stub that fails.
- Git `core.autocrlf` emits LF→CRLF warnings on checkout; a `.gitattributes` pin may be needed for the Makefile later.

## Exact commands

- `make setup && make lint && make typecheck && make test`
- Postgres tests read `HARNESSOPS_DSN` (default `host=localhost port=5432 dbname=harnessops user=harness password=harness`).
- `make reproduce` (stub; fails by design until implemented)
