import json
from pathlib import Path

from novelwriter.models import SCHEMA_MODEL_REGISTRY, ModeMetadata


def test_schema_examples_validate():
    repo_root = Path(__file__).resolve().parents[1]
    examples_dir = repo_root / "pipeline" / "03_PIPELINE" / "schemas" / "examples"

    for example_path in sorted(examples_dir.glob("*.json")):
        payload = json.loads(example_path.read_text())
        schema_key = example_path.stem
        model = SCHEMA_MODEL_REGISTRY.get(schema_key)
        assert model is not None, f"No model registered for {schema_key}"
        model.model_validate(payload)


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


def test_mode_metadata_accepts_canonical_modes():
    for workflow_mode in ("hybrid", "quick_draft", "heavy_outliner", "discovery", "series"):
        assert ModeMetadata(workflow_mode=workflow_mode).workflow_mode == workflow_mode
