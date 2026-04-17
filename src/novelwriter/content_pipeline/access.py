from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from .build import BuildRoots
from .paths import CONTENT_ROOT


@lru_cache(maxsize=32)
def _resolve_build_roots(content_root: Path | BuildRoots | None) -> BuildRoots:
    if isinstance(content_root, BuildRoots):
        return content_root
    return BuildRoots.from_content_root(content_root or CONTENT_ROOT)


@lru_cache(maxsize=32)
def load_asset_registry(content_root: Path | BuildRoots | None = None) -> dict[str, Any]:
    roots = _resolve_build_roots(content_root)
    path = roots.runtime_root / "registries" / "asset_registry.json"
    if not path.exists():
        return {"entries": []}
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=256)
def load_json_file(relative_path: str, content_root: Path | BuildRoots | None = None) -> Any:
    roots = _resolve_build_roots(content_root)
    path = roots.repo_root / relative_path
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=256)
def load_asset_envelope(
    asset_id: str, content_root: Path | BuildRoots | None = None
) -> dict[str, Any] | None:
    registry = load_asset_registry(content_root)
    for entry in registry.get("entries", []):
        if entry.get("asset_id") == asset_id and entry.get("family") != "corpus":
            return load_json_file(str(entry["path"]), content_root)
    return None


@lru_cache(maxsize=256)
def load_asset_payload(asset_id: str, content_root: Path | BuildRoots | None = None) -> Any:
    envelope = load_asset_envelope(asset_id, content_root)
    if not envelope:
        return None
    return envelope.get("payload")


VALID_SURFACE_NAMES = frozenset(
    {"blueprint", "guided_workflow", "planning_studio", "writing_studio", "reference_panels"}
)


@lru_cache(maxsize=16)
def load_surface_bundle(
    surface: str, content_root: Path | BuildRoots | None = None
) -> dict[str, Any] | None:
    """Load a governed runtime surface bundle by surface name.

    Returns the parsed bundle dict or ``None`` when the bundle file does not
    exist.  Raises ``ValueError`` for unknown surface names so callers cannot
    silently request an invalid surface.
    """
    if surface not in VALID_SURFACE_NAMES:
        raise ValueError(
            f"Unknown surface {surface!r}; valid surfaces: {sorted(VALID_SURFACE_NAMES)}"
        )
    roots = _resolve_build_roots(content_root)
    path = roots.runtime_root / "surface_bundles" / surface / "bundle.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=16)
def load_runtime_bundle_registry(
    content_root: Path | BuildRoots | None = None,
) -> dict[str, Any]:
    """Load the runtime bundle registry."""
    roots = _resolve_build_roots(content_root)
    path = roots.runtime_root / "registries" / "runtime_bundle_registry.json"
    if not path.exists():
        return {"bundles": []}
    return json.loads(path.read_text(encoding="utf-8"))


def clear_content_caches() -> None:
    _resolve_build_roots.cache_clear()
    load_asset_registry.cache_clear()
    load_json_file.cache_clear()
    load_asset_envelope.cache_clear()
    load_asset_payload.cache_clear()
    load_surface_bundle.cache_clear()
    load_runtime_bundle_registry.cache_clear()
    return None
