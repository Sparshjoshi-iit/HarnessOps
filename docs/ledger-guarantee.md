# Ledger guarantee (S3)

This document states the **narrower** guarantee the S3 ledger actually provides. It is **not** an
exactly-once guarantee.

## Protocol

1. `INTENT(key, tool, args)` is written before dispatch. `key = sha256(run_id, step_id, canonical_args)`, stable across attempts.
2. Authority is revalidated before dispatch (and again before any retry); the tool is dispatched with `key` (key contract) or by natural key.
3. `APPLIED(key, result)` records evidence of the external effect. A crash between dispatch and this write leaves `INTENT`, which is read back as **UNKNOWN**.
4. The reconciler resolves `UNKNOWN` by querying the target by natural key, or by re-dispatching with the stable key.

## State machine

`INTENT -> APPLIED` (effect recorded) or `INTENT -> UNKNOWN` (outcome not recorded).
`UNKNOWN -> APPLIED` (reconciled) or `UNKNOWN` (unreconcilable). `NOT_APPLIED` is the reconciled-absent outcome.

## Guarantee by provider contract

| Contract | Crash between dispatch and record | Result |
|---|---|---|
| key (accepts idempotency key, dedupes) | resume re-dispatches with the same key | at most one effect; resolves to APPLIED |
| natural_key (queryable by natural key) | resume queries by natural key first | at most one effect; resolves to APPLIED |
| none (neither) | outcome cannot be determined | may remain **UNKNOWN**; never silently retried |

S3 prevents duplicate effects across crashes and retries for `key` and `natural_key` tools. For `none`
tools it surfaces `UNKNOWN` rather than risk a duplicate.

## Not guaranteed

- **Exactly-once.** A `none` tool with a crash in the dispatch window has an unknown outcome by construction.
- Durability of the in-memory ledger used in M2-B; a persistent ledger is pending.

## Measurement

Duplicate effects are counted **only** from the world-side effect oracle, never from the ledger's own
bookkeeping.
