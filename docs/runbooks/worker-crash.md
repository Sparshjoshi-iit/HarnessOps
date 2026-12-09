# Runbook: worker crash

1. Confirm the run is not lost: query the lease engine for the run's terminal state and reason code.
2. Check the lease: an expired lease may be re-acquired; the old worker's fencing token is stale and
   its writes are rejected.
3. Resume with strategy S2 (checkpoint) or S3 (ledger). If the crash fell in the dispatch window and
   the tool is non-idempotent (`none` contract), the ledger must show `UNKNOWN`; reconcile by natural
   key or escalate — do not silently retry.
4. Verify duplicates from the world-side effect oracle, never from the ledger's own records.
5. Record the incident in the postmortems folder with the run id.
