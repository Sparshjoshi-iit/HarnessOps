"""File-based harness registry: content hashes, lineage, diff, deploy/rollback (ADR-003)."""

import hashlib
import json
import shutil
from pathlib import Path
from typing import cast

_PREFIX_TAGS = {"prompts": "prompt", "tools": "tool", "policies": "policy"}
_FILE_TAGS = {"memory.yaml": "memory", "middleware.yaml": "middleware", "model.yaml": "model"}


def _tag(relpath: str) -> str:
    parts = Path(relpath).parts
    if parts and parts[0] in _PREFIX_TAGS:
        return _PREFIX_TAGS[parts[0]]
    return _FILE_TAGS.get(Path(relpath).name, "other")


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


class HarnessRegistry:
    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._registry_path = self.root / "registry.json"
        self._deploy_path = self.root / "deployments.json"
        self._registry: dict[str, dict[str, object]] = (
            json.loads(self._registry_path.read_text()) if self._registry_path.exists() else {}
        )
        self._deployments: dict[str, str] = (
            json.loads(self._deploy_path.read_text()) if self._deploy_path.exists() else {}
        )

    def _save(self) -> None:
        self._registry_path.write_text(json.dumps(self._registry, indent=2, sort_keys=True))
        self._deploy_path.write_text(json.dumps(self._deployments, indent=2, sort_keys=True))

    def write(self, harness_id: str, files: dict[str, str], parent: str | None = None) -> str:
        target = self.root / "harnesses" / harness_id
        if target.exists():
            shutil.rmtree(target)
        for relpath, content in files.items():
            path = target / relpath
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        hashes = {rel: _sha(text) for rel, text in sorted(files.items())}
        manifest = "\n".join(f"{rel}:{digest}" for rel, digest in hashes.items())
        manifest_hash = _sha(manifest)
        self._registry[harness_id] = {
            "parent": parent,
            "files": hashes,
            "hash": manifest_hash,
            "components": {rel: _tag(rel) for rel in hashes},
        }
        self._save()
        return manifest_hash

    def manifest_hash(self, harness_id: str) -> str:
        return str(self._registry[harness_id]["hash"])

    def files(self, harness_id: str) -> dict[str, str]:
        return dict(cast(dict[str, str], self._registry[harness_id]["files"]))

    def components(self, harness_id: str) -> dict[str, str]:
        return dict(cast(dict[str, str], self._registry[harness_id]["components"]))

    def lineage(self, harness_id: str) -> list[str]:
        chain: list[str] = []
        current: str | None = harness_id
        while current is not None:
            chain.append(current)
            parent = self._registry[current]["parent"]
            current = str(parent) if parent is not None else None
        return chain

    def diff(self, a: str, b: str) -> dict[str, list[str]]:
        fa, fb = self.files(a), self.files(b)
        return {
            "added": sorted(set(fb) - set(fa)),
            "removed": sorted(set(fa) - set(fb)),
            "changed": sorted(rel for rel in set(fa) & set(fb) if fa[rel] != fb[rel]),
        }

    def deploy(self, env: str, harness_id: str) -> None:
        self._deployments[env] = harness_id
        self._save()

    def current(self, env: str) -> str | None:
        return self._deployments.get(env)

    def rollback(self, env: str) -> str | None:
        current = self.current(env)
        if current is None:
            return None
        parent = self._registry[current]["parent"]
        if parent is None:
            return current
        self._deployments[env] = str(parent)
        self._save()
        return str(parent)
