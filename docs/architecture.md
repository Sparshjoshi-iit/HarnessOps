# Architecture

HarnessOps separates the **harness** (what the agent runs with) from the **world** (what it acts on),
and makes both testable and reproducible.

## Components

| Package | Responsibility |
|---|---|
| `world/` | Seeded ERP/AP + IAM mock services, state verifiers, append-only effect oracle (not exposed via the agent API), three provider-contract modes. |
| `faults/` | Seeded fault injector; schedule = f(fault_seed, run_id, call_index): latency, 429/500, duplicate delivery, partial write, schema drift, worker kill. |
| `exec/` | Lease engine on Postgres (runs, steps, leases, fencing tokens, retry, resume); S1/S2 recovery strategies; crash-point simulator. |
| `ledger/` | S3 side-effect ledger: `INTENT`→`APPLIED`/`UNKNOWN`, stable key = sha256(run, step, canonical args), reconciler by natural key, authority revalidation. |
| `gateway/` | OpenAI-compatible gateway: content cache, per-tenant budgets (`BudgetExceeded`), rate limits, circuit breaker, fallback, dated price table; fake/failing providers. |
| `evals/` | pass@1, pass^k, cluster/paired bootstrap, McNemar, Holm, ICC, required trials, deterministic report, judge kappa/bias. |
| `release/` | Release controller: paired-eval gate, drift alerts, shadow (no effects), canary with rollback on verifier/SLO/cost breach. |
| `optimizer/` | Scripted proposer over a search-only view, per-edit predictions verified next round; DB-role isolation test. |
| `tenancy/` | Postgres row-level security store, tenant-scoped cache and API. |
| `experiments/` | E1–E6 runners, saved results, and the `reproduce` dispatcher. |
| `obs/` | (reserved; spans live in `gateway/trace_export` and OTel instrumentation). |

## Data flow

```
harness (prompts/tools/policies/memory/middleware/model)
        │  versioned + hashed (ADR-003)
        v
  release controller ── gate/shadow/canary ──> deploy pointer
        │
        v
  model gateway ── cache/budget/ratelimit/circuit ──> providers (fake in-study)
        │
        v
  executor (leases + fencing) ── steps ──> tool layer ── ledger (INTENT/APPLIED/UNKNOWN)
        │                                                  │
        v                                                  v
  mock world + fault injector                     effect oracle (ground truth)
        │
        v
  state verifiers + eval service ── saved runs ──> `make reproduce` tables
```

## Determinism and reproducibility

- All randomness is seeded; the fault schedule is a pure function of `(seed, run_id, call_index)`.
- Experiments save every run to `docs/results/E*-runs.json`; `make reproduce` regenerates the
  tables from those files, byte-identically.
- Scripted/simulated models are used for E1–E6, so results are deterministic and cost nothing.

## Durable execution and the ledger

The lease engine provides runs, steps, leases and fencing tokens; a stale (zombie) worker's writes are
rejected. The S3 ledger adds a stable idempotency key, an explicit `UNKNOWN` state, natural-key
reconciliation and authority revalidation. The guarantee is narrow and stated in
[docs/ledger-guarantee.md](ledger-guarantee.md): at most one effect for key/natural-key tools;
`UNKNOWN` surfaced for non-idempotent tools — never exactly-once.
