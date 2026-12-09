from harnessops.experiments import e2


def test_gate_decision_is_deterministic() -> None:
    first = e2.gate_decision(100, 0.10, 0)
    second = e2.gate_decision(100, 0.10, 0)
    assert first == second


def test_large_regression_detected_in_large_suite() -> None:
    detections = [e2.gate_decision(400, 0.15, r).detected for r in range(50)]
    assert sum(detections) / len(detections) >= 0.8


def test_aa_keeps_false_alarms_low() -> None:
    detections = [e2.gate_decision(400, 0.0, r).detected for r in range(50)]
    assert sum(detections) / len(detections) <= 0.2


def test_report_is_byte_identical() -> None:
    records = e2.run_all(decisions=5, aa_decisions=5)
    assert e2.build_report(records) == e2.build_report(records)
