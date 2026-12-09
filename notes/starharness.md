# StarHarness (arXiv 2608.24804)

Status: abstract-only. Full read pending (M0).

## Summary

Stratified evolution of environment-specific harnesses; proposer-visible search tasks, proposer-hidden selection tasks, held-out tasks; tested on ITBench SRE, EnterpriseOps-Gym ITSM, AutomationBench Finance.

## Overlap and what we do differently

- Overlap: the split discipline in O3/O11, enterprise focus, transfer across GPT and Qwen.
- Differ: reliability engineering around the harness (durability, ledger, release controller, canary), pass^k, and false-alarm/power analysis for gating.

## Findings that change the plan

Held-out discipline is not unique. StarHarness separates proposer-visible search tasks, proposer-hidden selection tasks and held-out tasks. O11/E4 must be framed as a replication in a new setting with equal-budget random-edit control and automated isolation proof. Check whether either paper includes a random-edit baseline before claiming that as new.

Transfer results exist and point both ways. StarHarness reports transfer across GPT and Qwen. E3 should test these claims on enterprise workflows and prespecify the prompt-versus-structure ablation.

## Full-read notes

- Claim: TODO (full read pending)
- Setup: TODO
- Metrics: TODO
- Data and licence: TODO
- Threats to validity: TODO
- What to replicate: TODO
- What to differ on: TODO
