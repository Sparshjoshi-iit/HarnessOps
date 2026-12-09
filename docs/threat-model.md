# Threat model (STRIDE)

Scope: the local mock world and the study platform. Fault injection and attack tests run only against
the local mock world (rule 7). No cloud resources are created.

| STRIDE | Threat | Mitigation in this repo | Status |
|---|---|---|---|
| **S**poofing | A worker impersonates another to perform side effects. | Leases + fencing tokens; stale-token writes rejected (`tests/exec`). Tenant header selects the tenant; RLS enforces row ownership. | tested |
| **T**ampering | Ledger or audit records are edited to hide a duplicate. | Duplicate counting uses the world effect **oracle**, never the ledger; the spec calls for a hash-chained audit table. | partial (hash-chained audit not built) |
| **R**epudiation | A run claims an effect it did not make. | INTENT→APPLIED evidence + reconciliation; explicit UNKNOWN. | tested |
| **I**nformation disclosure | Cross-tenant data/cache leakage. | Postgres RLS (`app.tenant_id`), per-tenant cache namespaces, tenant-tagged traces; cross-tenant negative tests. | tested |
| **D**enial of service | Budget runaway / provider outage. | Per-tenant budgets raise `BudgetExceeded`; circuit breaker + fallback raise `CircuitOpen` cleanly; token-bucket rate limit. | tested |
| **E**levation of privilege | Optimizer reads selection/held-out data. | `ProposerView` denies non-search splits; Postgres `optimizer_ro` has SELECT only on search (access-denied test). | tested |
| Prompt injection | Mock email/tickets try to hijack the agent. | Mock world only; the spec calls for a TaintGate `PolicyEngine` behind an interface. | not built |

## Key residual risks

- The "at most one effect" guarantee holds only for key/natural-key tools; `none` tools may remain
  `UNKNOWN`. This is documented, not hidden.
- Secret storage is per-tenant conceptually but a dedicated secrets store is **not** implemented (O12
  partial).
- The hash-chained audit table and prompt-injection policy engine are specified but not implemented.
