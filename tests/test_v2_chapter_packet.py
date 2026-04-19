"""Tests for V2 Chapter Packet — end-to-end import, mapper, and fixtures."""

from __future__ import annotations

from pathlib import Path

from novelwriter.imports.v2.ingestion import ingest_file
from novelwriter.imports.v2.mappers.chapter_packet import (
    check_chapter_packet_semantics,
    map_chapter_packet,
    synthesize_planning_notes,
)
from novelwriter.imports.v2.review import build_review_artifact
from novelwriter.imports.v2.types import (
    ChapterPacketERC,
    ClassificationState,
    PlannedScene,
    PlanningDocumentKind,
)

FIXTURES_DIR = (
    Path(__file__).resolve().parents[1]
    / "workstreams"
    / "import_system"
    / "fixtures"
    / "v2"
    / "chapter_packet"
)


def _load_fixture(name: str) -> bytes:
    return (FIXTURES_DIR / name).read_bytes()


# ---------------------------------------------------------------------------
# Planning-notes synthesis
# ---------------------------------------------------------------------------


class TestPlanningNotesSynthesis:
    def test_minimal_synthesis(self):
        erc = ChapterPacketERC(
            title="Ch 1",
            chapter_job="Introduce the world",
            opening_state="Start",
            closing_state="End",
            goal_conflict_chain="Goal vs obstacle",
        )
        notes = synthesize_planning_notes(erc)
        assert "Chapter Job" in notes
        assert "Introduce the world" in notes
        assert "Opening State" in notes
        assert "Closing State" in notes
        assert "Goal / Conflict Chain" in notes

    def test_rich_synthesis_with_scenes(self):
        erc = ChapterPacketERC(
            title="Ch 3",
            chapter_job="Force confrontation",
            opening_state="Elena confronts Marcus",
            closing_state="Elena has the journal",
            irreversible_change="Trust is broken",
            chapter_end_pull="Journal page addressed to Elena",
            planned_scenes=[
                PlannedScene(
                    scene_label="Dock",
                    pov="Elena",
                    scene_job="Confront Marcus",
                    pressure_source="Suspicion",
                    turn_or_reveal="Admission",
                    exit_state="Seek shelter",
                ),
                PlannedScene(
                    scene_label="Lighthouse",
                    pov="Elena",
                    scene_job="Search for evidence",
                ),
            ],
            goal_conflict_chain="Truth seeking vs obstruction",
            continuity_checks=["Storm timing", "Layout consistency"],
            writing_studio_emphasis="Focus on claustrophobia",
        )
        notes = synthesize_planning_notes(erc)
        assert "Planned Scenes" in notes
        assert "1. Dock" in notes
        assert "2. Lighthouse" in notes
        assert "POV: Elena" in notes
        assert "Irreversible Change" in notes
        assert "Chapter-End Pull" in notes
        assert "Continuity Checks" in notes
        assert "- Storm timing" in notes
        assert "Writing Studio Emphasis" in notes

    def test_empty_erc_produces_empty_notes(self):
        erc = ChapterPacketERC()
        notes = synthesize_planning_notes(erc)
        assert notes == ""


# ---------------------------------------------------------------------------
# Mapper
# ---------------------------------------------------------------------------


class TestChapterPacketMapper:
    def test_map_valid_fields(self):
        fields = {
            "title": "The Arrival",
            "chapter_job": "Introduce the protagonist and the ordinary world",
            "opening_state": "Elena arrives",
            "closing_state": "Elena discovers the lab",
            "planned_scenes": [
                {"scene_label": "Bus Ride", "pov": "Elena", "scene_job": "Establish mood"},
            ],
            "goal_conflict_chain": "Elena wants to leave but the mystery pulls her in",
        }
        result = map_chapter_packet(fields)
        assert result["title"] == "The Arrival"
        assert "Chapter Job" in result["planning_notes"]
        assert "Bus Ride" in result["planning_notes"]

    def test_map_preserves_only_iac_fields(self):
        fields = {
            "title": "Ch 1",
            "chapter_job": "Introduce the protagonist and ordinary world",
            "opening_state": "Start",
            "closing_state": "End",
            "planned_scenes": [],
            "goal_conflict_chain": "Goals",
        }
        result = map_chapter_packet(fields)
        assert set(result.keys()) == {"title", "planning_notes"}


