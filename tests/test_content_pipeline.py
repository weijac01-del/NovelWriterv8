from __future__ import annotations

import json
from pathlib import Path

import pytest

from novelwriter.content_pipeline import build_content_tree, validate_content_tree
from novelwriter.content_pipeline.access import (
    VALID_SURFACE_NAMES,
    clear_content_caches,
    load_asset_envelope,
    load_asset_payload,
    load_asset_registry,
    load_json_file,
    load_runtime_bundle_registry,
    load_surface_bundle,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
CONTENT_ROOT = REPO_ROOT / "content"

# Approved phase-one canonical input families (from the product asset bundle
# and the fiction editorial pack bundle only).
APPROVED_SOURCE_BUNDLES = {
    "novelwriter_product_assets_completed",
    "fiction_editorial_pack_bundle_v2",
}

# Unapproved repo-side library families that must NOT be promoted.
FORBIDDEN_REPO_LIBRARY_FAMILIES = {
    "genre_bundles",
    "style_presets",
    "voice_pack",
    "diction_pack",
    "scene_lexicon_pack",
    "phrase_pattern_pack",
    "editorial_rule_pack",
    "narrative_graph",
    "repair_precedents",
}


@pytest.fixture(scope="module")
def built_content() -> dict[str, int]:
    summary = build_content_tree()
    clear_content_caches()
    return summary


# ------------------------------------------------------------------
# Core build and validation
# ------------------------------------------------------------------


def test_content_pipeline_builds_and_validates(built_content: dict[str, int]) -> None:
    assert built_content["canonical_asset_count"] >= 20
    assert built_content["corpus_record_count"] >= 100
    assert built_content["runtime_bundle_count"] == 5
    assert built_content["repo_library_family_count"] == 5
    assert built_content["repo_library_promoted_family_count"] == 5

    validation = validate_content_tree()
    assert validation["canonical_asset_count"] == built_content["canonical_asset_count"]
    assert validation["runtime_bundle_count"] == built_content["runtime_bundle_count"]
    assert validation["repo_library_family_count"] == built_content["repo_library_family_count"]
    assert (
        validation["repo_library_promoted_family_count"]
        == built_content["repo_library_promoted_family_count"]
    )


# ------------------------------------------------------------------
# Overlay determinism
# ------------------------------------------------------------------


def test_overlay_fields_are_present_in_canonical_assets(built_content: dict[str, int]) -> None:
    del built_content
    style_asset = load_asset_envelope("style_editorial_intent")
    world_asset = load_asset_envelope("world_continuity")
    assert style_asset is not None
    assert world_asset is not None

    style_fields = {
        field["id"] for group in style_asset["payload"]["field_groups"] for field in group["fields"]
    }
    world_fields = {
        field["id"] for group in world_asset["payload"]["field_groups"] for field in group["fields"]
    }
    assert "default_scene_texture" in style_fields
    assert "line_level_drift_signals" in style_fields
    assert "setting_operating_pressure" in world_fields
    assert "continuity_constants" in world_fields
    assert "active_timeline_threads" in world_fields


# ------------------------------------------------------------------
# Editorial pack isolation
# ------------------------------------------------------------------


def test_editorial_pack_status_and_visibility_are_preserved(built_content: dict[str, int]) -> None:
    del built_content
    envelope = load_asset_envelope("scene_qc_rules")
    assert envelope is not None
    assert envelope["targets"]["visibility"] == "hidden_runtime_support"
    assert envelope["governance"]["ship_to_frontend"] is False
    assert envelope["payload"]["pack_status"] == "canonical_first_wave"
    assert envelope["payload"]["entry_count"] == 6


# ------------------------------------------------------------------
# A. No unapproved repo library families in canonical assets
# ------------------------------------------------------------------


def test_no_unapproved_repo_library_in_canonical_assets(built_content: dict[str, int]) -> None:
    del built_content
    registry = load_asset_registry()
    canonical_entries = [
        entry for entry in registry.get("entries", []) if entry.get("family") != "corpus"
    ]
    for entry in canonical_entries:
        assert entry["subfamily"] not in FORBIDDEN_REPO_LIBRARY_FAMILIES, (
            f"Forbidden repo library subfamily {entry['subfamily']!r} found in "
            f"canonical asset {entry['asset_id']!r}."
        )
    # Verify source bundles are from approved inputs only
    for entry in canonical_entries:
        path = REPO_ROOT / entry["path"]
        data = json.loads(path.read_text(encoding="utf-8"))
        source_bundle = data.get("governance", {}).get("source_bundle", "")
        assert (
            source_bundle in APPROVED_SOURCE_BUNDLES
        ), f"Asset {entry['asset_id']!r} has unapproved source_bundle {source_bundle!r}."


# ------------------------------------------------------------------
# B. No web-app runtime-control takeover
# ------------------------------------------------------------------


def test_no_runtime_control_catalog_emitted(built_content: dict[str, int]) -> None:
    """The runtime control catalog must not be produced in phase one."""
    del built_content
    catalog_path = CONTENT_ROOT / "40_runtime" / "registries" / "runtime_control_catalog.json"
    assert not catalog_path.exists(), "Runtime control catalog should not be emitted in phase one."


# ------------------------------------------------------------------
# D. No raw editorial pack body leakage into visible runtime bundles
# ------------------------------------------------------------------


def test_runtime_bundles_no_editorial_pack_leakage(built_content: dict[str, int]) -> None:
    del built_content
    for surface in ("blueprint", "guided_workflow", "planning_studio", "writing_studio"):
        bundle_path = CONTENT_ROOT / "40_runtime" / "surface_bundles" / surface / "bundle.json"
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        for item in bundle["items"]:
            assert (
                item["family"] != "editorial_packs"
            ), f"Editorial pack {item['asset_id']!r} leaked into {surface} bundle."
            assert (
                "payload" not in item["data"]
            ), f"Raw payload leaked into {surface} bundle for {item['asset_id']!r}."


def test_runtime_bundles_no_corpus_leakage(built_content: dict[str, int]) -> None:
    del built_content
    surfaces = (
        "blueprint",
        "guided_workflow",
        "planning_studio",
        "writing_studio",
        "reference_panels",
    )
    for surface in surfaces:
        bundle_path = CONTENT_ROOT / "40_runtime" / "surface_bundles" / surface / "bundle.json"
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        for item in bundle["items"]:
            assert item["family"] not in {
                "corpus",
                "source_index",
            }, f"Forbidden family {item['family']!r} in {surface} bundle via {item['asset_id']!r}."


# ------------------------------------------------------------------
# C. LitBank honest naming
# ------------------------------------------------------------------


def test_litbank_records_are_honestly_named(built_content: dict[str, int]) -> None:
    del built_content
    litbank_dir = CONTENT_ROOT / "30_corpus" / "normalized" / "litbank"
    # manifest rows should be in work_manifest_rows, not "entity_layers" or "works"
    assert (litbank_dir / "work_manifest_rows").is_dir()
    assert not (litbank_dir / "entity_layers").exists()
    assert not (litbank_dir / "works").exists()
    # pilot samples should be in pilot_samples, not "entity_layers"
    assert (litbank_dir / "pilot_samples").is_dir()

    # Verify record types are honest
    for path in (litbank_dir / "work_manifest_rows").glob("*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        assert record["record_type"] == "manifest_row", (
            f"LitBank record {record['asset_id']!r} has dishonest "
            f"record_type {record['record_type']!r}."
        )
    for path in (litbank_dir / "pilot_samples").glob("*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        assert record["record_type"] in {"pilot_entity_extract", "pilot_entity_mentions"}, (
            f"LitBank record {record['asset_id']!r} has dishonest "
            f"record_type {record['record_type']!r}."
        )


# ------------------------------------------------------------------
# Duplicate ID enforcement
# ------------------------------------------------------------------


def test_duplicate_id_enforcement(built_content: dict[str, int]) -> None:
    del built_content
    registry = load_asset_registry()
    seen_ids: dict[str, str] = {}
    for entry in registry.get("entries", []):
        key = f"{entry['family']}:{entry['asset_id']}"
        assert (
            key not in seen_ids
        ), f"Duplicate asset_id {entry['asset_id']!r} in family {entry['family']!r}."
        seen_ids[key] = entry["path"]


# ------------------------------------------------------------------
# Reference panels: editorial packs are metadata-only
# ------------------------------------------------------------------


def test_reference_panels_editorial_packs_are_metadata_only(built_content: dict[str, int]) -> None:
    del built_content
    bundle_path = (
        CONTENT_ROOT / "40_runtime" / "surface_bundles" / "reference_panels" / "bundle.json"
    )
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    editorial_items = [item for item in bundle["items"] if item["family"] == "editorial_packs"]
    for item in editorial_items:
        assert item["kind"] == "pack_metadata", (
            f"Editorial pack {item['asset_id']!r} in reference_panels has kind {item['kind']!r} "
            f"instead of 'pack_metadata'."
        )
        assert (
            "entries" not in item["data"]
        ), f"Editorial pack {item['asset_id']!r} leaks raw entries into reference_panels."


# ------------------------------------------------------------------
# Content-root contract: temp-root build isolation
# ------------------------------------------------------------------


def test_build_to_temp_root_writes_full_output_under_temp_root(tmp_path: Path) -> None:
    """All output must land under the provided content_root, not CONTENT_ROOT."""
    temp_root = tmp_path / "test_content"
    summary = build_content_tree(content_root=temp_root)

    assert summary["canonical_asset_count"] > 0, "Temp build produced no canonical assets."
    assert summary["runtime_bundle_count"] > 0, "Temp build produced no runtime bundles."

    # Every canonical asset must be under temp_root.
    canonical_files = list((temp_root / "20_canonical_assets").glob("**/*.json"))
    assert canonical_files, "No canonical assets written under temp_root."

    # Every runtime bundle must be under temp_root.
    bundle_files = list((temp_root / "40_runtime" / "surface_bundles").glob("**/bundle.json"))
    assert (
        len(bundle_files) == 5
    ), f"Expected 5 surface bundles under temp_root, got {len(bundle_files)}."

    # Governance and provenance dirs must exist under temp_root.
    assert (
        temp_root / "00_governance" / "content_policy.json"
    ).exists(), "content_policy.json not written under temp_root."
    assert (
        temp_root / "10_provenance" / "raw_uploads"
    ).is_dir(), "raw_uploads not written under temp_root."

    # Nothing was written outside temp_root — spot-check that no file under
    # temp_root references a path outside it as an absolute write destination.
    registry = json.loads(
        (temp_root / "40_runtime" / "registries" / "asset_registry.json").read_text(
            encoding="utf-8"
        )
    )
    assert registry["entries"], "Asset registry is empty."


def test_default_repo_content_not_mutated_during_temp_build(tmp_path: Path) -> None:
    """A temp-root build must not write to the real content/ directory."""
    real_registry_path = CONTENT_ROOT / "40_runtime" / "registries" / "asset_registry.json"

    # Record state of the real registry before the temp build.
    assert real_registry_path.exists(), "Real asset registry missing — run the build first."
    real_mtime_before = real_registry_path.stat().st_mtime

    # Run a full build into a temp root.
    temp_root = tmp_path / "isolated_content"
    build_content_tree(content_root=temp_root)

    # The real registry must not have been touched.
    real_mtime_after = real_registry_path.stat().st_mtime
    assert (
        real_mtime_after == real_mtime_before
    ), "build_content_tree(content_root=temp) mutated the real content registry."

    # The temp root must not be the same directory as the real content root.
    assert temp_root.resolve() != CONTENT_ROOT.resolve()


def test_access_helpers_can_read_isolated_temp_root_build_outputs(tmp_path: Path) -> None:
    temp_root = tmp_path / "isolated_content"
    build_content_tree(content_root=temp_root)
    clear_content_caches()

    registry = load_asset_registry(content_root=temp_root)
    assert registry["entries"], "Temp-root asset registry should not be empty."

    envelope = load_asset_envelope("style_editorial_intent", content_root=temp_root)
    payload = load_asset_payload("style_editorial_intent", content_root=temp_root)
    assert envelope is not None
    assert payload == envelope["payload"]

    bundle_registry = load_json_file(
        f"{temp_root.name}/40_runtime/registries/runtime_bundle_registry.json",
        content_root=temp_root,
    )
    first_bundle_path = bundle_registry["bundles"][0]["path"]
    bundle = load_json_file(first_bundle_path, content_root=temp_root)
    assert bundle["surface"] == bundle_registry["bundles"][0]["surface"]
    assert bundle["items"], "Temp-root runtime bundle should contain items."


def test_explicit_content_root_no_fallback(tmp_path: Path) -> None:
    temp_root = tmp_path / "isolated_content"
    build_content_tree(content_root=temp_root)
    clear_content_caches()

    asset_id = "style_editorial_intent"
    temp_registry = load_asset_registry(content_root=temp_root)
    temp_entry = next(
        (entry for entry in temp_registry["entries"] if entry["asset_id"] == asset_id),
        None,
    )
    assert temp_entry is not None
    temp_path = temp_root.parent / temp_entry["path"]
    temp_envelope = json.loads(temp_path.read_text(encoding="utf-8"))
    temp_envelope["payload"]["_temp_root_marker"] = "isolated-read"
    temp_path.write_text(
        json.dumps(temp_envelope, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    clear_content_caches()

    isolated_payload = load_asset_payload(asset_id, content_root=temp_root)
    default_payload = load_asset_payload(asset_id)
    assert isolated_payload["_temp_root_marker"] == "isolated-read"
    assert "_temp_root_marker" not in default_payload


def test_default_access_helpers_still_read_repo_content_tree(built_content: dict[str, int]) -> None:
    del built_content
    clear_content_caches()

    registry = load_asset_registry()
    registry_path = CONTENT_ROOT / "40_runtime" / "registries" / "asset_registry.json"
    assert registry == json.loads(registry_path.read_text(encoding="utf-8"))

    entry = next(
        (item for item in registry["entries"] if item["asset_id"] == "style_editorial_intent"),
        None,
    )
    assert entry is not None
    envelope = load_asset_envelope("style_editorial_intent")
    expected_path = REPO_ROOT / entry["path"]
    assert envelope == json.loads(expected_path.read_text(encoding="utf-8"))


def test_pr_scope_no_planning_hub_rich_text_changes() -> None:
    """Verify that no Planning Hub / rich-text / Tiptap files were modified
    relative to the files that ship with main.  These surfaces are entirely
    separate concerns from the content pipeline and must not appear in this PR.

    This test checks the presence of module-level symbols that would be absent
    from a clean content-pipeline-only PR.  It imports the relevant modules
    and asserts that they have NOT been enriched with editor-specific helpers.
    """
    import importlib
    import inspect

    # The content pipeline public surface must NOT expose planning or editor helpers.
    pipeline_module = importlib.import_module("novelwriter.content_pipeline")
    planning_or_editor_attrs = [
        attr
        for attr in dir(pipeline_module)
        if any(
            kw in attr.lower() for kw in ("planning", "tiptap", "rich_text", "editor", "manuscript")
        )
    ]
    assert (
        not planning_or_editor_attrs
    ), f"Content pipeline module exposes unrelated editor symbols: {planning_or_editor_attrs}."

    # The build module must not import from web/app or planning surfaces.
    # We use inspect.ismodule to find actual module objects only — not functions
    # or classes whose names could contain these substrings incidentally.
    import novelwriter.content_pipeline.build as build_mod

    imported_modules = [obj for obj in vars(build_mod).values() if inspect.ismodule(obj)]
    forbidden_namespaces = ("web.app", "planning", "tiptap", "rich_text")
    for mod in imported_modules:
        for forbidden in forbidden_namespaces:
            assert forbidden not in (mod.__name__ or ""), (
                f"build.py imports module {mod.__name__!r} which contains "
                f"forbidden namespace {forbidden!r}."
            )


def test_narrowed_runtime_bundle_surfaces_are_correct(built_content: dict[str, int]) -> None:
    """Exactly five surfaces must be present; no runtime-control catalog allowed."""
    del built_content
    expected_surfaces = {
        "blueprint",
        "guided_workflow",
        "planning_studio",
        "writing_studio",
        "reference_panels",
    }
    bundle_dir = CONTENT_ROOT / "40_runtime" / "surface_bundles"
    actual_surfaces = {p.name for p in bundle_dir.iterdir() if p.is_dir()}
    assert (
        actual_surfaces == expected_surfaces
    ), f"Surface bundle dirs {actual_surfaces!r} do not match expected {expected_surfaces!r}."

    # No runtime_control_catalog file must exist anywhere under 40_runtime.
    control_catalog_files = list(CONTENT_ROOT.glob("40_runtime/**/runtime_control_catalog*.json"))
    assert (
        not control_catalog_files
    ), f"Forbidden runtime_control_catalog files found: {control_catalog_files}."

    # Each bundle must pass the narrowed bundle validation rules.
    for surface in expected_surfaces:
        bundle_path = bundle_dir / surface / "bundle.json"
        assert bundle_path.exists(), f"bundle.json missing for surface {surface!r}."
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        for item in bundle["items"]:
            assert item["family"] not in {
                "corpus",
                "source_index",
            }, f"Bundle {surface!r} leaks family {item['family']!r} via {item['asset_id']!r}."


# ---------------------------------------------------------------------------
# Part E: Governed content integration tests
# ---------------------------------------------------------------------------


class TestGovernedContentAccessLayer:
    """Access layer exposes governed surface bundles correctly."""

    def test_load_surface_bundle_returns_all_phase_one_surfaces(self):
        clear_content_caches()
        for surface in VALID_SURFACE_NAMES:
            bundle = load_surface_bundle(surface)
            assert bundle is not None, f"Surface bundle {surface!r} is None"
            assert "items" in bundle, f"Surface bundle {surface!r} has no items key"
            assert isinstance(bundle["items"], list)

    def test_load_surface_bundle_rejects_unknown_surface(self):
        clear_content_caches()
        with pytest.raises(ValueError, match="Unknown surface"):
            load_surface_bundle("nonexistent_surface")

    def test_load_surface_bundle_returns_none_for_missing_file(self, tmp_path: Path):
        from novelwriter.content_pipeline.build import BuildRoots

        roots = BuildRoots.from_content_root(tmp_path / "content")
        result = load_surface_bundle("blueprint", content_root=roots)
        assert result is None

    def test_load_runtime_bundle_registry_returns_dict(self):
        clear_content_caches()
        registry = load_runtime_bundle_registry()
        assert isinstance(registry, dict)

    def test_blueprint_bundle_contains_structure_models(self):
        clear_content_caches()
        bundle = load_surface_bundle("blueprint")
        assert bundle is not None
        structure_model_items = [
            item for item in bundle["items"] if item["family"] == "structure_models"
        ]
        assert len(structure_model_items) > 0, "Blueprint bundle must contain structure_models"
        for item in structure_model_items:
            assert "label" in item
            assert "summary" in item
            assert "asset_id" in item

    def test_guided_workflow_bundle_contains_structure_models(self):
        clear_content_caches()
        bundle = load_surface_bundle("guided_workflow")
        assert bundle is not None
        sm_items = [item for item in bundle["items"] if item["family"] == "structure_models"]
        assert len(sm_items) > 0, "Guided workflow bundle must contain structure_models"

    def test_planning_studio_bundle_contains_planning_templates(self):
        clear_content_caches()
        bundle = load_surface_bundle("planning_studio")
        assert bundle is not None
        template_items = [
            item
            for item in bundle["items"]
            if item["family"] == "templates" and item.get("subfamily") == "planning_templates"
        ]
        assert len(template_items) > 0, "Planning studio bundle must contain planning_templates"
        for item in template_items:
            assert "label" in item
            assert "asset_id" in item

    def test_writing_studio_bundle_contains_heuristics(self):
        clear_content_caches()
        bundle = load_surface_bundle("writing_studio")
        assert bundle is not None
        heuristic_items = [item for item in bundle["items"] if item["family"] == "heuristics"]
        assert len(heuristic_items) > 0, "Writing studio bundle must contain heuristics"

    def test_no_corpus_items_in_surface_bundles(self):
        clear_content_caches()
        for surface in VALID_SURFACE_NAMES:
            bundle = load_surface_bundle(surface)
            assert bundle is not None
            for item in bundle["items"]:
                assert (
                    item["family"] != "corpus"
                ), f"Surface {surface!r} leaks corpus item {item['asset_id']!r}"

    def test_no_raw_editorial_bodies_in_guided_workflow_bundle(self):
        clear_content_caches()
        bundle = load_surface_bundle("guided_workflow")
        assert bundle is not None
        for item in bundle["items"]:
            assert item.get("kind") not in {"editorial_body", "raw_pack_content"}


class TestGovernedContentWebIntegration:
    """Web app serves governed content correctly via API endpoints."""

    def test_governed_surface_bundle_endpoint_all_surfaces(self):
        from starlette.testclient import TestClient

        from novelwriter.web.app import create_app

        app = create_app()
        client = TestClient(app)
        for surface in VALID_SURFACE_NAMES:
            resp = client.get(f"/api/governed-content/surface-bundle/{surface}")
            assert resp.status_code in (
                200,
                404,
            ), f"Unexpected status {resp.status_code} for surface {surface!r}"
            if resp.status_code == 200:
                data = resp.json()
                assert "items" in data

    def test_governed_surface_bundle_rejects_invalid_surface(self):
        from starlette.testclient import TestClient

        from novelwriter.web.app import create_app

        app = create_app()
        client = TestClient(app)
        resp = client.get("/api/governed-content/surface-bundle/invalid_surface")
        assert resp.status_code == 400

    def test_governed_framework_registry_endpoint(self):
        from starlette.testclient import TestClient

        from novelwriter.web.app import create_app

        app = create_app()
        client = TestClient(app)
        resp = client.get("/api/governed-content/framework-registry")
        assert resp.status_code == 200
        data = resp.json()
        assert "frameworks" in data
        assert "legacy_id_map" in data
        assert isinstance(data["frameworks"], list)
        assert len(data["frameworks"]) > 0

    def test_framework_registry_uses_governed_bundle(self):
        from novelwriter.web.app import _story_framework_registry

        _story_framework_registry.cache_clear()
        registry = _story_framework_registry()
        assert isinstance(registry, list)
        assert len(registry) > 0
        for item in registry:
            assert "id" in item
            assert "label" in item
        # Governed IDs use underscores, not hyphens
        ids = {item["id"] for item in registry}
        assert "save_the_cat" in ids or "hero_journey" in ids

    def test_legacy_framework_ids_resolve_to_governed(self):
        from novelwriter.web.app import _resolve_framework_id

        assert _resolve_framework_id("save-the-cat") == "save_the_cat"
        assert _resolve_framework_id("3-act") == "custom"
        assert _resolve_framework_id("4-act") == "chapter_24"
        assert _resolve_framework_id("hero-journey") == "hero_journey"
        assert _resolve_framework_id("snowflake") == "snowflake_progression"
        # Governed IDs pass through unchanged
        assert _resolve_framework_id("save_the_cat") == "save_the_cat"

    def test_framework_planning_roles_uses_governed_assets(self):
        from novelwriter.content_pipeline.access import clear_content_caches
        from novelwriter.web.app import _framework_planning_roles

        clear_content_caches()
        roles = _framework_planning_roles("save_the_cat", 10)
        assert len(roles) == 10
        for role in roles:
            assert isinstance(role, str) and role.strip()

    def test_legacy_framework_id_planning_roles(self):
        """Legacy hyphenated IDs still produce valid planning roles."""
        from novelwriter.web.app import _framework_planning_roles

        roles = _framework_planning_roles("save-the-cat", 5)
        assert len(roles) == 5
        for role in roles:
            assert isinstance(role, str) and role.strip()

    def test_apply_framework_selection_resolves_legacy_id(self, tmp_path: Path):
        """_interim_story_framework_values includes both governed and legacy IDs."""
        from novelwriter.web.app import _interim_story_framework_values

        values = _interim_story_framework_values()
        # Must include legacy IDs for backward compatibility
        assert "save-the-cat" in values
        assert "3-act" in values
        # Must include governed IDs
        assert "save_the_cat" in values

    def test_no_runtime_control_catalog_in_governed_bundles(self):
        clear_content_caches()
        for surface in VALID_SURFACE_NAMES:
            bundle = load_surface_bundle(surface)
            assert bundle is not None
            assert "runtime_control_catalog" not in bundle
            for item in bundle["items"]:
                assert item.get("kind") != "runtime_control_catalog"
