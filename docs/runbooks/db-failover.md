# Runbook: database failover

1. Postgres is the source of truth for runs, steps, leases, ledger and the eval store.
2. On failover, the lease table is authoritative: workers whose lease expired are fenced out by their
   stale token; a replacement worker re-acquires with a higher token.
3. Re-run `make reproduce TARGET=...` for any experiment table that must be shown; it reads saved runs
   and does not depend on live workers.
4. If the audit/eval tables are affected, restore from the most recent backup and reconcile counts
   against the effect oracle.
5. Capture the incident and the recovery time.
