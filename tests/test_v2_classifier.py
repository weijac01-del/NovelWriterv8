"""Tests for V2 classifier — four-state classification engine."""

from __future__ import annotations

from novelwriter.imports.v2.classifier import classify_result
from novelwriter.imports.v2.types import (
    ClassificationState,
    PlanningDocumentKind,
    ResultStatus,
    TargetDocument,
    V2Envelope,
)


def _make_envelope(
    kind: str = "chapter_packet",
    result_status: str = "ok",
    fields: dict | None = None,
    **kwargs,
) -> V2Envelope:
    return V2Envelope(
        target_document=TargetDocument(
            kind=PlanningDocumentKind(kind),
            label="Test Document",
            template_asset_id=kind,
            document_id="test-001",
        ),
        result_status=ResultStatus(result_status),
        fields=fields or {},
        **kwargs,
    )


class TestKindMatching:
    def test_kind_mismatch_is_ambiguous(self):
        env = _make_envelope(kind="scene_card")
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert result.classification == ClassificationState.ambiguous
        assert any("kind" in e.message.lower() for e in result.errors)

    def test_kind_match_passes(self):
        env = _make_envelope(
            kind="chapter_packet",
            fields={
                "title": "Ch 1",
                "chapter_job": "Introduce the protagonist and ordinary world",
                "opening_state": "Start",
                "closing_state": "End",
                "planned_scenes": [{"scene_label": "S1"}],
                "goal_conflict_chain": "Goal vs obstacle driving the chapter forward",
            },
        )
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert result.classification == ClassificationState.acceptable


class TestChapterPacketClassification:
    def test_all_required_fields_present_is_acceptable(self):
        env = _make_envelope(
            fields={
                "title": "The Arrival",
                "chapter_job": "Introduce the protagonist and the ordinary world",
                "opening_state": "Elena arrives at Maraven",
                "closing_state": "Elena discovers the laboratory",
                "planned_scenes": [{"scene_label": "Bus Ride"}],
                "goal_conflict_chain": "Elena wants to leave but the mystery pulls her in",
            },
        )
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert result.classification == ClassificationState.acceptable

    def test_missing_required_fields_is_incomplete(self):
        env = _make_envelope(fields={"title": "The Arrival"})
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert result.classification == ClassificationState.incomplete
        assert len(result.errors) > 0

    def test_empty_planned_scenes_is_incomplete(self):
        env = _make_envelope(
            fields={
                "title": "Ch 1",
                "chapter_job": "Introduce the protagonist and ordinary world",
                "opening_state": "Start",
                "closing_state": "End",
                "planned_scenes": [],
                "goal_conflict_chain": "Goal vs obstacle driving the chapter forward",
            },
        )
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert result.classification == ClassificationState.incomplete

    def test_insufficient_source_is_incomplete(self):
        env = _make_envelope(
            result_status="insufficient_source",
            fields={
                "title": "Ch 1",
                "chapter_job": "Introduce the protagonist and ordinary world",
                "opening_state": "Start",
                "closing_state": "End",
                "planned_scenes": [{"scene_label": "S1"}],
                "goal_conflict_chain": "Goal vs obstacle driving the chapter forward",
            },
        )
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert result.classification == ClassificationState.incomplete

    def test_conflicted_source_is_ambiguous(self):
        env = _make_envelope(
            result_status="conflicted_source",
            fields={
                "title": "Ch 1",
                "chapter_job": "Introduce the protagonist and ordinary world",
                "opening_state": "Start",
                "closing_state": "End",
                "planned_scenes": [{"scene_label": "S1"}],
                "goal_conflict_chain": "Goal vs obstacle driving the chapter forward",
            },
        )
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert result.classification == ClassificationState.ambiguous


class TestWarningsAndQuestions:
    def test_envelope_warnings_propagated(self):
        env = _make_envelope(
            fields={
                "title": "Ch 1",
                "chapter_job": "Introduce the protagonist and ordinary world",
                "opening_state": "Start",
                "closing_state": "End",
                "planned_scenes": [{"scene_label": "S1"}],
                "goal_conflict_chain": "Goal vs obstacle driving the chapter forward",
            },
            warnings=["Partial Blueprint context"],
        )
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert "Partial Blueprint context" in result.warnings

    def test_envelope_open_questions_propagated(self):
        env = _make_envelope(
            fields={
                "title": "Ch 1",
                "chapter_job": "Introduce the protagonist and ordinary world",
                "opening_state": "Start",
                "closing_state": "End",
                "planned_scenes": [{"scene_label": "S1"}],
                "goal_conflict_chain": "Goal vs obstacle driving the chapter forward",
            },
            open_questions=["Which POV for scene 2?"],
        )
        result = classify_result(env, PlanningDocumentKind.chapter_packet)
        assert "Which POV for scene 2?" in result.open_questions


class TestSceneCardClassification:
    def test_minimal_scene_card_is_acceptable(self):
        env = _make_envelope(
            kind="scene_card",
            fields={"title": "The Bus Ride"},
        )
        result = classify_result(env, PlanningDocumentKind.scene_card)
        assert result.classification == ClassificationState.acceptable

    def test_empty_title_is_incomplete(self):
        env = _make_envelope(kind="scene_card", fields={"title": ""})
        result = classify_result(env, PlanningDocumentKind.scene_card)
        assert result.classification == ClassificationState.incomplete


class TestPlanningNotesClassification:
    def test_valid_note_is_acceptable(self):
        env = _make_envelope(
            kind="planning_notes",
            fields={"note_content": "Elena's motivation needs clarification"},
        )
        result = classify_result(env, PlanningDocumentKind.planning_notes)
        assert result.classification == ClassificationState.acceptable


class TestSequenceNotesClassification:
    def test_valid_sequence_is_acceptable(self):
        env = _make_envelope(
            kind="sequence_notes",
            fields={"sequence_scope": "Chapters 1-4 arrival arc"},
        )
        result = classify_result(env, PlanningDocumentKind.sequence_notes)
        assert result.classification == ClassificationState.acceptable
