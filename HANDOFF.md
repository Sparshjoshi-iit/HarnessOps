# Handoff

## Current state

M0–M8 milestone prompts are complete, and the two previously "not started" objectives (O3, O4) are now
implemented and tested. No objective is "not started" any more; several remain partial and the study is
scripted/simulated (no paid LLM).

- O3 workflow library: `harnessops/workflows/` — 32 workflows across 4 families, hidden variants,
  state verifiers + forbidden effects, scripted baseline executor, and frozen `splits.lock`.
- O4 harness registry: `harnessops/harness/registry.py` — file-based components, content-addressed
  hash, lineage, diff, deploy/rollback pointer, component tags.
- Experiments E1–E6 (scripted/simulated) with saved runs and `make reproduce` (all targets).
- Colab notebooks in `notebooks/` (reproduce, run experiments, tests) so evaluations run remotely.
- Docs: README, architecture, STRIDE threat model, results report, 3 postmortems, demo outline, DoD audit.
- Build: 119 tests pass, ruff/mypy clean.

### Status snapshot (ROADMAP)

- Working: O3, O4, O10, O11, O14; experiments E2, E3, E4, E5, E6.
- Partial: O1 (ERP/AP+IAM only), O2, O5 (no cancellation/Temporal), O6 (in-memory), O7 (fake providers),
  O8 (spans only), O9 (no real judge/external benchmark), O12 (no secrets/cost reports), O13
  (Compose/Terraform/k6 not run); E1 (scripted only).

## Next step

To reach full spec completeness: persistent effect oracle + ledger; cancellation; real provider adapters
and a real-LLM E1 (ask before spend); external benchmarks (licence/local check); S4 (AgentLedger/Lynx);
O8 dashboards + trace replay; O12 secrets store + cost reports; O13 `terraform plan`, Docker Compose,
Locust/k6; apply `RELATED_WORK.md` §4 to `plan.md`; produce the 20% workflow hand-check sample.

## Open risks

- All experiments are scripted/simulated; no real provider calls or spend. E1 real-LLM + S4 and external
  benchmarks are not run.
- The effect oracle and ledger are in-memory; not durable.
- O12/O13 partials as listed above; Terraform plan-only and `terraform plan` not run; Compose validated
  but not run; E6 is an in-process ASGI harness, not Locust/k6.
- Postgres tests need WSL Postgres (`localhost:5432`); CI has no PG service. Colab tests skip PG tests.
- Local Python 3.13.3 vs pinned 3.12 (CI 3.12).

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make reproduce` (all E1–E6) or `make reproduce TARGET=E1|…|E6`
- `make run-e1 .. make run-e6`
- `make demo-gate`, `make gate`, `make gate CANDIDATE=prompt-regression`
- `python -m harnessops.gateway.trace_export`
- Colab: open `notebooks/00_reproduce.ipynb` (set `REPO_URL`), or `01_run_experiments.ipynb`.
