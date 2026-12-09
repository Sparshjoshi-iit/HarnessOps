"""`make reproduce TARGET=<name>` dispatcher; regenerates saved results tables."""

import sys

from harnessops.experiments import e1, e2


def main(argv: list[str]) -> int:
    target = argv[0].upper() if argv else ""
    if target == "E1":
        e1_records = e1.load_runs()
        e1.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        e1.REPORT_PATH.write_text(e1.build_report(e1_records), encoding="utf-8")
        print(f"E1: regenerated {e1.REPORT_PATH.as_posix()} from {len(e1_records)} saved runs")
        return 0
    if target == "E2":
        e2_records = e2.load_runs()
        e2.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        e2.REPORT_PATH.write_text(e2.build_report(e2_records), encoding="utf-8")
        print(
            f"E2: regenerated {e2.REPORT_PATH.as_posix()} from {len(e2_records)} saved decisions"
        )
        return 0
    print(f"reproduce: unsupported TARGET={target!r} (supported: E1, E2)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