# ---------------------------------------------------------------------------
# Semantic checker
# ---------------------------------------------------------------------------


class TestChapterPacketSemantics:
    def test_shallow_scene_warning(self):
        fields = {
            "planned_scenes": [
                {"scene_label": "", "scene_job": ""},
            ],
        }
        errors = check_chapter_packet_semantics(fields)
        assert any(e.error_code == "shallow_scene" for e in errors)

    def test_shallow_chapter_job_warning(self):
        fields = {"chapter_job": "Do stuff"}
        errors = check_chapter_packet_semantics(fields)
        assert any(e.error_code == "shallow_chapter_job" for e in errors)
        # shallow_chapter_job is a hard error (not a warning) — insufficient depth blocks commit
        assert any(
            e.error_code == "shallow_chapter_job" and e.severity.value == "error"
            for e in errors
        )

    def test_rich_content_no_warnings(self):
        fields = {
            "chapter_job": (
                "Introduce the protagonist and establish the "
                "ordinary world before the inciting incident"
            ),
            "planned_scenes": [
                {"scene_label": "Bus Ride", "scene_job": "Establish Elena's emotional state"},
            ],
        }
        errors = check_chapter_packet_semantics(fields)
        assert len(errors) == 0


# ---------------------------------------------------------------------------
# Fixture-driven end-to-end tests
# ---------------------------------------------------------------------------


class TestChapterPacketFixtures:
    def test_valid_minimal_fixture(self):
        content = _load_fixture("valid_minimal.json")
        env, result = ingest_file(
            "valid_minimal.json", content, PlanningDocumentKind.chapter_packet
        )
        assert env is not None
        assert result.classification == ClassificationState.acceptable
        mapped = map_chapter_packet(env.fields)
        assert mapped["title"] == "The Arrival"
        assert "Chapter Job" in mapped["planning_notes"]

    def test_valid_rich_fixture(self):
        content = _load_fixture("valid_rich.json")
        env, result = ingest_file("valid_rich.json", content, PlanningDocumentKind.chapter_packet)
        assert env is not None
        assert result.classification == ClassificationState.acceptable
        mapped = map_chapter_packet(env.fields)
        assert "The Storm" in mapped["title"]
        assert "Planned Scenes" in mapped["planning_notes"]
        assert "Dock" in mapped["planning_notes"]

    def test_valid_rich_fixture_review_artifact(self):
        content = _load_fixture("valid_rich.json")
        env, result = ingest_file("valid_rich.json", content, PlanningDocumentKind.chapter_packet)
        mapped = map_chapter_packet(env.fields)
        artifact = build_review_artifact(env, result, mapped["planning_notes"])
        assert artifact.classification == ClassificationState.acceptable
        assert "chapter_packet" in artifact.target_summary
        assert len(artifact.open_questions) == 2
        assert len(artifact.warnings) > 0

    def test_incomplete_generic_summary_fixture(self):
        content = _load_fixture("incomplete_generic_summary.json")
        env, result = ingest_file(
            "incomplete_generic_summary.json", content, PlanningDocumentKind.chapter_packet
        )
        assert env is not None
        # chapter_job "Continue the story" is < 5 words — fails the actionability check.
        # This is a hard error from the semantic checker, so classification is incomplete.
        assert result.classification == ClassificationState.incomplete
        assert any(e.error_code == "shallow_chapter_job" for e in result.errors)

    def test_ambiguous_multi_chapter_fixture(self):
        content = _load_fixture("ambiguous_multi_chapter.json")
        env, result = ingest_file(
            "ambiguous_multi_chapter.json", content, PlanningDocumentKind.chapter_packet
        )
        assert env is not None
        assert result.classification == ClassificationState.ambiguous

    def test_malformed_missing_keys_fixture(self):
        content = _load_fixture("malformed_missing_keys.json")
        env, result = ingest_file(
            "malformed_missing_keys.json", content, PlanningDocumentKind.chapter_packet
        )
        assert env is not None
        assert result.classification == ClassificationState.incomplete
        assert len(result.errors) > 0
