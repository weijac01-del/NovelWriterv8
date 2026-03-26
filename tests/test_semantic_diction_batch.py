import gzip
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BATCH_ROOT = (
    REPO_ROOT / "Source Material" / "Working" / "agent_3_semantic_diction_supplemental_batch"
)
RAW_INPUTS = BATCH_ROOT / "raw_inputs"
RAW_DATA = REPO_ROOT / "Source Material" / "Raw Data"
MANIFEST_PATH = BATCH_ROOT / "manifests" / "batch_manifest.json"
REGISTRY_PATH = BATCH_ROOT / "manifests" / "source_registry.json"
PRODUCTION_MANIFEST_PATH = BATCH_ROOT / "manifests" / "production_manifest.json"

BUNDLE_REQUIRED_FIELDS = {
    "bundle_id",
    "bundle_version",
    "target_pack_family",
    "bundle_kind",
    "production_status",
    "allowed_downstream_use",
    "requires_human_review",
    "source_modes",
    "evidence_tables",
    "text_handling_policy",
    "downstream_use_notes",
    "risk_flags",
}

RAW_REQUIRED_FIELDS = {
    "source_id",
    "source_name",
    "source_url",
    "source_surface",
    "source_split",
    "source_config",
    "source_file_path",
    "license_status",
    "provenance_posture",
    "allowed_downstream_use",
    "source_mode",
    "record_type",
    "record_id",
    "raw_payload",
    "text_handling_policy",
    "notes",
}

EVIDENCE_REQUIRED_FIELDS = {
    "source_id",
    "source_name",
    "source_url",
    "source_mode",
    "allowed_downstream_use",
    "record_type",
    "record_id",
    "target_pack_family",
    "target_pack_id_candidate",
    "target_field",
    "evidence_role",
    "extraction_confidence",
    "aggregation_method",
    "support_count",
    "requires_human_review",
    "candidate_payload",
    "notes",
}


def _load_json(path: Path):
    return json.loads(path.read_text())


def _read_first_jsonl_gz(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return json.loads(handle.readline())


def _read_jsonl_gz_records(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def test_semantic_batch_copies_are_isolated_and_complete():
    manifest = _load_json(MANIFEST_PATH)
    registry = _load_json(REGISTRY_PATH)

    copied_files = sorted(path.name for path in RAW_INPUTS.iterdir() if path.is_file())
    registry_files = sorted(Path(entry["source_file_path"]).name for entry in registry["sources"])

    assert copied_files
    assert copied_files == registry_files
    assert len(manifest["sources_handled"]) == len(copied_files)

    for filename in copied_files[:10] + copied_files[-10:]:
        copied = RAW_INPUTS / filename
        original = RAW_DATA / filename
        assert copied.exists()
        assert original.exists()
        assert copied.read_bytes() == original.read_bytes()


def test_semantic_batch_outputs_have_required_schema_fields():
    manifest = _load_json(MANIFEST_PATH)

    for details in manifest["outputs_created"]["raw_normalized"].values():
        sample = _read_first_jsonl_gz(BATCH_ROOT / details["path"])
        assert RAW_REQUIRED_FIELDS <= set(sample)

    for details in manifest["outputs_created"]["evidence_candidates"].values():
        sample = _read_first_jsonl_gz(BATCH_ROOT / details["path"])
        assert EVIDENCE_REQUIRED_FIELDS <= set(sample)


def test_semantic_batch_supplemental_outputs_stay_abstracted():
    scene_candidate = _read_first_jsonl_gz(
        BATCH_ROOT / "outputs" / "evidence_candidates" / "scene_database_candidate.jsonl.gz"
    )
    voice_candidate = _read_first_jsonl_gz(
        BATCH_ROOT / "outputs" / "evidence_candidates" / "voice_pattern_candidate.jsonl.gz"
    )
    graph_bundle = _load_json(
        BATCH_ROOT / "outputs" / "synthesis_bundles" / "narrative_graph_precursor_bundle.json"
    )

    assert scene_candidate["allowed_downstream_use"] == "abstraction_only"
    assert scene_candidate["requires_human_review"] is True
    assert all(
        "SPEAKER_" in motif for motif in scene_candidate["candidate_payload"]["interaction_motifs"]
    )

    assert voice_candidate["allowed_downstream_use"] == "abstraction_only"
    assert voice_candidate["requires_human_review"] is True

    motifs = [entry["motif"] for entry in graph_bundle["interaction_motifs"]]
    assert any(motif.startswith("Person1->") for motif in motifs)
    assert any(motif.startswith("SPEAKER_1->") for motif in motifs)


def test_semantic_batch_production_manifest_separates_canonical_and_gated_outputs():
    production_manifest = _load_json(PRODUCTION_MANIFEST_PATH)

    assert production_manifest["canonical_output_layer_root"] == "outputs/production_ready"
    assert production_manifest["gated_output_layer_root"] == "outputs/gated"
    assert production_manifest["canonical_outputs"]
    assert production_manifest["gated_outputs"]

    excluded_paths = {
        entry["path"]
        for entry in production_manifest["intentionally_excluded_from_direct_downstream"]
    }
    assert {
        "raw_inputs",
        "outputs/raw_normalized",
        "outputs/evidence_candidates",
        "outputs/synthesis_bundles",
    } <= excluded_paths

    for output in production_manifest["canonical_outputs"]:
        path = BATCH_ROOT / output["path"]
        assert path.exists()
        if output["output_kind"] == "evidence_candidate":
            records = _read_jsonl_gz_records(path)
            assert records
            assert all(
                record["allowed_downstream_use"] == "direct_structured_ingestion"
                for record in records
            )
            assert all(record["requires_human_review"] is False for record in records)
        else:
            bundle = _load_json(path)
            assert bundle["allowed_downstream_use"] == "direct_structured_ingestion"
            assert bundle["requires_human_review"] is False

    for output in production_manifest["gated_outputs"]:
        path = BATCH_ROOT / output["path"]
        assert path.exists()
        if output["output_kind"] == "evidence_candidate":
            records = _read_jsonl_gz_records(path)
            assert records
            assert all(
                record["allowed_downstream_use"] != "direct_structured_ingestion"
                or record["requires_human_review"] is True
                for record in records
            )
        else:
            bundle = _load_json(path)
            assert (
                bundle["allowed_downstream_use"] != "direct_structured_ingestion"
                or bundle["requires_human_review"] is True
            )


def test_semantic_batch_production_bundles_carry_downstream_metadata():
    production_manifest = _load_json(PRODUCTION_MANIFEST_PATH)
    bundle_outputs = [
        output
        for output in (
            production_manifest["canonical_outputs"]
            + production_manifest["gated_outputs"]
        )
        if output["output_kind"] == "synthesis_bundle"
    ]

    assert bundle_outputs
    for output in bundle_outputs:
        bundle = _load_json(BATCH_ROOT / output["path"])
        assert BUNDLE_REQUIRED_FIELDS <= set(bundle)
        assert bundle["production_status"] == output["classification"]
        assert bundle["source_modes"]
        assert bundle["evidence_tables"]
