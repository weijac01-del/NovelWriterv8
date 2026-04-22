import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from novelwriter.models import (
    SCHEMA_MODEL_REGISTRY,
    ChapterDraft,
    ChapterOutline,
    DraftBundle,
    ExportBundle,
    ModeMetadata,
    PlanningArtifact,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
PIPELINE_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE"
SCHEMAS_DIR = PIPELINE_DIR / "schemas"
EXAMPLES_DIR = SCHEMAS_DIR / "examples"


# ---------------------------------------------------------------------------
# Existing: example-validation (expanded to cover all active examples)
# ---------------------------------------------------------------------------


def test_schema_examples_validate():
    for example_path in sorted(EXAMPLES_DIR.glob("*.json")):
        payload = json.loads(example_path.read_text())
        if isinstance(payload, dict):
            payload = {k: v for k, v in payload.items() if k != "_classification"}
        schema_key = example_path.stem
        model = SCHEMA_MODEL_REGISTRY.get(schema_key)
        assert model is not None, f"No model registered for {schema_key}"
        model.model_validate(payload)


def test_every_registered_model_has_example():
    """Every model in SCHEMA_MODEL_REGISTRY must have a matching example file."""
    for name in SCHEMA_MODEL_REGISTRY:
        example_path = EXAMPLES_DIR / f"{name}.json"
        assert example_path.exists(), f"Missing example for registered model '{name}'"


# ---------------------------------------------------------------------------
# Wave 3 document model registration
# ---------------------------------------------------------------------------


def test_wave3_document_models_are_registered():
    expected_models = {
        "chapter_outline",
        "planning_artifact",
        "chapter_draft",
        "draft_bundle",
        "export_bundle",
        "chapter_packet",
        "revision_log",
        "spec_change_request",
    }

    assert expected_models.issubset(SCHEMA_MODEL_REGISTRY)


# ---------------------------------------------------------------------------
# ModeMetadata: canonical modes and description drift guard
# ---------------------------------------------------------------------------


def test_mode_metadata_accepts_canonical_modes():
    for workflow_mode in ("hybrid", "quick_draft", "heavy_outliner", "discovery", "series"):
        assert ModeMetadata(workflow_mode=workflow_mode).workflow_mode == workflow_mode


def test_mode_metadata_docstring_not_stale():
    """ModeMetadata docstring must not limit modes to only Hybrid and Quick Draft."""
    doc = ModeMetadata.__doc__ or ""
    assert (
        "Hybrid and Quick Draft" not in doc
    ), "ModeMetadata docstring still contains stale 'Hybrid and Quick Draft' wording"


def test_mode_metadata_schema_description_not_stale():
    """Generated schema description for ModeMetadata must reflect the full mode set."""
    schema = ModeMetadata.model_json_schema()
    desc = schema.get("description", "")
    assert "Hybrid and Quick Draft" not in desc


# ---------------------------------------------------------------------------
# StableId enforcement on Wave 3 promoted models (negative tests)
# ---------------------------------------------------------------------------

INVALID_STABLE_IDS = ["lowercase-id", "has spaces", "has_underscore", "", "ch-001"]


@pytest.mark.parametrize("bad_id", INVALID_STABLE_IDS)
def test_chapter_outline_rejects_invalid_chapter_id(bad_id):
    with pytest.raises(ValidationError):
        ChapterOutline(
            chapter_id=bad_id,
            chapter_number=1,
            title="T",
            summary="S",
            pov_character="P",
            word_count_target=1000,
            key_events=["e"],
            emotional_arc="arc",
        )


@pytest.mark.parametrize("bad_id", INVALID_STABLE_IDS)
def test_planning_artifact_rejects_invalid_spec_id(bad_id):
    with pytest.raises(ValidationError):
        PlanningArtifact(
            spec_id=bad_id,
            chapter_outlines=[],
            total_planned_words=0,
            arc_summary="a",
            narrative_beats=[],
        )


@pytest.mark.parametrize("bad_id", INVALID_STABLE_IDS)
def test_chapter_draft_rejects_invalid_chapter_id(bad_id):
    with pytest.raises(ValidationError):
        ChapterDraft(
            chapter_id=bad_id,
            chapter_number=1,
            title="T",
            draft_text="text",
            word_count=10,
        )


@pytest.mark.parametrize("bad_id", INVALID_STABLE_IDS)
def test_draft_bundle_rejects_invalid_spec_id(bad_id):
    with pytest.raises(ValidationError):
        DraftBundle(spec_id=bad_id, chapters=[], total_word_count=0)


@pytest.mark.parametrize("bad_id", INVALID_STABLE_IDS)
def test_export_bundle_rejects_invalid_export_id(bad_id):
    with pytest.raises(ValidationError):
        ExportBundle(
            export_id=bad_id,
            project_title="P",
            exported_at="2026-01-01",
            spec_summary="s",
            chapter_count=1,
            total_word_count=100,
            qa_passed=True,
            qa_summary="ok",
        )


# ---------------------------------------------------------------------------
# StableId pattern present in generated schemas
# ---------------------------------------------------------------------------

_STABLE_ID_FIELDS = {
    "chapter_outline": "chapter_id",
    "planning_artifact": "spec_id",
    "chapter_draft": "chapter_id",
    "draft_bundle": "spec_id",
    "export_bundle": "export_id",
}


@pytest.mark.parametrize("schema_name,field", _STABLE_ID_FIELDS.items())
def test_generated_schema_has_stable_id_pattern(schema_name, field):
    schema_path = SCHEMAS_DIR / f"{schema_name}.schema.json"
    schema = json.loads(schema_path.read_text())
    prop = schema["properties"][field]
    assert "pattern" in prop, f"{schema_name}.{field} missing StableId pattern constraint"


# ---------------------------------------------------------------------------
# Registry / model parity
# ---------------------------------------------------------------------------


def test_registry_entries_match_model_registry():
    """Every SCHEMA_REGISTRY.json entry must map to a model in SCHEMA_MODEL_REGISTRY."""
    registry = json.loads((PIPELINE_DIR / "SCHEMA_REGISTRY.json").read_text())
    registry_names = {e["name"] for e in registry["entries"]}
    model_names = set(SCHEMA_MODEL_REGISTRY.keys())
    assert registry_names == model_names, (
        f"Registry/model mismatch — "
        f"in registry only: {registry_names - model_names}, "
        f"in models only: {model_names - registry_names}"
    )


# ---------------------------------------------------------------------------
# Manifest / registry parity
# ---------------------------------------------------------------------------


def test_manifest_schemas_match_registry():
    """Schema entries in MANIFEST.json must match SCHEMA_REGISTRY.json entries exactly."""
    manifest = json.loads((PIPELINE_DIR / "MANIFEST.json").read_text())
    registry = json.loads((PIPELINE_DIR / "SCHEMA_REGISTRY.json").read_text())

    manifest_schema_stems = {
        Path(e["path"]).stem.replace(".schema", "")
        for e in manifest["entries"]
        if e["type"] == "schema"
    }
    registry_names = {e["name"] for e in registry["entries"]}
    assert manifest_schema_stems == registry_names, (
        f"Manifest/registry schema mismatch — "
        f"manifest only: {manifest_schema_stems - registry_names}, "
        f"registry only: {registry_names - manifest_schema_stems}"
    )


def test_manifest_examples_match_registry():
    """Example entries in MANIFEST.json must match SCHEMA_REGISTRY.json entries exactly."""
    manifest = json.loads((PIPELINE_DIR / "MANIFEST.json").read_text())
    registry = json.loads((PIPELINE_DIR / "SCHEMA_REGISTRY.json").read_text())

    manifest_example_stems = {
        Path(e["path"]).stem for e in manifest["entries"] if e["type"] == "example"
    }
    registry_names = {e["name"] for e in registry["entries"]}
    assert manifest_example_stems == registry_names, (
        f"Manifest/registry example mismatch — "
        f"manifest only: {manifest_example_stems - registry_names}, "
        f"registry only: {registry_names - manifest_example_stems}"
    )


# ---------------------------------------------------------------------------
# No ghost artifacts in active schemas directory
# ---------------------------------------------------------------------------


def test_no_ghost_schemas_in_active_directory():
    """Every .schema.json in the active schemas dir must be in SCHEMA_MODEL_REGISTRY."""
    active_schemas = {p.stem.replace(".schema", "") for p in SCHEMAS_DIR.glob("*.schema.json")}
    model_names = set(SCHEMA_MODEL_REGISTRY.keys())
    ghosts = active_schemas - model_names
    assert not ghosts, f"Ghost schemas in active directory: {ghosts}"


def test_revision_packet_not_in_active_surface():
    """revision_packet must not appear in active registry, manifest, or schemas dir."""
    registry = json.loads((PIPELINE_DIR / "SCHEMA_REGISTRY.json").read_text())
    manifest = json.loads((PIPELINE_DIR / "MANIFEST.json").read_text())

    registry_names = {e["name"] for e in registry["entries"]}
    assert "revision_packet" not in registry_names

    manifest_paths = {e["path"] for e in manifest["entries"]}
    assert "schemas/revision_packet.schema.json" not in manifest_paths

    assert not (SCHEMAS_DIR / "revision_packet.schema.json").exists()
