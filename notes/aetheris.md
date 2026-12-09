# Aetheris

Status: project page snippets. Full source read pending (M0).

## Summary

Event-sourced execution runtime in Go (with Python library); describes crash recovery, at-most-once side effects, replayable audit trails.

## Overlap and what we do differently

- Overlap: O5/O6.
- Differ: its at-most-once claim must be tested, not assumed; we can run it under our chaos harness if it installs.

## Findings that change the plan

Durable runtimes already exist. AgentLedger describes leases, fencing tokens, retries, cancellation and a Tool Ledger; Lynx and Aetheris advertise no-double-side-effect behavior. Objectives O5/O6 are therefore implementation of known ideas. Reframe them in README and report as "reference implementation used to run E1", and state novelty only for the comparison.

## Full-read notes

- Claim: TODO (full read pending)
- Setup: TODO
- Metrics: TODO
- Data and licence: TODO
- Threats to validity: TODO
- What to replicate: TODO
- What to differ on: TODO
