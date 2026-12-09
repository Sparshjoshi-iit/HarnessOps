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
| pytest | 9.2.0 | MIT | dev |
| ruff | 0.17.6 | MIT | dev |
| mypy | 2.4.1 | MIT | dev |
| pre-commit | 4.7.0 | MIT | dev |

## Deviations

- Local interpreter is 3.13.3 while `requires-python` is `>=3.12`; CI pins 3.12.
