# ADR-005: Seeding and determinism

- Status: Accepted (2026-12-09).
- Context: Every run must be reproducible and every random choice recorded (spec rules 8 and the reproducibility target).
- Options: (a) one global RNG; (b) hierarchical seeded PRNGs per domain, plus a content-addressed LLM cache.
- Decision: (b). Separate seeds for the world, faults and sampling; the fault schedule is `f(seed, run_id, call_index)`; LLM calls are cached by `(model, params, messages, tools)`.
- Recorded per run: harness hash, world seed, fault seed, model id (and gateway config hash, per ADR-003).
- Reproduce mode reads only from cache; fresh runs are new samples with several seeds (plan: >= 5 world seeds, >= 3 sampling seeds where budget allows).
- Consequences: same seed gives the same fault schedule and the same world; nondeterministic real-LLM behavior is isolated to explicitly fresh, non-cached runs.
