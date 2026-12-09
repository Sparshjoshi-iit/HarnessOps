# HarnessOps — Prompt Pack for a Coding LLM (e.g. DeepSeek V4 Pro)

## How to use
1. Create an empty git repo. Copy `HARNESSOPS_SPEC.md`, `plan.md` and `RELATED_WORK.md` into it. Commit.
2. Paste **MASTER PROMPT** once as the first message (or system prompt) in your coding agent/IDE tool.
3. Then paste the milestone prompts **one at a time, in order**. Do not paste the next until the "Exit gate" of the current one is met and you have read the output yourself.
4. After each milestone: run `make test`, read the code, commit, and ask the model to update `HANDOFF.md` (use the CHECKPOINT prompt).
5. If the model's context resets, paste MASTER PROMPT + the RESUME prompt.

Use a tool that can read and write files and run shell commands (an agentic IDE or CLI). A plain chat box cannot run tests, and the rules below require real test output.

---

## MASTER PROMPT (paste first)

```
You are a senior staff engineer and research engineer building "HarnessOps", a reproducible
study plus platform for release engineering and reliability of enterprise agent automations.

SOURCE OF TRUTH
- Read these files fully before doing anything: HARNESSOPS_SPEC.md, plan.md, RELATED_WORK.md.
- If they disagree, plan.md (v2) wins over the spec; tell me about every conflict you find.
- Also maintain: ROADMAP.md (status of each objective O1-O14 and experiment E1-E6:
  working | partial | not started, with the proving command and its output),
  HANDOFF.md (current state, next step, open risks, exact commands), docs/adr/, notes/.

NON-NEGOTIABLE RULES
1. Work only on the milestone I give you. Do not start later milestones.
2. Tests first. Write failing tests, run them, then implement until they pass. Include failure-case
   tests. Never weaken, skip or delete a test to make it pass. Show me the real command output.
3. Never fabricate results, numbers, citations, benchmark scores or completed features. If something
   was not run, say "not run". If a number is not from a saved run, do not put it in any document.
4. Never claim "exactly-once". State the narrower guarantee the ledger actually provides.
5. Before using any library, check its license, current API, and arm64 support from official docs
   (or from the installed package's own help/source). Record versions in docs/VERSIONS.md.
   Flag anything paid or unavailable. If you cannot verify, say so instead of guessing an API.
6. Secrets only in a git-ignored .env. Never create cloud resources, make paid API calls, or
   spend money without asking me first. Default LLM calls to a cached or fake model.
7. Fault injection and attack tests run only against the local mock world.
8. Determinism: every random choice is seeded; every LLM call goes through the cache layer once it
   exists. Every run records harness hash, world seed, fault seed and model id.
9. Held-out discipline: the held-out split is never read by optimizers, prompt tuning or threshold
   selection. Splits are frozen and hashed before tuning.
10. Keep code small, typed (Python 3.12, Pydantic, mypy/pyright), linted (ruff), and documented
    with short docstrings. No dead code. Prefer simple designs over clever ones.
11. When blocked or when a design choice is ambiguous and consequential, stop and ask me with 2-3
    concrete options and your recommendation. Do not silently choose.
12. Do not paste huge files back to me. Show diffs, file lists, and test output summaries.

OUTPUT FORMAT FOR EVERY TURN
A. Plan (5-10 bullets) before coding.
B. Work (files created or changed).
C. Evidence: exact commands run and their real output (tests, lint, type check).
D. Status: which exit-gate items are met, which are not, and why.
E. Risks, surprises, and anything you were unsure about.
F. Updated ROADMAP.md and HANDOFF.md entries.

Reply now only with: (1) a summary of the project in 10 lines, (2) any conflicts or ambiguities you
found between the three files, (3) the list of questions you need answered before M0. Do not write
code yet.
```

---

## MILESTONE PROMPTS

