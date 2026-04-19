"""Tests for V2 shared types — envelope, classification, ERC models."""

from __future__ import annotations

import pytest

from novelwriter.imports.v2.types import (
    CONTRACT_VERSION,
    ChapterPacketERC,
    ClassificationState,
    ImportError,
    ImportErrorSeverity,
    PlannedScene,
    PlanningDocumentKind,
    PlanningNotesERC,
    ResultStatus,
    ReviewArtifact,
    SceneCardERC,
    SequenceNotesERC,
    TargetDocument,
    V2Envelope,
    ValidationResult,
)

# ---------------------------------------------------------------------------
# Contract version
# ---------------------------------------------------------------------------


def test_contract_version_value():
    assert CONTRACT_VERSION == "v2.planning_import.v1"


# ---------------------------------------------------------------------------
# PlanningDocumentKind enum
# ---------------------------------------------------------------------------


class TestPlanningDocumentKind:
    def test_all_members(self):
        assert set(PlanningDocumentKind) == {
            PlanningDocumentKind.chapter_packet,
            PlanningDocumentKind.scene_card,
            PlanningDocumentKind.sequence_notes,
            PlanningDocumentKind.planning_notes,
        }

    def test_string_values(self):
        assert PlanningDocumentKind.chapter_packet == "chapter_packet"
        assert PlanningDocumentKind.scene_card == "scene_card"
        assert PlanningDocumentKind.sequence_notes == "sequence_notes"
        assert PlanningDocumentKind.planning_notes == "planning_notes"

    def test_is_str(self):
        for member in PlanningDocumentKind:
            assert isinstance(member, str)


# ---------------------------------------------------------------------------
# ClassificationState enum
# ---------------------------------------------------------------------------


class TestClassificationState:
    def test_all_members(self):
        assert set(ClassificationState) == {
            ClassificationState.acceptable,
            ClassificationState.incomplete,
            ClassificationState.ambiguous,
            ClassificationState.malformed,
        }


# ---------------------------------------------------------------------------
# ResultStatus enum
# ---------------------------------------------------------------------------


class TestResultStatus:
    def test_all_members(self):
        assert set(ResultStatus) == {
            ResultStatus.ok,
            ResultStatus.insufficient_source,
            ResultStatus.conflicted_source,
        }


# ---------------------------------------------------------------------------
# TargetDocument
# ---------------------------------------------------------------------------


class TestTargetDocument:
    def test_valid_construction(self):
        td = TargetDocument(
            kind=PlanningDocumentKind.chapter_packet,
            label="Chapter 1",
            template_asset_id="chapter_packet",
            document_id="cp-001",
        )
        assert td.kind == PlanningDocumentKind.chapter_packet
        assert td.label == "Chapter 1"
        assert td.document_id == "cp-001"

    def test_empty_label_rejected(self):
        with pytest.raises(ValueError):
            TargetDocument(
                kind=PlanningDocumentKind.chapter_packet,
                label="",
                template_asset_id="chapter_packet",
                document_id="cp-001",
            )

    def test_empty_document_id_rejected(self):
        with pytest.raises(ValueError):
            TargetDocument(
                kind=PlanningDocumentKind.chapter_packet,
                label="Chapter 1",
                template_asset_id="chapter_packet",
                document_id="",
            )


# ---------------------------------------------------------------------------
# V2Envelope
# ---------------------------------------------------------------------------


class TestV2Envelope:
    def test_valid_envelope(self):
        env = V2Envelope(
            target_document=TargetDocument(
                kind=PlanningDocumentKind.chapter_packet,
                label="Chapter 1",
                template_asset_id="chapter_packet",
                document_id="cp-001",
            ),
            result_status=ResultStatus.ok,
            fields={"title": "The Arrival"},
        )
        assert env.contract_version == CONTRACT_VERSION
        assert env.target_document.kind == PlanningDocumentKind.chapter_packet
        assert env.fields["title"] == "The Arrival"
        assert env.open_questions == []
        assert env.warnings == []
        assert env.unmapped_source_material == []

    def test_envelope_with_all_optional_lists(self):
        env = V2Envelope(
            target_document=TargetDocument(
                kind=PlanningDocumentKind.scene_card,
                label="Scene 1",
                template_asset_id="scene_card",
                document_id="sc-001",
            ),
            open_questions=["Who is the POV?"],
            warnings=["Partial Blueprint"],
            unmapped_source_material=["Notes about subplot"],
        )
        assert len(env.open_questions) == 1
        assert len(env.warnings) == 1
        assert len(env.unmapped_source_material) == 1


# ---------------------------------------------------------------------------
# ImportError
# ---------------------------------------------------------------------------


class TestImportError:
    def test_construction(self):
        err = ImportError(
            error_code="missing_field",
            message="Field 'title' is missing",
            field_path="title",
            severity=ImportErrorSeverity.error,
        )
        assert err.error_code == "missing_field"
        assert err.field_path == "title"

    def test_default_severity(self):
        err = ImportError(error_code="test", message="test")
        assert err.severity == ImportErrorSeverity.error


# ---------------------------------------------------------------------------
# ValidationResult
# ---------------------------------------------------------------------------


class TestValidationResult:
    def test_default_classification(self):
        vr = ValidationResult()
        assert vr.classification == ClassificationState.malformed
        assert vr.errors == []

    def test_acceptable_result(self):
        vr = ValidationResult(classification=ClassificationState.acceptable)
        assert vr.classification == ClassificationState.acceptable


# ---------------------------------------------------------------------------
# ReviewArtifact
# ---------------------------------------------------------------------------


class TestReviewArtifact:
    def test_construction(self):
        ra = ReviewArtifact(
            target_summary="chapter_packet: Chapter 1",
            result_status="ok",
            parsed_fields={"title": "The Arrival"},
            synthesized_preview="Chapter Job\nIntroduce the world",
            classification=ClassificationState.acceptable,
        )
        assert ra.target_summary == "chapter_packet: Chapter 1"
        assert ra.classification == ClassificationState.acceptable


# ---------------------------------------------------------------------------
# ERC models
# ---------------------------------------------------------------------------


class TestChapterPacketERC:
    def test_minimal(self):
        erc = ChapterPacketERC(
            title="Ch 1",
            chapter_job="Introduce world",
            opening_state="Start",
            closing_state="End",
            goal_conflict_chain="Goal vs obstacle",
            planned_scenes=[PlannedScene(scene_label="Scene 1", pov="Elena")],
        )
        assert erc.title == "Ch 1"
        assert len(erc.planned_scenes) == 1

    def test_defaults(self):
        erc = ChapterPacketERC()
        assert erc.title == ""
        assert erc.planned_scenes == []
        assert erc.continuity_checks == []


class TestSceneCardERC:
    def test_construction(self):
        erc = SceneCardERC(title="Scene 1", pov="Elena", target_words=1500)
        assert erc.target_words == 1500

    def test_defaults(self):
        erc = SceneCardERC()
        assert erc.title == ""
        assert erc.target_words is None


class TestPlanningNotesERC:
    def test_construction(self):
        erc = PlanningNotesERC(note_content="Plan the thing")
        assert erc.note_content == "Plan the thing"


class TestSequenceNotesERC:
    def test_construction(self):
        erc = SequenceNotesERC(sequence_scope="Chapters 1-4")
        assert erc.sequence_scope == "Chapters 1-4"
