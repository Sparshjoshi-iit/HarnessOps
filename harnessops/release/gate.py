"""CI release gate: block a candidate harness that regresses the incumbent."""

import sys

from harnessops.release.controller import ReleaseController
from harnessops.release.fixtures import GOOD, HARNESSES


def main(argv: list[str]) -> int:
    name = argv[0] if argv else GOOD.name
    candidate = HARNESSES.get(name)
    if candidate is None:
        print(f"gate: unknown candidate {name!r}; known: {sorted(HARNESSES)}")
        return 2
    result = ReleaseController(GOOD).gate(candidate)
    if result.passed:
        print(f"release gate: PASSED ({candidate.name})")
        return 0
    print(f"release gate: BLOCKED ({candidate.name}): " + "; ".join(result.reasons))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
