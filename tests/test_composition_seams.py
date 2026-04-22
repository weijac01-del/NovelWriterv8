from pydantic import ValidationError

from novelwriter.composition.provenance import (
    build_operation_receipt_record,
    build_provenance_block_record,
)
from novelwriter.composition.read_models import (
    compose_chapter_response,
    derive_provenance_record_for_version,
    provenance_summary_response,
)
from novelwriter.composition.stale_state import StaleStateClassifier
from novelwriter.composition.versions import append_chapter_draft_version
from novelwriter.models import (
    ManuscriptProvenanceBlockRecord,
    ManuscriptSegmentReferenceRecord,
)


def test_append_chapter_draft_version_attaches_composition_linkage() -> None:
    payload = {
        "chapter_freshness_state": "fresh",
        "chapter_draft_versions": [],
    }
    updated = append_chapter_draft_version(
        payload=payload,
        packet_id="PACKET-001",
        updated_at="2026-04-21T00:00:00+00:00",
        source="ai_composition",
        note="Composed",
        manuscript_html="<p>Text</p>",
        active_version_id=None,
        composition_metadata={
            "composition_run_id": "CRUN-P-CH-001",
            "composition_snapshot_id": "CSNAP-P-CH-001",
            "operation_receipt_id": "OREC-CRUN-P-CH-001",
            "provenance_block_id": "PBLK-CRUN-P-CH-001-001",
        },
        force_new_version=True,
    )
    version = updated["chapter_draft_versions"][0]
    assert version["source"] == "ai_composition"
    assert version["composition_run_id"] == "CRUN-P-CH-001"
    assert version["operation_receipt_id"] == "OREC-CRUN-P-CH-001"


def test_composition_record_builders_share_stable_contract_shape() -> None:
    receipt = build_operation_receipt_record(
        receipt_id="OREC-1",
        run_id="CRUN-1",
        project_id="PROJ-1",
        chapter_id="CH-1",
        version_id="CDV-1",
        initiated_at="2026-04-21T00:00:00+00:00",
        completed_at="2026-04-21T00:01:00+00:00",
        status="succeeded",
        pack_references={"scene_lexicon_pack_id": "S1"},
        error=None,
    )
    block = build_provenance_block_record(
        block_id="PBLK-1",
        version_id="CDV-1",
        chapter_id="CH-1",
        project_id="PROJ-1",
        receipt_id="OREC-1",
        run_id="CRUN-1",
        snapshot_id="CSNAP-1",
        pack_references={},
        created_at="2026-04-21T00:01:00+00:00",
    )
    response = compose_chapter_response(
        run_id="CRUN-1",
        snapshot_id="CSNAP-1",
        project_id="PROJ-1",
        chapter_id="CH-1",
        packet_id="PKT-1",
        status="succeeded",
        version_id="CDV-1",
        operation_receipt_id="OREC-1",
        initiated_at="2026-04-21T00:00:00+00:00",
        completed_at="2026-04-21T00:01:00+00:00",
        error=None,
        writing_studio_path="/workstation?chapter_id=CH-1",
    )

    assert receipt["document_type"] == "ai_operation_receipt"
    assert block["document_type"] == "manuscript_provenance_block"
    assert response["operation_receipt_id"] == receipt["receipt_id"]
    assert block["operation_receipt_id"] == receipt["receipt_id"]
    assert block["operation_family"] == "chapter_composition"
    assert block["target_version_id"] == "CDV-1"
    assert block["migration_state"] == "not_applicable"
    assert block["conflict_state"] == "none"


def test_segment_aware_provenance_record_serialization_roundtrip() -> None:
    block = build_provenance_block_record(
        block_id="PBLK-SEG-1",
        version_id="CDV-2",
        chapter_id="CH-2",
        project_id="PROJ-2",
        receipt_id="OREC-2",
        run_id="RRUN-2",
        snapshot_id="CSNAP-2",
        pack_references={},
        created_at="2026-04-21T01:01:00+00:00",
        operation_family="chapter_refresh",
        source_version_id="CDV-1",
        source_segment_id="SEG-CH-2-CDV-1-001",
        target_segment_id="SEG-CH-2-CDV-2-001",
        segment={
            "segment_id": "SEG-CH-2-CDV-2-001",
            "chapter_id": "CH-2",
            "version_id": "CDV-2",
            "block_index": 0,
            "start_offset": 0,
            "end_offset": 240,
        },
        ancestry=[
            {
                "source_version_id": "CDV-1",
                "source_segment_id": "SEG-CH-2-CDV-1-001",
                "target_version_id": "CDV-2",
                "target_segment_id": "SEG-CH-2-CDV-2-001",
                "relation": "rewritten",
            }
        ],
        migration_state="migrated",
        conflict_state="resolved",
    )

    record = ManuscriptProvenanceBlockRecord.model_validate(block)
    serialized = record.model_dump(mode="json")
    roundtripped = ManuscriptProvenanceBlockRecord.model_validate(serialized)
    assert roundtripped.operation_family == "chapter_refresh"
    assert roundtripped.segment is not None
    assert roundtripped.segment.segment_id == "SEG-CH-2-CDV-2-001"
    assert len(roundtripped.ancestry) == 1
    assert roundtripped.ancestry[0].relation == "rewritten"
    assert roundtripped.migration_state == "migrated"
    assert roundtripped.conflict_state == "resolved"


