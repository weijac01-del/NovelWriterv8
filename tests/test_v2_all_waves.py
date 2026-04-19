"""Tests for V2 Scene Card, Planning Notes, and Sequence Notes mappers."""

from __future__ import annotations

from pathlib import Path

from novelwriter.imports.v2.ingestion import ingest_file
from novelwriter.imports.v2.mappers.planning_notes import (
    check_planning_notes_semantics,
    map_planning_notes,
)
from novelwriter.imports.v2.mappers.planning_notes import (
    synthesize_notes as synthesize_planning_notes_body,
)
from novelwriter.imports.v2.mappers.scene_card import (
    check_scene_card_semantics,
    map_scene_card,
)
from novelwriter.imports.v2.mappers.scene_card import (
    synthesize_notes as synthesize_scene_notes,
)
from novelwriter.imports.v2.mappers.sequence_notes import (
    check_sequence_notes_semantics,
    map_sequence_notes,
)
from novelwriter.imports.v2.mappers.sequence_notes import (
    synthesize_notes as synthesize_sequence_notes_body,
)
from novelwriter.imports.v2.types import (
    ClassificationState,
    PlanningDocumentKind,
    PlanningNotesERC,
    SceneCardERC,
    SequenceNotesERC,
)

FIXTURES_ROOT = (
    Path(__file__).resolve().parents[1] / "workstreams" / "import_system" / "fixtures" / "v2"
)


def _load_fixture(kind: str, name: str) -> bytes:
    return (FIXTURES_ROOT / kind / name).read_bytes()


# ============================================================================
# Scene Card
# ============================================================================


class TestSceneCardMapper:
    def test_map_all_scalar_fields(self):
        fields = {
            "title": "The Bus Ride",
            "pov": "Elena",
            "structure_role": "Opening",
            "target_words": 1500,
            "scene_identity": "Arrival scene",
            "pressure_conflict": "Internal resistance",
        }
        result = map_scene_card(fields)
        assert result["title"] == "The Bus Ride"
        assert result["pov"] == "Elena"
        assert result["structure_role"] == "Opening"
        assert result["target_words"] == 1500
        assert "Scene Identity" in result["notes"]

    def test_map_uncertain_scalars_preserved_empty(self):
        fields = {"title": "Scene", "pov": "", "target_words": None}
        result = map_scene_card(fields)
        assert result["pov"] == ""
        assert result["target_words"] is None

    def test_target_words_string_coercion(self):
        fields = {"title": "Scene", "target_words": "2000"}
        result = map_scene_card(fields)
        assert result["target_words"] == 2000

    def test_target_words_invalid_string(self):
        fields = {"title": "Scene", "target_words": "lots"}
        result = map_scene_card(fields)
        assert result["target_words"] is None


class TestSceneCardNotesSynthesis:
    def test_rich_synthesis(self):
        erc = SceneCardERC(
            scene_identity="The arrival",
            pressure_conflict="Grief vs curiosity",
            turn_reveal="Lighthouse pull",
            continuity_handoff="Steps off bus",
            scene_mode_cues="Contemplative",
            sensory_subtext_cues="Salt air, engine noise",
        )
        notes = synthesize_scene_notes(erc)
        assert "Scene Identity" in notes
        assert "Pressure / Conflict" in notes
        assert "Turn / Reveal" in notes
        assert "Sensory / Subtext Cues" in notes

    def test_empty_erc_produces_empty_notes(self):
        erc = SceneCardERC()
        notes = synthesize_scene_notes(erc)
        assert notes == ""


class TestSceneCardSemantics:
    def test_non_numeric_target_words_is_error(self):
        errors = check_scene_card_semantics({"target_words": "many"})
        assert any(e.error_code == "field_type_error" for e in errors)

    def test_numeric_target_words_no_error(self):
        errors = check_scene_card_semantics({"target_words": 1500})
        assert len(errors) == 0


class TestSceneCardFixtures:
    def test_valid_scene_fixture(self):
        content = _load_fixture("scene_card", "valid_scene.json")
        env, result = ingest_file("valid_scene.json", content, PlanningDocumentKind.scene_card)
        assert env is not None
        assert result.classification == ClassificationState.acceptable
        mapped = map_scene_card(env.fields)
        assert mapped["title"] == "The Bus Ride"
        assert mapped["pov"] == "Elena"
        assert mapped["target_words"] == 1500

    def test_malformed_target_words_fixture(self):
        content = _load_fixture("scene_card", "malformed_target_words.json")
        env, result = ingest_file(
            "malformed_target_words.json", content, PlanningDocumentKind.scene_card
        )
        assert env is not None
        # The envelope is structurally valid, title is present
        assert result.classification == ClassificationState.acceptable


