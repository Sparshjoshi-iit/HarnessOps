# Handoff

## Current state

M0–M8 milestone prompts are complete. O3/O4 are implemented, and the latest pass closed several
no-spend partials. Everything is pushed to `https://github.com/Sparshjoshi-iit/HarnessOps`.

Latest no-spend closures:
- O5: lease-engine **cancellation** (`cancel`/`is_cancelled`; cancelled runs reject step writes).
- O6: **persistent Postgres ledger** (`PostgresLedger`) alongside the in-memory store; `LedgerStore` protocol.
- O8: **trace replay** explainer (`harnessops.gateway.replay.explain_failure`).
- O12: **per-tenant secrets** (in-memory) and **per-tenant cost report** (`gateway.cost_report`).
- O3/O4: 32-workflow library (+20% sample) and file-based harness registry.

### Status snapshot (ROADMAP)

- Working: O3, O4, O5, O6, O10, O11, O12, O14; experiments E2, E3, E4, E5, E6.
- Partial: O1 (ERP/AP+IAM only), O2, O7 (fake providers), O8 (dashboards scaffold only), O9 (no real
  judge/external benchmark), O13 (Compose/Terraform/k6 not run); E1 (scripted; real-model path ready,
  provided key returned 401).

## Next step

All remaining work needs spend or unavailable infra, so it is intentionally not done:
- Real-LLM E1 + S4 (AgentLedger/Lynx) and external benchmarks — need a provider budget and a
  licence/local-run check (no spend requested).
- O8 dashboards/Collector runtime; O12 per-tenant policy enforcement; O13 `terraform plan`, Docker
  Compose run, Locust/k6.
- Apply `RELATED_WORK.md` §4 to `plan.md`.

Recorded evaluations run via the Colab notebooks (`notebooks/*.ipynb`); the study is scripted. A second
(valid) Groq key was used for a 5-call real-model confirmation with `openai/gpt-oss-20b`, saved to
`docs/results/E1-real.json` (4/5 non-empty; one call spent the 512-token budget on reasoning). The key
is not stored or committed.

## Open risks

- Experiments E1–E6 are scripted/simulated; no real provider calls or spend. E1 real-LLM + S4 and
  external benchmarks are not run.
- O1 world is ERP/AP + IAM only; the world's effect oracle is still in-memory.
- O13 partial: Compose validated but not run; Terraform plan-only (`terraform plan` not run); E6 is an
  in-process ASGI harness, not Locust/k6. Fresh clone verified earlier.
- Postgres-backed tests need WSL Postgres (`localhost:5432`); they skip when it is down. CI has no PG
  service; Colab tests skip PG tests.
- Local Python 3.13.3 vs pinned 3.12 (CI 3.12).

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make reproduce` (all E1–E6) or `make reproduce TARGET=E1|…|E6`
- `make run-e1 .. make run-e6`
- `make demo-gate`, `make gate`, `make gate CANDIDATE=prompt-regression`
- `python -m harnessops.gateway.trace_export`
- Colab: `notebooks/00_reproduce.ipynb`, `01_run_experiments.ipynb`, `02_tests.ipynb`.
