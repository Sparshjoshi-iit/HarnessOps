# Versions

Record of library versions, licenses, API sources, and arm64 notes. Verify before use; flag anything paid or unavailable.

## Toolchain

| Tool | Version | License | Notes |
|---|---|---|---|
| Python (local) | 3.13.3 | PSF | Deviation: target is 3.12; CI runs 3.12 |
| Python (CI target) | 3.12 | PSF | via GitHub Actions setup-python |
| GNU make | 4.4.1 | GPL-3.0 | installed via Chocolatey this session |

## Python dependencies

Resolved from `make setup` on 2026-12-09. Declared ranges live in `pyproject.toml`. Licenses are per package metadata and are re-verified before each library is used in a runtime path.

| Package | Version | License | Notes |
|---|---|---|---|
| pydantic | 2.14.4 | MIT | runtime |
| fastapi | 0.166.0 | MIT | runtime (M1 mock world) |
| starlette | 1.10.0 | BSD-3-Clause | runtime (via fastapi) |
| uvicorn | 0.56.0 | BSD-3-Clause | runtime (mock world server) |
| psycopg[binary] | 3.3.10 | LGPL-3.0 | runtime (M2 lease engine) |
| pytest | 9.2.0 | MIT | dev |
| ruff | 0.17.6 | MIT | dev |
| mypy | 2.4.1 | MIT | dev |
| pre-commit | 4.7.0 | MIT | dev |
| httpx | 0.29.0 | BSD-3-Clause | dev (FastAPI TestClient) |
| hypothesis | 6.170.35 | MPL-2.0 | dev (property tests) |
| scipy | 1.18.1 | BSD-3-Clause | dev (exact binomial CIs) |
| numpy | 2.5.5 | BSD-3-Clause | runtime (via scipy) |
| opentelemetry-sdk | 1.46.1 | Apache-2.0 | runtime (O8) |
| opentelemetry-semantic-conventions | 0.67b1 | Apache-2.0 | via sdk |

## Semantic conventions

OTel GenAI agent spans are **Development** status. Attribute names used here were verified from the official spec on 2026-12-09 (`gen-ai-agent-spans.md`): `gen_ai.operation.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `error.type`; span name `{operation} {agent.name}` (we use `chat {model}`). Pin by package version; re-verify on upgrade.

## Deviations

- Local interpreter is 3.13.3 while `requires-python` is `>=3.12`; CI pins 3.12.

## Comparison runtimes (ADR-009, checked 2026-12-09)

Metadata read from PyPI JSON; guarantees remain vendor claims until tested under our chaos harness.

| Package | Version | License | arm64 | Notes |
|---|---|---|---|---|
| agentledger-runtime | 1.6.1 | Apache-2.0 | yes (`py3-none-any`) | requires Python >=3.11; candidate S4 |
| lynx-agent | 2.11.1 | Apache-2.0 | yes (`py3-none-any`) | requires Python >=3.11; candidate S4 |
