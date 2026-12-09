# ADR-003: Harness artifact layout and hashing

- Status: Accepted (2026-12-09).
- Context: O4 treats the harness as a versioned, tested, deployable artifact; every run must trace to an exact version and be revertible.
- Options: (a) one JSON blob per harness; (b) a directory of file-level components.
- Decision: the harness is a directory: `prompts/`, `tools/*.json`, `policies/`, `memory.yaml`, `middleware.yaml`, `model.yaml`. File-level components make each edit explicit and revertible.
- Hashing and lineage: harness hash = SHA-256 over a sorted manifest of per-file hashes; the parent hash records lineage. A run records `harness_hash`, `world_seed`, `fault_seed`, `model_id`, `gateway_config_hash`.
- Rollback is a pointer move in a `deployments` table, never a rewrite.
- Component tags (prompt / tool / middleware / memory / model / policy) on every file enable the E3 and E4 ablations; results are reported per model-harness configuration, never per model alone.
