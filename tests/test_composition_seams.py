from novelwriter.composition.provenance import (
    build_operation_receipt_record,
    build_provenance_block_record,
)
from novelwriter.composition.read_models import compose_chapter_response
from novelwriter.composition.stale_state import StaleStateClassifier
from novelwriter.composition.versions import append_chapter_draft_version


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
