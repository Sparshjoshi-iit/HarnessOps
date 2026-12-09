# AgentLedger

Status: README and docs snippets. Full source read pending (M0).

## Summary

Runtime reliability layer: durable runs, leases, fencing tokens, retries, cancellation, checkpoint resume, Tool Ledger, evidence/replay, cost/failure attribution.

## Overlap and what we do differently

- Overlap: heavy overlap with O5 and O6, including lease and fencing design.
- Differ: do not claim a new runtime. Use as a comparison point or baseline if licence and API allow; our contribution is the empirical comparison and the release process.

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
