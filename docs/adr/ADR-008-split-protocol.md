# ADR-008: Split protocol

- Status: Accepted (2026-12-09).
- Context: O3/O11 need held-out discipline; the spec says train/dev/test but plan v2 requires an optimizer-visible search pool separate from a selection pool. plan v2 wins.
- Options: (a) simple train/test split; (b) three learning splits (search / selection / held-out) plus a final test split.
- Decision: (b). Search tasks are visible to the optimizer; selection tasks are hidden from the proposer and used only to accept/reject candidates; held-out tasks are never seen by optimizers, prompt tuning or threshold selection; a test split is reserved for final confirmation.
- Construction: split by template family and variant to avoid near-duplicate leakage; freeze and hash in `splits.lock` before any tuning.
- Rule: the held-out split is never read by optimizers, prompt tuning or threshold selection; violations are a process failure, not a metric.
- Consequences: dev-vs-held-out gap is reported for every optimized harness; an automated access-denied test proves isolation.