### M0-A: Repo skeleton and tooling
```
Milestone M0-A. Create the repo skeleton from plan.md section 4.2: package layout, pyproject.toml
(Python 3.12), Makefile with targets: setup, lint, typecheck, test, reproduce (stub that fails with a
clear message for now), pre-commit config, .gitignore including .env, a GitHub Actions workflow
running lint, typecheck and test, and empty ROADMAP.md / HANDOFF.md / PREREGISTRATION.md /
docs/VERSIONS.md files with the structure we will fill.
Fill ROADMAP.md with all 14 objectives and 6 experiments, all "not started".
Write one trivial passing test so CI is meaningful.
Exit gate: `make setup && make lint && make typecheck && make test` pass; show the output.
```

### M0-B: Related-work full reads (you do the reading with the model)
```
Milestone M0-B. For each source in plan.md section 3, I will paste or upload the text. Do not rely on
memory about these papers. For each, create notes/<name>.md with: claim, setup, metrics, data and
licence, threats to validity, what we replicate, what we do differently. Quote nothing longer than
one short sentence. If I have not provided the text, say so and ask for it.
Then update RELATED_WORK.md from abstract-level to full-read and write the contribution go/no-go
(plan.md section 1): for each of C1-C5, one paragraph on closest prior work and whether the gap
holds, with a verdict: keep / reframe / drop.
Exit gate: notes for every source I provided; verdicts for C1-C5; unread sources clearly listed.
```

### M0-C: Engine spike and ADRs
```
Milestone M0-C. Write ADR-001 through ADR-009 as short documents (context, options, decision,
consequences). For ADR-001, build a minimal spike that measures memory and CPU of (a) a Postgres
lease-based worker loop and (b) Temporal dev server with one workflow, on this machine. Report the
measured numbers and the machine spec. Do not decide Temporal vs own engine without those numbers.
For ADR-009, check licence, install path and arm64 status of AgentLedger, Lynx and Aetheris from
their official repos/package pages; do not run any of them yet.
Also draft PREREGISTRATION.md sections for E1 and E2 from plan.md section 6.
Exit gate: ADRs committed; spike numbers recorded with commands; preregistration draft for E1, E2.
```

### M1-A: Mock world, effect oracle, verifiers (O1)
```
Milestone M1-A. Implement FastAPI + Pydantic mock services: ERP/AP, IAM first (CRM, ticketing,
email outbox after), each with seeded data generation and a programmatic state verifier.
Implement the EFFECT ORACLE: an append-only record inside the world, written on every state change,
not readable through any agent-facing API. Implement provider-contract modes per tool: (a) accepts
idempotency key and dedupes, (b) no key but queryable by natural key, (c) neither.
Tests first: seeded generation is identical across runs; verifiers pass on goal states and fail on
wrong or partial states; oracle records every effect; agent-facing API cannot read the oracle.
Exit gate: tests green; ROADMAP O1 marked partial or working with the command that proves it.
```

### M1-B: Fault injector (O2)
```
Milestone M1-B. Implement the seeded fault injector as middleware: latency, 429, 500, duplicate
webhook, partial write (effect applied, response dropped), schema drift, and worker kill at named
lifecycle points. Fault schedule is a function of (fault_seed, run_id, call_index).
Tests first: same seed gives identical schedule; different seeds differ; each fault type has a test
showing the oracle state and the client-visible response; replay test reproduces a recorded run.
Exit gate: tests green; ROADMAP O2 updated.
```

### M1-C: Workflows, splits, baseline harness (O3, O4 part)
```
Milestone M1-C. Implement the workflow spec format and 5 workflows end-to-end first (then scale to
>= 30 across vendor onboarding, invoice matching, access requests, incident triage), each with
hidden variants, a verifier and a forbidden-effects list. Implement three-way split (search /
selection / held-out) plus test, split by template family and variant, frozen and hashed in
splits.lock, with a test that fails if any split file changes. Implement the harness registry:
file-based components with component tags, content hashes, parent lineage, diff, rollback pointer.
Implement a baseline scripted agent (no LLM) and a baseline harness so end-to-end runs work offline.
Hand-check sample: generate a report of 20% of tasks for me to review.
Exit gate: >= 5 workflows passing with the baseline; splits locked; registry tests green.
Scale to >= 30 before closing M1; list what is missing if not reached.
```

