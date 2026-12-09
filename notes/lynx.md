# Lynx

Status: README snippets. Full source read pending (M0).

## Summary

Library: policy-gated tool calls, crash-safe checkpoints, tamper-evident audit events; opt-in durable runs that resume at the first incomplete step.

## Overlap and what we do differently

- Overlap: O6 (journaled actions), audit chain, policy checks.
- Differ: candidate baseline for S3-like behavior.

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
