# ADR-001: Durable execution engine

- Status: Accepted (2026-12-09); spike measured on the dev host, not the target.
- Context: O5/E1 need leases, fencing, retries, cancellation and resume. The spec offers Temporal (self-hosted) or our own lease engine on Postgres; the target host is 2-core/12 GB arm64, so footprint decides.
- Options: (a) Temporal dev/self-hosted server; (b) own lease-based engine on Postgres (which we already run for the audit and eval store).
- Decision: own Postgres lease engine is the primary engine; Temporal is an optional comparison host for E1, not a dependency.
- Evidence (dev host = x64 Windows + WSL2 Ubuntu 24.04, PostgreSQL 16.15; NOT the arm64 target; indicative): Temporal CLI v1.10.2 `server start-dev --headless` peaked at 138.6 MB RSS and 0.73 CPU-seconds over a 15 s window. A 2-UPDATE/50 ms Postgres lease loop kept Postgres at 65.7 MB idle rising to ~85-87 MB under load, with a 4 MB client using 0.125 CPU-seconds over 12 s (~38 ops/s).
- Consequences: lower footprint and no second server; Temporal deferred to the optional comparison. Re-measure on the actual 2-core/12 GB arm64 host before finalizing.
