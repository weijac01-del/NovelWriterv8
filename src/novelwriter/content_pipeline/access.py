from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from .paths import CONTENT_ROOT, REPO_ROOT


@lru_cache(maxsize=1)
def load_asset_registry() -> dict[str, Any]:
    path = CONTENT_ROOT / "40_runtime" / "registries" / "asset_registry.json"
    if not path.exists():
        return {"entries": []}
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=256)
def load_json_file(relative_path: str) -> Any:
    path = REPO_ROOT / relative_path
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=256)
def load_asset_envelope(asset_id: str) -> dict[str, Any] | None:
    registry = load_asset_registry()
    for entry in registry.get("entries", []):
        if entry.get("asset_id") == asset_id and entry.get("family") != "corpus":
            return load_json_file(str(entry["path"]))
    return None


@lru_cache(maxsize=256)
def load_asset_payload(asset_id: str) -> Any:
    envelope = load_asset_envelope(asset_id)
    if not envelope:
        return None
    return envelope.get("payload")


def clear_content_caches() -> None:
    load_asset_registry.cache_clear()
    load_json_file.cache_clear()
    load_asset_envelope.cache_clear()
    load_asset_payload.cache_clear()
    return None
