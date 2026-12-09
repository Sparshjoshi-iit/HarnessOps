# Handoff

## Current state

M0-A complete: repo skeleton, package layout, packaging, Makefile, CI, and one passing trivial test. No experiments run.

## Next step

M0 reading: full-read the M0 papers, upgrade `RELATED_WORK.md`, write `notes/` and ADRs, draft `PREREGISTRATION.md`.

## Open risks

- Local Python is 3.13.3, not the pinned 3.12 (CI runs 3.12). See `docs/VERSIONS.md`.
- `make` is available only after the Chocolatey install performed in this session.
- `reproduce` is an intentional stub that fails.

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make reproduce` (stub; fails by design until implemented)
