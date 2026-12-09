# ADR-002: Side-effect ledger semantics and vocabulary

- Status: Accepted (2026-12-09); wording to be confirmed against the full Permission to Retry paper.
- Context: O6 must prevent duplicate irreversible effects and surface unknown outcomes without ever claiming exactly-once; Permission to Retry separates four obligations we want to mirror in code.
- Options: (a) a simple applied/failed flag; (b) an intent-then-effect ledger with explicit UNKNOWN and four distinct obligations.
- Decision: adopt (b). Keep four obligations distinct: checkpoint state; permission to dispatch; evidence of an external effect; permission to reconcile. Add revalidation before retry (authority can change mid-run).
- States: INTENT, DISPATCHED, EFFECT(APPLIED), UNKNOWN, NOT_APPLIED. Reconciler resolves UNKNOWN to APPLIED or NOT_APPLIED, else escalates with a reason.
- Idempotency key: hash of (run_id, step_id, canonical_args); stable across attempts, never a fresh UUID. Fencing tokens reject writes from expired leases.
- Guarantee (not exactly-once): for tools that accept keys or are queryable by natural key, no duplicate effects across crashes and retries; for tools with neither, outcomes may remain UNKNOWN and are surfaced, never silently retried.
