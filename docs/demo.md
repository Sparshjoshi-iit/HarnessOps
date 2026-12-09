# Demo outline (~5 minutes)

No paid calls; everything runs locally with scripted/simulated models.

1. **Live worker kill / fencing.** Run the crash-point simulator and zombie-worker test:
   `pytest tests/exec -q`. Point out that an expired lease's stale fencing token is rejected, and the
   run resumes under S2/S3 without loss.

2. **Bad harness blocked.** `make demo-gate` prints:
   `good: PASS`, and `prompt-regression`, `weaker-model`, `schema-break` **BLOCKED**, with block rate
   100% and false-block 0%. Show `make gate CANDIDATE=prompt-regression` exiting 1 (the CI gate).

3. **Trace explains a failure.** `python -m harnessops.gateway.trace_export` writes
   `docs/results/trace-export.json`. Open it: the `chat fake-model` span has `error.type = CircuitOpen`
   and `gen_ai.request.model`, so the failure cause is reconstructible from the trace alone.

4. **Reproduce.** `make reproduce` regenerates E1–E6 tables from saved runs (byte-identical), proving
   the numbers are reproducible without re-running the experiments.

Optional: `make setup && make test` for the full 111-test suite (Postgres tests need the local WSL DB).
