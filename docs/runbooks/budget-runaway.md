# Runbook: budget runaway

1. The gateway enforces per-tenant dollar and token budgets and raises `BudgetExceeded`, which ends
   the run cleanly (no silent overspend).
2. Identify the tenant from the trace (`harnessops.tenant`) and the run id.
3. Check the per-tenant cost report and the cached-vs-fresh split; cache hits should not be billed.
4. If the budget was misconfigured, correct the tenant's budget with explicit approval; never raise it
   silently to "make a run pass".
5. Log the incident and the corrected budget.
