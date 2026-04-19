"""Tests for V2 Blueprint context-assembly engine."""

from __future__ import annotations

import pytest

from novelwriter.imports.v2.context_assembly import (
    BLUEPRINT_SECTIONS,
    NormalizedBlueprint,
    assemble_context,
    normalize_blueprint,
)
from novelwriter.imports.v2.context_profiles import get_context_profile

# ---------------------------------------------------------------------------
# Normalize Blueprint
# ---------------------------------------------------------------------------


class TestNormalizeBlueprint:
    def test_full_canonical_blueprint(self):
        spec_data = {"title": "My Novel", "project_summary": "A mystery story"}
        section_data = {s: {"content": f"Content for {s}"} for s in BLUEPRINT_SECTIONS}
        statuses = {s: "complete" for s in BLUEPRINT_SECTIONS}

        bp = normalize_blueprint(spec_data, section_data, statuses)
        assert bp.source_mode == "canonical"
        assert bp.missing_sections == []
        assert bp.project_summary == "A mystery story"
        assert len(bp.sections) == 7
        assert bp.warnings == []

    def test_partial_blueprint_is_mixed(self):
        spec_data = {"title": "My Novel"}
        section_data = {
            "Premise & Positioning": {"logline": "A story about..."},
            "Story Structure": {"model": "Three Act"},
        }

        bp = normalize_blueprint(spec_data, section_data)
        assert bp.source_mode == "mixed"
        assert len(bp.missing_sections) == 5
        assert "Cast" in bp.missing_sections
        assert len(bp.warnings) == 1
        assert "partial" in bp.warnings[0].lower()

    def test_empty_blueprint_is_fallback(self):
        bp = normalize_blueprint({})
        assert bp.source_mode == "fallback"
        assert len(bp.missing_sections) == 7
        assert len(bp.warnings) == 1
        assert "fallback" in bp.warnings[0].lower()

    def test_global_exclusions_stripped(self):
        section_data = {
            "Premise & Positioning": {
                "logline": "A great story",
                "artifact_id": "should-be-stripped",
                "governance_state": "should-be-stripped",
                "_classification": {"should": "be stripped"},
            },
        }

        bp = normalize_blueprint({"title": "Test"}, section_data)
        section = bp.sections["Premise & Positioning"]
        assert "artifact_id" not in section.content
        assert "governance_state" not in section.content
        assert "_classification" not in section.content
        assert section.content["logline"] == "A great story"

    def test_section_specific_exclusions(self):
        section_data = {
            "Premise & Positioning": {
                "logline": "A great story",
                "trope_bundle": ["should be excluded"],
                "comps": ["excluded"],
            },
        }

        bp = normalize_blueprint({"title": "Test"}, section_data)
        section = bp.sections["Premise & Positioning"]
        assert "trope_bundle" not in section.content
        assert "comps" not in section.content
        assert section.content["logline"] == "A great story"

    def test_story_structure_twist_budget_excluded(self):
        section_data = {
            "Story Structure": {
                "model": "Three Act",
                "twist_budget": 3,
            },
        }

        bp = normalize_blueprint({"title": "Test"}, section_data)
        section = bp.sections["Story Structure"]
        assert "twist_budget" not in section.content
        assert section.content["model"] == "Three Act"

    def test_project_summary_from_logline_fallback(self):
        bp = normalize_blueprint({"logline": "A mystery in a coastal town"})
        assert bp.project_summary == "A mystery in a coastal town"

    def test_project_summary_from_title_fallback(self):
        bp = normalize_blueprint({"title": "My Novel"})
        assert bp.project_summary == "My Novel"


# ---------------------------------------------------------------------------
# Context profiles
# ---------------------------------------------------------------------------


class TestContextProfiles:
    def test_chapter_packet_profile(self):
        profile = get_context_profile("chapter_packet")
        assert "Chapter Spine" in profile.primary_sections
        assert "Story Structure" in profile.primary_sections
        assert "Premise & Positioning" in profile.primary_sections
        assert "Cast" in profile.secondary_sections

    def test_scene_card_profile(self):
        profile = get_context_profile("scene_card")
        assert "Chapter Spine" in profile.primary_sections
        assert "Story Structure" in profile.primary_sections
        assert "Revision Guardrails" not in profile.secondary_sections

    def test_sequence_notes_profile(self):
        profile = get_context_profile("sequence_notes")
        assert "Story Structure" in profile.primary_sections
        assert "Chapter Spine" in profile.primary_sections

    def test_planning_notes_profile(self):
        profile = get_context_profile("planning_notes")
        # Planning notes have minimal primary context
        assert len(profile.primary_sections) == 0
        assert len(profile.secondary_sections) > 0

    def test_unknown_kind_raises(self):
        with pytest.raises(KeyError):
            get_context_profile("unknown_kind")


# ---------------------------------------------------------------------------
# Assemble context
# ---------------------------------------------------------------------------


class TestAssembleContext:
    def _full_blueprint(self) -> NormalizedBlueprint:
        spec_data = {"project_summary": "A coastal mystery"}
        section_data = {
            s: {f"{s.lower().replace(' ', '_')}_field": f"Value for {s}"}
            for s in BLUEPRINT_SECTIONS
        }
        return normalize_blueprint(spec_data, section_data)

    def test_chapter_packet_gets_primary_sections(self):
        bp = self._full_blueprint()
        ctx = assemble_context(bp, "chapter_packet")
        assert "Chapter Spine" in ctx["primary_sections"]
        assert "Story Structure" in ctx["primary_sections"]
        assert "Premise & Positioning" in ctx["primary_sections"]

    def test_chapter_packet_gets_secondary_sections(self):
        bp = self._full_blueprint()
        ctx = assemble_context(bp, "chapter_packet")
        assert "Cast" in ctx["secondary_sections"]
        assert "World & Continuity" in ctx["secondary_sections"]

    def test_missing_sections_not_in_context(self):
        section_data = {
            "Chapter Spine": {"chapters": 10},
            "Story Structure": {"model": "Three Act"},
        }
        bp = normalize_blueprint({"title": "Test"}, section_data)
        ctx = assemble_context(bp, "chapter_packet")
        assert "Cast" not in ctx["primary_sections"]
        assert "Cast" not in ctx["secondary_sections"]

    def test_warnings_included(self):
        bp = normalize_blueprint({})  # fallback mode
        ctx = assemble_context(bp, "chapter_packet")
        assert len(ctx["warnings"]) > 0

    def test_project_summary_included(self):
        bp = self._full_blueprint()
        ctx = assemble_context(bp, "chapter_packet")
        assert ctx["project_summary"] == "A coastal mystery"
