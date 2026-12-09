# Handoff

## Current state

M0-B complete: `RELATED_WORK.md` findings split into `notes/<paper>.md` (7 files), `plan.md` bumped to v3 with the §4 reading-task specifics, and `PREREGISTRATION.md` E1/E2 drafted. M0-A skeleton committed. No experiments run.

## Next step

M0 reading: full-read the M0 papers in order, fill the `Full-read notes` TODOs in `notes/`, run the contribution go/no-go, and write the ADRs. Then draft `PREREGISTRATION.md` E3–E6.

## Open risks

- Local Python is 3.13.3, not the pinned 3.12 (CI runs 3.12). See `docs/VERSIONS.md`.
- `make` is available only after the Chocolatey install performed this session.
- `reproduce` is an intentional stub that fails.
- Notes for Meta-Harness, Harness-Bench, and the source-code study are not created yet (they have reading tasks but no section-2 findings); they will be written after their full reads.
- Git `core.autocrlf` emits LF→CRLF warnings on checkout; a `.gitattributes` pin may be needed for the Makefile later.

## Exact commands

- `make setup && make lint && make typecheck && make test`
- `make reproduce` (stub; fails by design until implemented)
