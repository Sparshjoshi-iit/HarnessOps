# ADR-007: Tenancy model

- Status: Proposed (2026-12-09); implemented in M7.
- Context: O12 requires isolation of data, secrets, budgets and policies per tenant, with cross-tenant access failing safely.
- Options: (a) schema-per-tenant; (b) one schema with Postgres row-level security (RLS) by `tenant_id`; (c) a database per tenant.
- Decision: (b) Postgres row-level security keyed by `tenant_id`, with tenant-scoped secrets, budgets and policies; cache keys and traces are tenant-prefixed.
- Verification: automated cross-tenant negative tests across the API, the database, cache keys and traces; cross-tenant access must fail, not silently succeed.
- Consequences: one database to operate on the small host; RLS must be enabled on every tenant-scoped table and asserted in CI.