# ============================================================================
# Planning Notes
# ============================================================================


class TestPlanningNotesMapper:
    def test_map_produces_notes_body(self):
        fields = {
            "note_context": "Character motivation question",
            "note_content": "Elena's motivation shifts from obligation to quest",
            "linked_scope": "Cast: Elena",
            "downstream_action": "Update Ch4 opening",
            "working_answer": "She stays because of the journal",
        }
        result = map_planning_notes(fields)
        assert "notes" in result
        assert "Note Content" in result["notes"]
        assert "Elena's motivation" in result["notes"]
        assert "Downstream Action" in result["notes"]

    def test_map_preserves_only_notes_key(self):
        fields = {"note_content": "Content"}
        result = map_planning_notes(fields)
        assert set(result.keys()) == {"notes"}


class TestPlanningNotesSynthesis:
    def test_all_sections(self):
        erc = PlanningNotesERC(
            note_context="Context",
            note_content="Content",
            linked_scope="Scope",
            downstream_action="Action",
            working_answer="Answer",
        )
        notes = synthesize_planning_notes_body(erc)
        assert "Note Context" in notes
        assert "Note Content" in notes
        assert "Linked Scope" in notes
        assert "Downstream Action" in notes
        assert "Working Answer" in notes


class TestPlanningNotesSemantics:
    def test_shallow_content_warning(self):
        errors = check_planning_notes_semantics({"note_content": "ok"})
        assert any(e.error_code == "shallow_note_content" for e in errors)

    def test_substantial_content_no_warning(self):
        errors = check_planning_notes_semantics(
            {"note_content": "Elena needs stronger motivation in act two"}
        )
        assert len(errors) == 0


class TestPlanningNotesFixtures:
    def test_valid_note_fixture(self):
        content = _load_fixture("planning_notes", "valid_note.json")
        env, result = ingest_file("valid_note.json", content, PlanningDocumentKind.planning_notes)
        assert env is not None
        assert result.classification == ClassificationState.acceptable
        mapped = map_planning_notes(env.fields)
        assert "Elena's motivation" in mapped["notes"]


# ============================================================================
# Sequence Notes
# ============================================================================


class TestSequenceNotesMapper:
    def test_map_produces_notes_body(self):
        fields = {
            "sequence_scope": "Chapters 1-4",
            "ordering_logic": "Escalating stakes",
            "causality_and_escalation": "Each chapter raises stakes",
            "planned_changes": "Consider swapping Ch2 and Ch3",
            "weak_links": "Ch2-to-Ch3 transition",
            "redundancy_drag_risks": "Repeated emotional beat",
        }
        result = map_sequence_notes(fields)
        assert "notes" in result
        assert "Sequence Scope" in result["notes"]
        assert "Ordering Logic" in result["notes"]
        assert "Weak Links" in result["notes"]


class TestSequenceNotesSynthesis:
    def test_all_sections(self):
        erc = SequenceNotesERC(
            sequence_scope="Ch 1-4",
            ordering_logic="Logic",
            causality_and_escalation="Escalation",
            planned_changes="Changes",
            weak_links="Links",
            redundancy_drag_risks="Risks",
        )
        notes = synthesize_sequence_notes_body(erc)
        assert "Sequence Scope" in notes
        assert "Causality and Escalation" in notes
        assert "Redundancy / Drag Risks" in notes


class TestSequenceNotesSemantics:
    def test_shallow_scope_warning(self):
        errors = check_sequence_notes_semantics({"sequence_scope": "Ch1"})
        assert any(e.error_code == "shallow_sequence_scope" for e in errors)


class TestSequenceNotesFixtures:
    def test_valid_sequence_fixture(self):
        content = _load_fixture("sequence_notes", "valid_sequence.json")
        env, result = ingest_file(
            "valid_sequence.json", content, PlanningDocumentKind.sequence_notes
        )
        assert env is not None
        assert result.classification == ClassificationState.acceptable
        mapped = map_sequence_notes(env.fields)
        assert "Chapters 1-4" in mapped["notes"]
