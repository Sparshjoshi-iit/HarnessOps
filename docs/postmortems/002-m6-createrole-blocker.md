# Postmortem 002 — isolation test could not create the Postgres role

## Summary
The M6 DB-role isolation test failed at setup with
`psycopg.errors.InsufficientPrivilege: permission denied to create role` (only roles with `CREATEROLE`
may create roles). The access-denied proof could not run.

## Impact
The "automated test proving access is denied" — an explicit M6 exit-gate item — was blocked. No
production impact (local test).

## Root cause
The application role `harness` owns the database and tables but was not granted `CREATEROLE`, and the
isolation test creates a dedicated `optimizer_ro` role to prove the search-only grant.

## Evidence
Test error: `DETAIL: Only roles with the CREATEROLE attribute may create roles.`

## Fix
Granted `CREATEROLE` to `harness` via the Postgres superuser (`ALTER ROLE harness CREATEROLE`), matching
CI where the connecting user is a superuser. Re-ran the test: `optimizer_ro` reads `search_tasks` and
gets `InsufficientPrivilege` on `selection_tasks`/`heldout_tasks` — it passes.

## Lesson
Isolation proofs that create roles need a role with role-creation rights; document the prerequisite
(`harness` needs `CREATEROLE` locally) instead of assuming a superuser. Container isolation is still
represented by the read-only view + DB role, not a live container.
