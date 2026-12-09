# Service level objectives (draft)

For the 2-core control plane; all measured from saved runs, never hand-entered.

| SLO | Target | Measured by |
|---|---|---|
| Task success (state-verified) | report per harness; no fixed target yet | verifiers + effect oracle |
| Duplicate irreversible effects | 0 for key/natural-key tools | E1 oracle counts |
| Unknown outcomes surfaced | 100% of unreconcilable outcomes | E1 ledger states |
| Regression gate false-alarm rate | <= 5% (alpha 0.05) | E2 A/A runs |
| Gate detection power | >= 80% at the stated severity | E2 power table |
| p95 latency (gateway chat, fake model) | informational on this host | E3 trace export / E6 load |
| Cost per successful task | reported per config | E5 table |
| Reproducibility | `make reproduce TARGET=...` is byte-identical | reproduce runs |

These are drafts tied to the current scripted experiments; they will be re-based on real runs before
being claimed as production SLOs.