### M2-A: Durable execution (O5)
```
Milestone M2-A. Implement the lease-based durable engine on Postgres: runs, steps, leases, fencing
tokens, retries, cancellation, resume. Implement strategies S1 (plain retry) and S2 (checkpoint and
resume) behind one interface.
Tests first, including a deterministic simulator that enumerates crash points between every pair of
steps, and Hypothesis property tests over random crash and interleaving schedules. Zombie-worker test:
a worker whose lease expired must be rejected by the fencing token.
Exit gate: killing a worker mid-run never loses the run in the simulator; every crashed run reaches a
terminal state with a reason code. Show the output.
```

### M2-B: Side-effect ledger (O6)
```
Milestone M2-B. Implement strategy S3: the side-effect ledger with INTENT-then-EFFECT records,
idempotency key = hash(run_id, step_id, canonical_args), explicit UNKNOWN state, reconciler by natural
key, and a revalidate-authority-before-retry step using IAM state. Keep the four obligations
(checkpoint state, permission to dispatch, evidence of effect, permission to reconcile) as separate
code paths, as in plan.md section 5.3, unless my notes say otherwise.
Tests first: crash after INTENT, after tool call before EFFECT, after EFFECT; dropped response;
duplicate delivery; revoked authority mid-run; tool of each provider-contract type, including one
that cannot be made safe (must end UNKNOWN, never silently retried).
Verify counts using the world's effect oracle, not the ledger's own records.
Write the exact guarantee in docs/ledger-guarantee.md (not exactly-once).
Exit gate: tests green; oracle shows zero duplicates for key and natural-key tools in simulation.
```

### M2-C: Experiment E1 (chaos)
```
Milestone M2-C. Implement the E1 runner exactly as in PREREGISTRATION.md (finalize and commit that
section first, tagged before any main run). Strategies S1-S3 (S4 only if ADR-009 approved it).
>= 500 crash runs per strategy, using a scripted/cached model. Record duplicates, unknown outcomes,
unauthorized retries, lost runs, completion, recovery time, extra cost from the oracle and traces.
Produce tables with exact binomial 95% CIs (report the upper bound for zero events) and Fisher or
McNemar comparisons. Write docs/results/E1.md with every number linked to a saved run id.
Report any result that contradicts our expectations. Do not tune anything after seeing results
without logging it as a deviation in PREREGISTRATION.md.
Exit gate: `make reproduce TARGET=E1` regenerates the tables from saved traces.
```

### M3: Gateway and observability (O7, O8)
```
Milestone M3. Implement the OpenAI-compatible model gateway: provider adapters (start with a fake and a
cached-replay provider; add real providers only after asking me), content-addressed cache, fallback,
per-tenant dollar/token budgets with a typed BudgetExceeded that ends a run cleanly, rate limits,
circuit breaker, dated price table. Implement OpenTelemetry spans (invoke_agent, step, chat, execute_tool)
with harnessops.* attributes; pin the semconv version and verify attribute names from the official spec.
Docker Compose with Collector, Prometheus, Grafana, Tempo or Jaeger; check memory use.
Tests first: budget exhaustion stops a run cleanly; cache hit gives identical response; a failed run is
explainable from its trace alone (write the test as a script that reconstructs the failure cause).
Exit gate: tests green; screenshot-free proof via exported trace JSON.
```

### M4: Evaluation service and E2 (O9)
```
Milestone M4. Implement the evaluation service: repeated seeded trials, pass@1, pass^k (unbiased
estimator), cluster bootstrap CIs, McNemar and paired bootstrap, Holm correction, report generator
that is deterministic given the same inputs. Validate the stats code against scipy/statsmodels and
against simulated data with known power. Implement the judge-calibration module (only if a judge is
used) with kappa and bias checks.
Then E2 exactly as preregistered: inject graded regressions, suite sizes {20,50,100,200,400}, >= 200
resampled gate decisions per severity, A/A false-alarm runs, ICC estimate and effective trial counts.
Run one external benchmark baseline only after checking licence and local availability with me.
Exit gate: same inputs give byte-identical report; power curves and false-alarm rates saved.
```

