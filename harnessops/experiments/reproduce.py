"""`make reproduce TARGET=<name>` dispatcher; regenerates saved results tables."""

import sys

from harnessops.experiments import e1, e2, e3, e4, e5, e6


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
    if target == "E3":
        e3_result = e3.load_runs()
        e3.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        e3.REPORT_PATH.write_text(e3.build_report(e3_result), encoding="utf-8")
        print(f"E3: regenerated {e3.REPORT_PATH.as_posix()}")
        return 0
    if target == "E4":
        e4_result = e4.load_runs()
        e4.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        e4.REPORT_PATH.write_text(e4.build_report(e4_result), encoding="utf-8")
        print(f"E4: regenerated {e4.REPORT_PATH.as_posix()}")
        return 0
    if target == "E5":
        e5_result = e5.load_runs()
        e5.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        e5.REPORT_PATH.write_text(e5.build_report(e5_result), encoding="utf-8")
        print(f"E5: regenerated {e5.REPORT_PATH.as_posix()}")
        return 0
    if target == "E6":
        e6_result = e6.load_runs()
        e6.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        e6.REPORT_PATH.write_text(e6.build_report(e6_result), encoding="utf-8")
        print(f"E6: regenerated {e6.REPORT_PATH.as_posix()}")
        return 0
    print(f"reproduce: unsupported TARGET={target!r} (supported: E1, E2, E3, E4, E5, E6)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
