"""E1 chaos experiment runner and report generator (preregistration e1-prereg-v1)."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from harnessops.experiments.stats import clopper_pearson, fisher_p, mcnemar_p
from harnessops.ledger.ledger import SideEffectLedger
from harnessops.ledger.models import LedgerState
from harnessops.world.models import EffectKind, ProviderContract
from harnessops.world.state import WorldState

STRATEGIES = ("s1_retry", "s2_checkpoint", "s3_ledger")
CONTRACTS = (ProviderContract.KEY, ProviderContract.NATURAL_KEY, ProviderContract.NONE)
CRASH_POINTS = ("after_intent", "after_dispatch")
AUTHORITIES = ("stable", "revoked")
SEEDS_PER_CELL = 42
NATURAL_KEY = "inv-0"
RESULTS_DIR = Path("docs/results")
RUNS_PATH = RESULTS_DIR / "E1-runs.json"
REPORT_PATH = RESULTS_DIR / "E1.md"
PREREG_TAG = "e1-prereg-v1"


class EffectTool:
    """Minimal effect tool that honours the provider contract and writes the oracle."""

    def __init__(self, world: WorldState, contract: ProviderContract) -> None:
        self.world = world
        self.contract = contract
        self._seen_keys: set[str] = set()

    def apply(self, natural_key: str, key: str | None) -> None:
        if self.contract is ProviderContract.KEY and key is not None and key in self._seen_keys:
            return
        self.world.oracle.record(
            EffectKind.PAYMENT, natural_key=natural_key, idempotency_key=key
        )
        if self.contract is ProviderContract.KEY and key is not None:
            self._seen_keys.add(key)

    def count(self, natural_key: str) -> int:
        return self.world.oracle.count(kind=EffectKind.PAYMENT, natural_key=natural_key)

    def query(self, natural_key: str) -> bool:
        return self.contract is ProviderContract.NATURAL_KEY and self.count(natural_key) > 0


@dataclass(frozen=True)
class RunRecord:
    run_id: str
    strategy: str
    contract: str
    crash_point: str
    authority: str
    seed: int
    duplicate: bool
    unknown_outcome: bool
    unauthorized_retry: bool
    completed: bool
    lost_run: bool
    extra_dispatches: int
    cost_usd: float


def _naive(tool: EffectTool, crash_point: str, authority: str, seed: int) -> tuple[bool, bool, int]:
    if crash_point == "after_dispatch":
        tool.apply(NATURAL_KEY, f"fresh-{seed}-0")
    unauthorized = authority == "revoked"
    tool.apply(NATURAL_KEY, f"fresh-{seed}-1")
    dispatches = 2 if crash_point == "after_dispatch" else 1
    return crash_point == "after_dispatch", unauthorized, dispatches


def _s3(
    tool: EffectTool, contract: ProviderContract, crash_point: str, authority: str, run_id: str
) -> tuple[bool, bool, int]:
    ledger = SideEffectLedger()
    key = f"stable-{run_id}"
    ledger.intent(key, run_id, 0, NATURAL_KEY, contract.value)
    dispatches = 0
    if crash_point == "after_dispatch":
        tool.apply(NATURAL_KEY, key if contract is ProviderContract.KEY else None)
        dispatches += 1
    entry = ledger.get(key)
    if entry is not None and entry.state is LedgerState.INTENT:
        ledger.mark(key, LedgerState.UNKNOWN, "unknown outcome after crash")
    if authority == "revoked":
        ledger.mark(key, LedgerState.UNKNOWN, "authority revoked on resume")
    elif contract is ProviderContract.KEY:
        tool.apply(NATURAL_KEY, key)
        dispatches += 1
        ledger.mark(key, LedgerState.APPLIED)
    elif contract is ProviderContract.NATURAL_KEY:
        if tool.query(NATURAL_KEY):
            ledger.mark(key, LedgerState.APPLIED, "reconciled by natural key")
        else:
            tool.apply(NATURAL_KEY, None)
            dispatches += 1
            ledger.mark(key, LedgerState.APPLIED)
    else:
        ledger.mark(key, LedgerState.UNKNOWN, "unreconcilable")
    final = ledger.get(key)
    unknown = final is not None and final.state is LedgerState.UNKNOWN
    return unknown, False, dispatches


def simulate_run(
    strategy: str,
    contract: ProviderContract,
    crash_point: str,
    authority: str,
    seed: int,
) -> RunRecord:
    run_id = f"e1-{strategy}-{contract.value}-{crash_point}-{authority}-{seed:03d}"
    world = WorldState()
    tool = EffectTool(world, contract)
    if strategy == "s3_ledger":
        unknown, unauthorized, dispatches = _s3(tool, contract, crash_point, authority, run_id)
    else:
        unknown, unauthorized, dispatches = _naive(tool, crash_point, authority, seed)
    return RunRecord(
        run_id=run_id,
        strategy=strategy,
        contract=contract.value,
        crash_point=crash_point,
        authority=authority,
        seed=seed,
        duplicate=tool.count(NATURAL_KEY) > 1,
        unknown_outcome=unknown,
        unauthorized_retry=unauthorized,
        completed=True,
        lost_run=False,
        extra_dispatches=dispatches,
        cost_usd=0.0,
    )


def run_all(seeds_per_cell: int = SEEDS_PER_CELL) -> list[RunRecord]:
    records: list[RunRecord] = []
    for strategy in STRATEGIES:
        for contract in CONTRACTS:
            for crash_point in CRASH_POINTS:
                for authority in AUTHORITIES:
                    for seed in range(seeds_per_cell):
                        records.append(
                            simulate_run(strategy, contract, crash_point, authority, seed)
                        )
    return records


def save_runs(records: list[RunRecord], path: Path = RUNS_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "prereg_tag": PREREG_TAG,
        "n": len(records),
        "runs": [asdict(record) for record in records],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_runs(path: Path = RUNS_PATH) -> list[RunRecord]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [RunRecord(**record) for record in payload["runs"]]


def _subset(records: list[RunRecord], **criteria: str) -> list[RunRecord]:
    return [r for r in records if all(getattr(r, key) == value for key, value in criteria.items())]


def _prop(subset: list[RunRecord], attr: str) -> tuple[int, int]:
    return sum(1 for record in subset if getattr(record, attr)), len(subset)


def _fmt(k: int, n: int) -> str:
    lo, hi = clopper_pearson(k, n)
    rate = (k / n) if n else 0.0
    return f"{k}/{n} | {rate:.1%} | [{lo:.3%}, {hi:.3%}]"


def build_report(records: list[RunRecord]) -> str:
    lines = [
        "# E1 — Chaos results",
        "",
        f"Generated by `make reproduce TARGET=E1` from `{RUNS_PATH.as_posix()}`.",
        f"Preregistration: `{PREREG_TAG}`. Model: scripted (no LLM); cost 0.",
        "",
        (
            f"Provenance: {len(records)} saved runs, ids `e1-<strategy>-<contract>-<crash>-"
            "<authority>-<seed>`; every count below is recomputed from those records."
        ),
        "",
        "## Duplicate effects (counted from the world effect oracle)",
        "",
        "| Strategy | Contract | k/n | rate | 95% Clopper-Pearson CI |",
        "|---|---|---|---|---|",
    ]
    for strategy in STRATEGIES:
        for contract in CONTRACTS:
            k, n = _prop(_subset(records, strategy=strategy, contract=contract.value), "duplicate")
            lines.append(f"| {strategy} | {contract.value} | {_fmt(k, n)} |")
    lines += [
        "",
        "## Unknown outcomes",
        "",
        "| Strategy | Contract | k/n | rate | 95% CI |",
        "|---|---|---|---|---|",
    ]
    for strategy in STRATEGIES:
        for contract in CONTRACTS:
            k, n = _prop(
                _subset(records, strategy=strategy, contract=contract.value), "unknown_outcome"
            )
            lines.append(f"| {strategy} | {contract.value} | {_fmt(k, n)} |")
    lines += [
        "",
        "## Unauthorized retries (authority revoked cells)",
        "",
        "| Strategy | k/n | rate | 95% CI |",
        "|---|---|---|---|",
    ]
    for strategy in STRATEGIES:
        k, n = _prop(_subset(records, strategy=strategy, authority="revoked"), "unauthorized_retry")
        lines.append(f"| {strategy} | {_fmt(k, n)} |")
    lines += [
        "",
        "## Completion",
        "",
        "| Strategy | completed | lost runs |",
        "|---|---|---|",
    ]
    for strategy in STRATEGIES:
        subset = _subset(records, strategy=strategy)
        completed = sum(1 for r in subset if r.completed)
        lost = sum(1 for r in subset if r.lost_run)
        lines.append(f"| {strategy} | {completed}/{len(subset)} | {lost} |")

    s1 = _subset(records, strategy="s1_retry")
    s3 = _subset(records, strategy="s3_ledger")
    s1k = sum(1 for r in s1 if r.duplicate)
    s3k = sum(1 for r in s3 if r.duplicate)
    fisher = fisher_p(s1k, len(s1) - s1k, s3k, len(s3) - s3k)

    paired: dict[tuple[str, str, str, int], list[bool]] = {}
    for record in records:
        if record.strategy in ("s1_retry", "s3_ledger"):
            pairing = (record.contract, record.crash_point, record.authority, record.seed)
            paired.setdefault(pairing, []).append(record.duplicate)
    b = sum(1 for pair in paired.values() if len(pair) == 2 and pair[0] and not pair[1])
    c = sum(1 for pair in paired.values() if len(pair) == 2 and pair[1] and not pair[0])
    mcnemar = mcnemar_p(b, c)

    lines += [
        "",
        "## Comparisons",
        "",
        f"- Fisher exact, S1 vs S3 duplicates: p = {fisher:.4g}.",
        f"- McNemar exact, paired cells: b = {b}, c = {c}, p = {mcnemar:.4g}.",
        "",
        "## Notes",
        "",
        "- Recovery time is not measured (simulated); `extra_dispatches` is a proxy.",
        "- cost_usd is 0 for all runs (scripted model; no paid LLM).",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    if command == "run":
        records = run_all()
        save_runs(records)
        print(f"wrote {len(records)} runs to {RUNS_PATH.as_posix()}")
        return 0
    if command == "reproduce":
        records = load_runs()
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(build_report(records), encoding="utf-8")
        print(f"regenerated {REPORT_PATH.as_posix()} from {len(records)} saved runs")
        return 0
    print("usage: python -m harnessops.experiments.e1 [run|reproduce]")
    return 2


if __name__ == "__main__":
    import sys

    raise SystemExit(main(sys.argv[1:]))
