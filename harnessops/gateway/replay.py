"""Reconstruct a failure cause from exported span JSON."""

from typing import Any


def explain_failure(spans: list[dict[str, Any]]) -> str:
    for span in spans:
        attributes = span.get("attributes") or {}
        if attributes.get("error.type"):
            return (
                f"{span.get('name')} failed with {attributes['error.type']} "
                f"(model={attributes.get('gen_ai.request.model')})"
            )
    return "no error span found"
