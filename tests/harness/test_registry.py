from harnessops.harness.registry import HarnessRegistry

FILES_V1 = {
    "prompts/main.txt": "You are a helpful agent.",
    "tools/pay.json": '{"name": "pay"}',
    "policies/p.yaml": "allow: true",
    "memory.yaml": "notes: []",
    "middleware.yaml": "retry: 1",
    "model.yaml": "model: fake",
}


def test_hash_is_deterministic_and_content_addressed(tmp_path: object) -> None:
    registry = HarnessRegistry(tmp_path)
    first = registry.write("h1", FILES_V1)
    second = registry.write("h1b", FILES_V1)
    assert first == second
    changed = dict(FILES_V1)
    changed["prompts/main.txt"] = "different"
    assert registry.write("h2", changed) != first


def test_lineage_diff_and_rollback(tmp_path: object) -> None:
    registry = HarnessRegistry(tmp_path)
    registry.write("h1", FILES_V1)
    changed = dict(FILES_V1)
    changed["tools/pay.json"] = '{"name": "pay", "v": 2}'
    registry.write("h2", changed, parent="h1")
    assert registry.lineage("h2") == ["h2", "h1"]
    assert registry.diff("h1", "h2")["changed"] == ["tools/pay.json"]
    registry.deploy("prod", "h2")
    assert registry.current("prod") == "h2"
    assert registry.rollback("prod") == "h1"
    assert registry.current("prod") == "h1"


def test_component_tags(tmp_path: object) -> None:
    registry = HarnessRegistry(tmp_path)
    registry.write("h1", FILES_V1)
    tags = registry.components("h1")
    assert tags["prompts/main.txt"] == "prompt"
    assert tags["tools/pay.json"] == "tool"
    assert tags["policies/p.yaml"] == "policy"
    assert tags["memory.yaml"] == "memory"
    assert tags["middleware.yaml"] == "middleware"
    assert tags["model.yaml"] == "model"
