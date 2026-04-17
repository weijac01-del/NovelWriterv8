"""Comprehensive tests for Phase 5 document-boundary migration.

Covers:
- Child document extraction and migration
- Field ownership tracking
- Schema parity (all 6 child docs in registry/manifest/examples)
- Governance integration (dependency graph registration)
- Edge cases (legacy blueprint, partial migration, already-migrated, etc.)
- Child document API endpoints
- Export/readiness integration
- Revision-execution document settlement (explicit deferral)
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from novelwriter.child_documents import (
    CHILD_DOCUMENT_TYPES,
    FIELD_OWNERSHIP_MAP,
    GOVERNED_NON_CHILD_DOCUMENT_TYPES,
    build_child_linked_refs,
    build_child_summaries,
    extract_child_documents,
    get_field_ownership,
    is_legacy_blueprint,
    upgrade_legacy_blueprint,
)
from novelwriter.models import (
    SCHEMA_MODEL_REGISTRY,
    ChapterOutlineDocument,
    CharacterDocument,
    MarketPositioningDocument,
    NovelSpec,
    RevisionPlanDocument,
    StoryStructureDocument,
    WorldSettingDocument,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
PIPELINE_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE"
SCHEMAS_DIR = PIPELINE_DIR / "schemas"
EXAMPLES_DIR = SCHEMAS_DIR / "examples"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _load_novel_spec_example() -> NovelSpec:
    """Load the canonical novel_spec example as a NovelSpec instance."""
    example = json.loads((EXAMPLES_DIR / "novel_spec.json").read_text())
    # Strip schema-documentation-only annotations before model validation.
    example.pop("_example_context", None)
    return NovelSpec.model_validate(example)


# ---------------------------------------------------------------------------
# 1. Extraction & migration tests
# ---------------------------------------------------------------------------


class TestExtractChildDocuments:
    def test_extracts_all_six_types_from_full_spec(self):
        spec = _load_novel_spec_example()
        children = extract_child_documents(spec)
        # The example spec has all inline fields populated
        for doc_type in CHILD_DOCUMENT_TYPES:
            if doc_type in children:
                assert children[doc_type] is not None

    def test_skips_none_fields(self):
        spec = _load_novel_spec_example()
        # Clear one field
        spec_data = spec.model_dump(mode="python")
        spec_data["commercial_positioning"] = None
        spec2 = NovelSpec.model_validate(spec_data)
        children = extract_child_documents(spec2)
        assert "market_positioning" not in children

    def test_child_metadata_has_valid_id(self):
        spec = _load_novel_spec_example()
        children = extract_child_documents(spec)
        for _doc_type, doc in children.items():
            assert doc.metadata.id is not None
            assert len(doc.metadata.id) > 0

    def test_child_parent_blueprint_id_matches(self):
        spec = _load_novel_spec_example()
        children = extract_child_documents(spec)
        for _doc_type, doc in children.items():
            assert doc.parent_blueprint_id == spec.metadata.id

    def test_child_dependency_points_to_parent(self):
        spec = _load_novel_spec_example()
        children = extract_child_documents(spec)
        for _doc_type, doc in children.items():
            assert len(doc.dependencies) >= 1
            assert doc.dependencies[0].document_id == spec.metadata.id
            assert doc.dependencies[0].relation == "derives_from"


class TestUpgradeLegacyBlueprint:
    def test_upgrade_clears_inline_fields(self):
        spec = _load_novel_spec_example()
        upgraded, children = upgrade_legacy_blueprint(spec)
        if children:
            # Promoted fields should be None
            for doc_type, fields in FIELD_OWNERSHIP_MAP.items():
                if doc_type in children:
                    for field in fields:
                        assert (
                            getattr(upgraded, field) is None
                        ), f"{field} should be None after upgrade"

    def test_upgrade_populates_child_summaries(self):
        spec = _load_novel_spec_example()
        upgraded, children = upgrade_legacy_blueprint(spec)
        if children:
            assert len(upgraded.child_document_summaries) == len(children)

    def test_upgrade_populates_linked_documents(self):
        spec = _load_novel_spec_example()
        upgraded, children = upgrade_legacy_blueprint(spec)
        if children:
            # linked_documents should include the child refs
            child_ids = {doc.metadata.id for doc in children.values()}
            linked_ids = {ref.document_id for ref in upgraded.linked_documents}
            assert child_ids.issubset(linked_ids)

    def test_upgrade_preserves_metadata(self):
        spec = _load_novel_spec_example()
        upgraded, _ = upgrade_legacy_blueprint(spec)
        assert upgraded.metadata.id == spec.metadata.id
        assert upgraded.metadata.type == spec.metadata.type

    def test_upgrade_returns_original_if_no_children(self):
        spec = _load_novel_spec_example()
        # Clear all extractable fields
        spec_data = spec.model_dump(mode="python")
        for fields in FIELD_OWNERSHIP_MAP.values():
            for field in fields:
                spec_data[field] = None
        spec2 = NovelSpec.model_validate(spec_data)
        upgraded, children = upgrade_legacy_blueprint(spec2)
        assert not children
        assert upgraded is spec2


# ---------------------------------------------------------------------------
# 2. Introspection tests
# ---------------------------------------------------------------------------


class TestIntrospection:
    def test_is_legacy_detects_inline_content(self):
        spec = _load_novel_spec_example()
        assert is_legacy_blueprint(spec) is True

    def test_is_legacy_false_after_upgrade(self):
        spec = _load_novel_spec_example()
        upgraded, children = upgrade_legacy_blueprint(spec)
        if children:
            assert is_legacy_blueprint(upgraded) is False

    def test_field_ownership_before_migration(self):
        spec = _load_novel_spec_example()
        ownership = get_field_ownership(spec)
        # Before migration, all present fields should be blueprint_inline
        for doc_type in CHILD_DOCUMENT_TYPES:
            assert ownership[doc_type] in ("blueprint_inline", "not_present")

    def test_field_ownership_after_migration(self):
        spec = _load_novel_spec_example()
        upgraded, children = upgrade_legacy_blueprint(spec)
        if children:
            ownership = get_field_ownership(upgraded)
            for doc_type in children:
                assert ownership[doc_type] == "child_document"


# ---------------------------------------------------------------------------
# 3. Summary & reference builders
# ---------------------------------------------------------------------------


class TestSummaryBuilders:
    def test_build_child_summaries(self):
        spec = _load_novel_spec_example()
        children = extract_child_documents(spec)
        summaries = build_child_summaries(children)
        assert len(summaries) == len(children)
        for s in summaries:
            assert s.document_type in CHILD_DOCUMENT_TYPES
            assert s.freshness_state == "fresh"

    def test_build_child_linked_refs(self):
        spec = _load_novel_spec_example()
        children = extract_child_documents(spec)
        refs = build_child_linked_refs(children)
        assert len(refs) == len(children)
        for r in refs:
            assert r.governing_relationship == "governing_child"


# ---------------------------------------------------------------------------
# 4. Schema parity tests
# ---------------------------------------------------------------------------


class TestSchemaParity:
    """Verify all 6 child document types have full schema authority chain."""

    @pytest.mark.parametrize("doc_type", list(CHILD_DOCUMENT_TYPES))
    def test_model_registered(self, doc_type):
        assert doc_type in SCHEMA_MODEL_REGISTRY

    @pytest.mark.parametrize("doc_type", list(CHILD_DOCUMENT_TYPES))
    def test_schema_file_exists(self, doc_type):
        schema_path = SCHEMAS_DIR / f"{doc_type}.schema.json"
        assert schema_path.exists(), f"Missing schema file for {doc_type}"

    @pytest.mark.parametrize("doc_type", list(CHILD_DOCUMENT_TYPES))
    def test_example_file_exists(self, doc_type):
        example_path = EXAMPLES_DIR / f"{doc_type}.json"
        assert example_path.exists(), f"Missing example file for {doc_type}"

    @pytest.mark.parametrize("doc_type", list(CHILD_DOCUMENT_TYPES))
    def test_example_validates_against_model(self, doc_type):
        example = json.loads((EXAMPLES_DIR / f"{doc_type}.json").read_text())
        example.pop("_example_context", None)
        model = SCHEMA_MODEL_REGISTRY[doc_type]
        model.model_validate(example)

    def test_registry_includes_all_child_types(self):
        registry = json.loads((PIPELINE_DIR / "SCHEMA_REGISTRY.json").read_text())
        registry_names = {e["name"] for e in registry["entries"]}
        for doc_type in CHILD_DOCUMENT_TYPES:
            assert doc_type in registry_names

    def test_manifest_includes_all_child_schemas(self):
        manifest = json.loads((PIPELINE_DIR / "MANIFEST.json").read_text())
        schema_stems = {
            Path(e["path"]).stem.replace(".schema", "")
            for e in manifest["entries"]
            if e["type"] == "schema"
        }
        for doc_type in CHILD_DOCUMENT_TYPES:
            assert doc_type in schema_stems

    def test_manifest_includes_all_child_examples(self):
        manifest = json.loads((PIPELINE_DIR / "MANIFEST.json").read_text())
        example_stems = {
            Path(e["path"]).stem for e in manifest["entries"] if e["type"] == "example"
        }
        for doc_type in CHILD_DOCUMENT_TYPES:
            assert doc_type in example_stems


# ---------------------------------------------------------------------------
# 5. Field ownership map completeness
# ---------------------------------------------------------------------------


class TestFieldOwnershipMap:
    def test_all_child_types_have_ownership_entry(self):
        for doc_type in CHILD_DOCUMENT_TYPES:
            assert doc_type in FIELD_OWNERSHIP_MAP

    def test_ownership_fields_exist_on_novel_spec(self):
        for doc_type, fields in FIELD_OWNERSHIP_MAP.items():
            for field in fields:
                assert (
                    field in NovelSpec.model_fields
                ), f"NovelSpec missing field '{field}' from FIELD_OWNERSHIP_MAP[{doc_type}]"


# ---------------------------------------------------------------------------
# 6. Child document API tests
# ---------------------------------------------------------------------------


class TestChildDocumentAPI:
    @pytest.fixture()
    def client(self, tmp_path):
        from starlette.testclient import TestClient

        from novelwriter.web.app import create_app

        app = create_app()
        return TestClient(app)

    def test_list_types(self, client):
        resp = client.get("/api/child-documents/types")
        assert resp.status_code == 200
        data = resp.json()
        assert set(data["types"]) == set(CHILD_DOCUMENT_TYPES)
        assert set(data["governed_non_child_types"]) == set(GOVERNED_NON_CHILD_DOCUMENT_TYPES)

    def test_get_labels(self, client):
        resp = client.get("/api/child-documents/labels")
        assert resp.status_code == 200
        data = resp.json()
        assert "labels" in data
        assert "descriptions" in data
        for doc_type in CHILD_DOCUMENT_TYPES:
            assert doc_type in data["labels"]
            assert doc_type in data["descriptions"]

    def test_list_empty_project(self, client):
        resp = client.get("/api/child-documents/PROJ-EMPTY")
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_get_missing_child_document(self, client):
        resp = client.get("/api/child-documents/PROJ-EMPTY/market_positioning")
        assert resp.status_code == 404

    def test_invalid_document_type(self, client):
        resp = client.get("/api/child-documents/PROJ-EMPTY/nonexistent_type")
        assert resp.status_code == 400


    def test_revision_pass_brief_rejected_by_child_document_routes(self, client):
        resp = client.get("/api/child-documents/PROJ-EMPTY/revision_pass_brief")
        assert resp.status_code == 400


    def test_save_child_document_rejects_incomplete_envelope(self, client):
        # Mirrors the stale frontend payload shape that omitted required metadata
        # fields (id/created/updated/summary) and triggered live 422 failures.
        resp = client.put(
            "/api/child-documents/PROJ-001/story_structure",
            json={
                "metadata": {"type": "story_structure", "status": "draft", "version": "v0.1"},
                "parent_blueprint_id": "SPEC-001",
                "governance": {
                    "lifecycle_state": "draft",
                    "review_state": "unreviewed",
                    "governing_state": "non_governing",
                    "freshness_state": "stale",
                    "readiness_state": "not_checked",
                    "reconcile_state": "required",
                    "export_state": "not_ready",
                },
                "dependencies": [],
                "beat_model": "",
                "framework_id": None,
                "framework_notes": None,
                "act_summaries": [],
                "midpoint_turn": "",
                "climax_design": "",
                "theme_statement": "",
                "twist_budget": 0,
            },
        )
        assert resp.status_code == 422

    def test_save_and_retrieve_child_document(self, client):
        example = json.loads((EXAMPLES_DIR / "market_positioning.json").read_text())
        resp = client.put(
            "/api/child-documents/PROJ-001/market_positioning",
            json=example,
        )
        assert resp.status_code == 200
        assert resp.json()["document_type"] == "market_positioning"

        resp2 = client.get("/api/child-documents/PROJ-001/market_positioning")
        assert resp2.status_code == 200
        assert resp2.json()["document"]["genre"] == example["genre"]

    def test_save_accepts_envelope_wrapped_document_payload(self, client):
        example = json.loads((EXAMPLES_DIR / "story_structure.json").read_text())
        resp = client.put(
            "/api/child-documents/PROJ-ENVELOPE/story_structure",
            json={"document": example},
        )
        assert resp.status_code == 200
        assert resp.json()["document"]["metadata"]["id"] == example["metadata"]["id"]

    @pytest.mark.parametrize("doc_type", list(CHILD_DOCUMENT_TYPES))
    def test_save_and_retrieve_all_canonical_child_document_examples(self, client, doc_type):
        example = json.loads((EXAMPLES_DIR / f"{doc_type}.json").read_text())

        save_resp = client.put(
            f"/api/child-documents/PROJ-API/{doc_type}",
            json=example,
        )
        assert save_resp.status_code == 200
        assert save_resp.json()["document_type"] == doc_type

        get_resp = client.get(f"/api/child-documents/PROJ-API/{doc_type}")
        assert get_resp.status_code == 200
        assert get_resp.json()["document"]["metadata"]["type"] == doc_type
        assert get_resp.json()["document"]["metadata"]["id"] == example["metadata"]["id"]

    @pytest.mark.parametrize(
        ("doc_type", "field_path", "updated_value"),
        [
            (
                "market_positioning",
                ("promise_statement",),
                "A hidden city wakes to resist occupation.",
            ),
            ("story_structure", ("theme_statement",), "Truth costs safety."),
            ("character_document", ("characters", 0, "name"), "Mara"),
            ("world_setting", ("setting_overview",), "A floating city above a drowned coast."),
            ("chapter_outline_document", ("pov_plan",), "Dual POV escalation"),
            (
                "revision_plan",
                ("non_regression_constraints",),
                ["Preserve the archive heist reveal."],
            ),
        ],
    )
    def test_updates_preserve_real_content_fields(
        self, client, doc_type, field_path, updated_value
    ):
        example = json.loads((EXAMPLES_DIR / f"{doc_type}.json").read_text())

        target = example
        for key in field_path[:-1]:
            target = target[key]
        target[field_path[-1]] = updated_value

        save_resp = client.put(f"/api/child-documents/PROJ-UPDATES/{doc_type}", json=example)
        assert save_resp.status_code == 200

        get_resp = client.get(f"/api/child-documents/PROJ-UPDATES/{doc_type}")
        assert get_resp.status_code == 200

        stored = get_resp.json()["document"]
        actual = stored
        for key in field_path:
            actual = actual[key]
        assert actual == updated_value

    def test_migrate_endpoint(self, client):
        spec_example = json.loads((EXAMPLES_DIR / "novel_spec.json").read_text())
        resp = client.post(
            "/api/child-documents/PROJ-MIG/migrate",
            json={"project_id": "PROJ-MIG", "blueprint": spec_example},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["migrated"] is True
        assert len(data["child_document_types"]) > 0

    def test_field_ownership_endpoint(self, client):
        resp = client.get("/api/child-documents/PROJ-UNKNOWN/field-ownership")
        assert resp.status_code == 200

    def test_export_readiness_endpoint(self, client):
        resp = client.get("/api/child-documents/PROJ-EMPTY/export-readiness")
        assert resp.status_code == 200
        data = resp.json()
        assert data["ready"] is True


# ---------------------------------------------------------------------------
# 7. Governance integration tests
# ---------------------------------------------------------------------------


class TestGovernanceIntegration:
    @pytest.fixture()
    def client(self, tmp_path):
        from starlette.testclient import TestClient

        from novelwriter.web.app import create_app

        app = create_app()
        return TestClient(app)

    def test_register_governance_with_children(self, client):
        # First migrate a blueprint to create child documents
        spec_example = json.loads((EXAMPLES_DIR / "novel_spec.json").read_text())
        client.post(
            "/api/child-documents/PROJ-GOV/migrate",
            json={"project_id": "PROJ-GOV", "blueprint": spec_example},
        )

        # Then register governance edges
        resp = client.post(
            "/api/child-documents/PROJ-GOV/register-governance",
            json={"project_id": "PROJ-GOV", "blueprint_id": "SPEC-000001"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["edges_registered"] > 0
        assert len(data["child_types"]) > 0

    def test_register_governance_empty_project(self, client):
        resp = client.post(
            "/api/child-documents/PROJ-EMPTY-GOV/register-governance",
            json={"project_id": "PROJ-EMPTY-GOV", "blueprint_id": "SPEC-NONE"},
        )
        assert resp.status_code == 200
        assert resp.json()["edges_registered"] == 0

    def test_governance_edges_appear_in_dependency_list(self, client):
        spec_example = json.loads((EXAMPLES_DIR / "novel_spec.json").read_text())
        client.post(
            "/api/child-documents/PROJ-GOV2/migrate",
            json={"project_id": "PROJ-GOV2", "blueprint": spec_example},
        )
        client.post(
            "/api/child-documents/PROJ-GOV2/register-governance",
            json={"project_id": "PROJ-GOV2", "blueprint_id": "SPEC-000001"},
        )

        # Query governance dependencies
        resp = client.get("/api/governance/PROJ-GOV2/dependencies")
        assert resp.status_code == 200
        edges = resp.json()
        assert len(edges) > 0
        # All edges should have source = Blueprint
        for edge in edges:
            assert edge["source_document_id"] == "SPEC-000001"
            assert edge["relation"] == "governs"


# ---------------------------------------------------------------------------
# 8. Edge case tests
# ---------------------------------------------------------------------------


class TestEdgeCases:
    def test_double_migration_is_idempotent(self):
        spec = _load_novel_spec_example()
        upgraded, children1 = upgrade_legacy_blueprint(spec)
        if children1:
            upgraded2, children2 = upgrade_legacy_blueprint(upgraded)
            assert not children2  # Already migrated, nothing to extract
            assert upgraded2 is upgraded

    def test_partial_inline_content(self):
        """Only some inline fields populated → only those extracted."""
        spec = _load_novel_spec_example()
        spec_data = spec.model_dump(mode="python")
        spec_data["commercial_positioning"] = None
        spec_data["story_architecture"] = None
        spec2 = NovelSpec.model_validate(spec_data)
        children = extract_child_documents(spec2)
        assert "market_positioning" not in children
        assert "story_structure" not in children
        # Others should still be extractable if they were populated

    def test_child_document_model_validates_example(self):
        """Every child document model can validate its own example."""
        models = {
            "market_positioning": MarketPositioningDocument,
            "story_structure": StoryStructureDocument,
            "character_document": CharacterDocument,
            "world_setting": WorldSettingDocument,
            "chapter_outline_document": ChapterOutlineDocument,
            "revision_plan": RevisionPlanDocument,
        }
        for name, model in models.items():
            example = json.loads((EXAMPLES_DIR / f"{name}.json").read_text())
            example.pop("_example_context", None)
            instance = model.model_validate(example)
            assert instance.metadata.type == name
            assert instance.parent_blueprint_id is not None


# ---------------------------------------------------------------------------
# 9. Revision-execution document settlement
# ---------------------------------------------------------------------------


class TestRevisionExecutionSettlement:
    """Canonical rule: revision_pass_brief is governed but not a Blueprint child document.

    The revision_plan child document is extracted from the Blueprint.
    revision_pass_brief is a first-class governed standalone document that
    derives from revision work and remains outside child-document migration
    and child-document CRUD routes by design.
    """

    def test_revision_plan_is_first_class(self):
        assert "revision_plan" in SCHEMA_MODEL_REGISTRY
        assert (EXAMPLES_DIR / "revision_plan.json").exists()
        assert "revision_plan" in CHILD_DOCUMENT_TYPES

    def test_revision_pass_brief_is_first_class(self):
        """revision_pass_brief is a real governed document per ADR_0002 §9."""
        assert "revision_pass_brief" in SCHEMA_MODEL_REGISTRY
        assert (EXAMPLES_DIR / "revision_pass_brief.json").exists()

    def test_revision_pass_brief_not_child_document(self):
        """revision_pass_brief is intentionally excluded from child-doc registries."""
        assert "revision_pass_brief" in GOVERNED_NON_CHILD_DOCUMENT_TYPES
        assert "revision_pass_brief" not in CHILD_DOCUMENT_TYPES

    def test_revision_execution_still_deferred(self):
        """revision_execution artifacts remain explicitly deferred."""
        assert "revision_execution" not in CHILD_DOCUMENT_TYPES
        assert "revision_execution" not in SCHEMA_MODEL_REGISTRY
        assert not (EXAMPLES_DIR / "revision_execution.json").exists()


class TestLegacyBlueprintMigrationCoverage:
    """Regression guard for partial migration detection across ownership-map fields."""

    def test_detects_revision_posture_inline(self):
        example_path = EXAMPLES_DIR / "novel_spec.json"
        spec_data = json.loads(example_path.read_text(encoding="utf-8"))
        spec_data.pop("_example_context", None)

        for fields in FIELD_OWNERSHIP_MAP.values():
            for field_name in fields:
                if field_name != "revision_posture":
                    spec_data[field_name] = None

        spec_data["revision_posture"] = {
            "priorities": [],
            "non_regression_constraints": ["keep consistency"],
        }

        spec = NovelSpec.model_validate(spec_data)
        assert is_legacy_blueprint(spec) is True

    def test_fully_migrated_returns_false(self):
        example_path = EXAMPLES_DIR / "novel_spec.json"
        spec_data = json.loads(example_path.read_text(encoding="utf-8"))
        spec_data.pop("_example_context", None)

        for fields in FIELD_OWNERSHIP_MAP.values():
            for field_name in fields:
                spec_data[field_name] = None

        spec = NovelSpec.model_validate(spec_data)
        assert is_legacy_blueprint(spec) is False

    def test_covers_all_ownership_map_fields(self):
        from pydantic import ValidationError

        base_data = json.loads((EXAMPLES_DIR / "novel_spec.json").read_text(encoding="utf-8"))
        base_data.pop("_example_context", None)
        all_fields = [field for fields in FIELD_OWNERSHIP_MAP.values() for field in fields]

        # Capture the real example values before nulling out all legacy fields.
        original_values = {field: base_data[field] for field in all_fields}

        for field in all_fields:
            base_data[field] = None

        skipped: set[str] = set()
        for field_name in all_fields:
            spec_data = dict(base_data)
            # Restore the real example value (valid typed payload) rather than a synthetic dict.
            spec_data[field_name] = original_values[field_name]
            try:
                spec = NovelSpec.model_validate(spec_data)
                assert is_legacy_blueprint(spec) is True, (
                    f"is_legacy_blueprint returned False even though {field_name!r} is populated"
                )
            except ValidationError:
                # Field rejected the example value — schema may have changed; record for diagnosis.
                skipped.add(field_name)

        assert skipped == set(), (
            f"Fields skipped due to ValidationError with their example values — "
            f"schema may have changed; update the example or this test: {skipped!r}"
        )
