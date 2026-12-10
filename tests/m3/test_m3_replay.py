import json
from pathlib import Path

from harnessops.gateway.replay import explain_failure


def test_explain_failure_from_exported_trace() -> None:
    spans = json.loads(
        Path("docs/results/trace-export.json").read_text(encoding="utf-8")
    )
    message = explain_failure(spans)
    assert "CircuitOpen" in message
    assert "fake-model" in message
