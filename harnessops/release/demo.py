"""`make demo-gate`: gate a good harness and three seeded bad harnesses; record rates."""

from pathlib import Path
from typing import cast

from harnessops.release import fixtures
from harnessops.release.controller import ReleaseController
from harnessops.release.models import GateResult

OUT = Path("docs/results/M5-demo-gate.txt")

BAD = (fixtures.PROMPT_REGRESSION, fixtures.WEAKER_MODEL, fixtures.SCHEMA_BREAK)


def run_demo() -> dict[str, object]:
    results: dict[str, GateResult] = {}
    for harness in (fixtures.GOOD, *BAD):
        results[harness.name] = ReleaseController(fixtures.GOOD).gate(harness)
    blocked_bad = sum(1 for harness in BAD if not results[harness.name].passed)
    false_block = 0 if results[fixtures.GOOD.name].passed else 1
    return {
        "results": results,
        "block_rate": blocked_bad / len(BAD),
        "false_block_rate": float(false_block),
    }


def main() -> int:
    summary = run_demo()
    results = cast(dict[str, GateResult], summary["results"])
    lines = ["# M5 release-gate demo", ""]
    for harness in (fixtures.GOOD, *BAD):
        result = results[harness.name]
        verdict = "PASS" if result.passed else "BLOCKED"
        reasons = "; ".join(result.reasons) if result.reasons else "-"
        lines.append(f"{harness.name}: {verdict} ({reasons})")
    lines += [
        "",
        f"block rate (bad harnesses): {cast(float, summary['block_rate']):.0%}",
        f"false-block rate (good harness): {cast(float, summary['false_block_rate']):.0%}",
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