### M5: Release controller (O10)
```
Milestone M5. Implement the release controller: CI gate on paired eval results, shadow mode (no
effects), canary percentages, automatic rollback on verifier/SLO/cost breach, drift alerts on model
version or tool schema hash change. Add a GitHub Actions job that blocks a PR when the gate fails.
Create three seeded bad harnesses (prompt regression, weaker model, tool-schema break).
Tests first: each bad harness is blocked or rolled back; a good harness passes; record time-to-detect,
block rate and false-block rate.
Exit gate: demo script `make demo-gate` shows a bad harness blocked, with saved output.
```

### M6: Optimizer, E3, E4 (O11)
```
Milestone M6. Implement the harness optimizer per plan.md section 5.9: proposer sees only search-pool
traces via a read-only filesystem view; each edit has a written prediction; candidates are accepted
on selection tasks only; next round verifies predictions. Implement isolation: separate DB role and
container with no access to selection/held-out data, plus an automated test proving access is denied.
Arms: human harness, optimizer, random edits with equal edit/token/dollar budgets.
Then run E3 (transfer plus component ablation) and E4 exactly as preregistered, >= 3 optimizer seeds.
Report dev, selection, held-out gains, the gap, prediction hit rate, and failed predictions.
Ask me before any paid LLM spend and show the cost estimate first.
Exit gate: isolation test passes; E3 and E4 tables regenerate from saved traces.
```

### M7: Cost frontier, tenancy, load (O12, O13; E5, E6)
```
Milestone M7. Implement multi-tenancy (Postgres row-level security, per-tenant secrets, budgets,
policies, cost reports) with cross-tenant negative tests across API, DB, cache keys and traces.
Run E5: single small, single large, cascade, router, cache, code-style tool use, deterministic
controls; report dollars and tokens per successful task per model, with the Pareto frontier.
Run E6 with Locust or k6 against the control plane with a fixed-latency mock model; report bottleneck
and limits for this machine. Add Terraform as plan-only (do not apply), runbooks, SLOs.
Exit gate: cross-tenant tests fail safely; E5/E6 tables regenerate; clean deploy from a fresh clone.
```

### M8: Documentation and delivery (O14)
```
Milestone M8. Write: README (every number links to a saved run id), architecture doc, threat model
(STRIDE), results report, at least 3 honest postmortems of failures we hit, final RELATED_WORK.md,
and a demo script outline (live worker kill, bad harness blocked, trace explains a failure).
Audit against the Definition of Done in HARNESSOPS_SPEC.md: update ROADMAP.md with evidence for each
item; list any number in any document that does not come from a saved run and remove or fix it.
Exit gate: a fresh clone passes `make setup && make reproduce`; I will test on another machine.
```

---

## UTILITY PROMPTS

### CHECKPOINT (after every milestone)
```
Update ROADMAP.md and HANDOFF.md with what is truly working, partial, or not started, the exact
commands that prove it, and the next step. List every assumption you made and every test you modified
(with the reason). Run make lint, typecheck and test and show the output. Commit with a clear message.
```

### RESUME (new session or lost context)
```
Read HARNESSOPS_SPEC.md, plan.md, RELATED_WORK.md, ROADMAP.md and HANDOFF.md. Summarize the current
state in 10 lines and run make test. Do not change code until I confirm the next milestone.
```

### DEBUG (when something fails)
```
Do not change any test. Reproduce the failure and show the exact error. State 2-3 hypotheses ranked by
likelihood with the evidence for each. Test the top hypothesis with the smallest experiment. Fix the
root cause, rerun the failing test and the full suite, and add a regression test. If the fix reveals a
design flaw, stop and tell me instead of patching around it.
```

### HONESTY AUDIT (run before sharing anything)
```
Audit the repository. List every number, claim, citation and "working" status in README.md,
ROADMAP.md and docs/. For each, give the file and command that proves it or mark it UNSUPPORTED. Do
not fix anything yet; just report. Flag any test that was weakened, skipped or mocked in a way that
hides a failure.
```