def test_legacy_chapter_level_provenance_stays_valid_without_segment_fields() -> None:
    legacy = ManuscriptProvenanceBlockRecord.model_validate(
        {
            "document_type": "manuscript_provenance_block",
            "block_id": "PBLK-LEGACY-1",
            "version_id": "CDV-LEGACY-1",
            "chapter_id": "CH-LEGACY",
            "project_id": "PROJ-LEGACY",
            "authorship_type": "ai_generated",
            "granularity": "chapter",
            "operation_receipt_id": "OREC-LEGACY-1",
            "composition_run_id": "CRUN-LEGACY-1",
            "composition_snapshot_id": "CSNAP-LEGACY-1",
            "pack_references": {},
            "created_at": "2026-04-21T00:00:00+00:00",
            "commit_state": "committed",
        }
    )
    assert legacy.segment is None
    assert legacy.ancestry == []
    assert legacy.source_segment_id is None
    assert legacy.target_segment_id is None


def test_segment_reference_validation_rejects_invalid_offsets() -> None:
    try:
        ManuscriptSegmentReferenceRecord.model_validate(
            {
                "segment_id": "SEG-1",
                "chapter_id": "CH-1",
                "version_id": "CDV-1",
                "block_index": 0,
                "start_offset": 50,
                "end_offset": 10,
            }
        )
    except ValidationError as exc:
        assert "end_offset" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("Expected invalid offsets to fail validation.")


def test_migration_and_conflict_fields_are_validated() -> None:
    valid_block = build_provenance_block_record(
        block_id="PBLK-MIGRATE-1",
        version_id="CDV-4",
        chapter_id="CH-4",
        project_id="PROJ-4",
        receipt_id="OREC-4",
        run_id="RRUN-4",
        snapshot_id="CSNAP-4",
        pack_references={},
        created_at="2026-04-21T00:04:00+00:00",
        migration_state="blocked",
        conflict_state="unresolved",
    )
    parsed = ManuscriptProvenanceBlockRecord.model_validate(valid_block)
    assert parsed.migration_state == "blocked"
    assert parsed.conflict_state == "unresolved"

    invalid_block = {**valid_block, "migration_state": "maybe"}
    try:
        ManuscriptProvenanceBlockRecord.model_validate(invalid_block)
    except ValidationError as exc:
        assert "migration_state" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("Expected invalid migration state to fail validation.")


def test_stale_state_classifier_detects_material_and_advisory_changes() -> None:
    classifier = StaleStateClassifier()
    result = classifier.classify(
        draft_source="ai_composition",
        snapshot={
            "upstream_versions": {
                "blueprint_revision_id": "SPEC-001",
                "predraft:scene_plan": "PLAN-001",
                "pack:voice_pack_id": "VP-001",
            }
        },
        current_upstream_versions={
            "blueprint_revision_id": "SPEC-001",
            "predraft:scene_plan": "PLAN-002",
            "pack:voice_pack_id": "VP-002",
        },
    )
    assert result["state"] == "stale"
    assert {change["impact_level"] for change in result["changes"]} == {"material", "advisory"}


def test_read_model_builders_remain_backwards_compatible_for_chapter_level_fallback() -> None:
    derived = derive_provenance_record_for_version(
        {
            "version_id": "CDV-LEGACY-2",
            "source": "manual_authoring",
            "created_at": "2026-04-21T00:00:00+00:00",
        },
        all_versions=[],
        chapter_id="CH-LEGACY",
        project_id="PROJ-LEGACY",
    )
    summary = provenance_summary_response(
        project_id="PROJ-LEGACY",
        chapter_id="CH-LEGACY",
        packet_id="PKT-LEGACY",
        active_version_id="CDV-LEGACY-2",
        selected_version_id="CDV-LEGACY-2",
        version_source="manual_authoring",
        provenance_granularity="chapter",
        authorship_mix={"ai_generated": 0, "human_authored": 1, "unknown": 0},
        operation_family=None,
        composition_run_id=None,
        composition_snapshot_id=None,
        operation_receipt_id=None,
        provenance_block_id=None,
    )

    assert derived["granularity"] == "chapter"
    assert derived["segment"] is None
    assert derived["ancestry"] == []
    assert summary["provenance_granularity"] == "chapter"
    assert summary["selected_version_id"] == "CDV-LEGACY-2"
