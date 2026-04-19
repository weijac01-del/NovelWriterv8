"""Tests for V2 prompt generator and prompt download utilities."""

from __future__ import annotations

from novelwriter.imports.v2.context_assembly import normalize_blueprint
from novelwriter.imports.v2.prompt_download import generate_prompt_filename
from novelwriter.imports.v2.prompt_generator import generate_prompt
from novelwriter.imports.v2.types import PlanningDocumentKind


class TestPromptFilename:
    def test_chapter_packet_filename(self):
        name = generate_prompt_filename(
            PlanningDocumentKind.chapter_packet,
            "Chapter 1: The Arrival",
        )
        assert name.startswith("chapter_packet_")
        assert name.endswith("_prompt.md")
        assert "chapter_1" in name

    def test_scene_card_filename(self):
        name = generate_prompt_filename(
            PlanningDocumentKind.scene_card,
            "Bus Ride",
        )
        assert "scene_card_" in name
        assert "bus_ride" in name

    def test_empty_label_fallback(self):
        name = generate_prompt_filename(
            PlanningDocumentKind.planning_notes,
            "",
        )
        assert "document" in name


class TestPromptGeneration:
    def _make_blueprint(self, full: bool = True):
        from novelwriter.imports.v2.context_assembly import BLUEPRINT_SECTIONS

        if full:
            section_data = {
                s: {f"key_{i}": f"Value for {s}"} for i, s in enumerate(BLUEPRINT_SECTIONS)
            }
        else:
            section_data = {}

        return normalize_blueprint(
            spec_data={"project_summary": "A mystery novel"},
            section_data=section_data,
        )

    def test_prompt_contains_target_identity(self):
        bp = self._make_blueprint()
        result = generate_prompt(
            kind=PlanningDocumentKind.chapter_packet,
            target_identity="chapter_packet: Ch 1 (id: cp-001)",
            blueprint=bp,
        )
        assert "chapter_packet: Ch 1" in result

    def test_prompt_contains_blueprint_context(self):
        bp = self._make_blueprint()
        result = generate_prompt(
            kind=PlanningDocumentKind.chapter_packet,
            target_identity="chapter_packet: Ch 1",
            blueprint=bp,
        )
        assert "Blueprint Source Mode" in result
        assert "canonical" in result

    def test_prompt_contains_prompt_laws(self):
        bp = self._make_blueprint()
        result = generate_prompt(
            kind=PlanningDocumentKind.chapter_packet,
            target_identity="chapter_packet: Ch 1",
            blueprint=bp,
        )
        assert "Anti-Fabrication" in result
        assert "Uncertainty" in result

    def test_prompt_contains_output_contract(self):
        bp = self._make_blueprint()
        result = generate_prompt(
            kind=PlanningDocumentKind.chapter_packet,
            target_identity="chapter_packet: Ch 1",
            blueprint=bp,
        )
        assert "v2.planning_import.v1" in result

    def test_fallback_blueprint_warns(self):
        bp = self._make_blueprint(full=False)
        result = generate_prompt(
            kind=PlanningDocumentKind.chapter_packet,
            target_identity="chapter_packet: Ch 1",
            blueprint=bp,
        )
        assert "fallback" in result.lower()

    def test_scene_card_prompt(self):
        bp = self._make_blueprint()
        result = generate_prompt(
            kind=PlanningDocumentKind.scene_card,
            target_identity="scene_card: Bus Ride",
            blueprint=bp,
        )
        assert "scene_card: Bus Ride" in result
        assert "Scene Card" in result

    def test_extra_context_included(self):
        bp = self._make_blueprint()
        result = generate_prompt(
            kind=PlanningDocumentKind.chapter_packet,
            target_identity="chapter_packet: Ch 1",
            blueprint=bp,
            extra_context="The protagonist is named Elena.",
        )
        assert "Elena" in result
