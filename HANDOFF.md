# Handoff

## Current state

M0-C, M1-A, M1-B and M2-A are complete; no experiments (E1–E6) run yet.

- M0-C: `docs/adr/ADR-001..009`. ADR-001 measured Temporal CLI 1.10.2 vs a Postgres lease loop; ADR-009 checked AgentLedger 1.6.1 and Lynx 2.11.1 (both Apache-2.0, pure-Python wheels).
- M1-A: FastAPI mock ERP/AP + IAM, seeded deterministic world, state verifiers, append-only effect oracle not exposed via the agent API, three provider-contract modes (key / natural_key / none).
- M1-B: seeded fault injector; schedule = f(seed, run_id, call_index).
- M2-A: Postgres lease engine (runs, steps, leases, fencing tokens, retry, resume); S1 retry and S2 checkpoint behind one `RecoveryStrategy` interface; crash-point simulator + Hypothesis tests; zombie-worker fencing test.
- Build: added fastapi, uvicorn, psycopg[binary], httpx, hypothesis.

## Next step

M1-C: >= 30 workflows with hidden variants and frozen search/selection/held-out splits, wiring world + faults + engine into end-to-end runs. Then M2-B: side-effect ledger (O6) and E1.

## Open risks

- Postgres tests run against WSL Postgres 16 at `localhost:5432` (db `harnessops`, role `harness`); CI has no Postgres service yet, so those tests skip when unavailable.
- Local Python is 3.13.3, not the pinned 3.12 (CI runs 3.12). See `docs/VERSIONS.md`.
- ADR-001 numbers are from x64 Windows + WSL2, not the 2-core/12 GB arm64 target.
- The effect oracle is in-memory for M1-A (append-only but not durable); a persistent oracle is pending.
- `reproduce` is an intentional stub that fails.
- Git `core.autocrlf` emits LF→CRLF warnings on checkout; a `.gitattributes` pin may be needed for the Makefile later.

## Exact commands

- `make setup && make lint && make typecheck && make test`
- Postgres tests read `HARNESSOPS_DSN` (default `host=localhost port=5432 dbname=harnessops user=harness password=harness`).
- `make reproduce` (stub; fails by design until implemented)
