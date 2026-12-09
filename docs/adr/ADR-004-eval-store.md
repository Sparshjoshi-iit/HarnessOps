# ADR-004: Evaluation store

- Status: Accepted (2026-12-09).
- Context: O9 must store runs, trials, per-task vectors, metrics and costs, and `make reproduce` must regenerate every table from saved data.
- Options: (a) our own eval store in Postgres; (b) a self-hosted Langfuse or Phoenix UI; (c) both.
- Decision: own eval store in Postgres (the database we already run). Langfuse/Phoenix are optional viewers only if a resource check passes on the 2-core/12 GB host, and stay behind an interface.
- Contract: same inputs produce the same report; `make reproduce` reads only stored runs/traces and cached model outputs.
- Consequences: no extra service on the small host by default; the UI is a cut item (plan §9 cut order) if the host is tight.
