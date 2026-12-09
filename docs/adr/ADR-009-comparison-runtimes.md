# ADR-009: Comparison runtimes

- Status: Accepted (2026-12-09), scoped to AgentLedger and Lynx per instruction.
- Context: E1 may add an S4 arm that runs an existing durable runtime through our chaos harness; we need license and arm64 viability before committing.
- Options: (a) include AgentLedger and Lynx; (b) include only one; (c) exclude both and keep the reference engine only.
- Evidence (PyPI metadata, checked 2026-12-09): AgentLedger `agentledger-runtime` 1.6.1 is Apache-2.0, ships a `py3-none-any` wheel (pure Python → arm64 OK), requires Python >=3.11. Lynx `lynx-agent` 2.11.1 is Apache-2.0, ships a `py3-none-any` wheel (pure Python → arm64 OK), requires Python >=3.11.
- Decision: (a). Include both as candidate S4 baselines behind the same tool interface; final inclusion is gated on an install + claim test under our chaos harness (their guarantees are vendor claims until tested).
- Not checked this pass: Aetheris (deferred; revisit if an S4 slot is open).
- Consequences: no paid dependency; S4 remains optional and cuts first (plan §9) if behind schedule.
