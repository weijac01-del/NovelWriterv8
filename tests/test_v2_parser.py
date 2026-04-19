"""Tests for V2 parser — JSON and Markdown-wrapped JSON parsing."""

from __future__ import annotations

import json

import pytest

from novelwriter.imports.v2.parser import (
    parse_v2_return_file,
    parse_v2_return_file_safe,
)
from novelwriter.imports.v2.types import (
    ClassificationState,
    PlanningDocumentKind,
)


def _make_valid_envelope(**overrides) -> dict:
    """Build a valid envelope dict with optional overrides."""
    base = {
        "contract_version": "v2.planning_import.v1",
        "target_document": {
            "kind": "chapter_packet",
            "label": "Chapter 1",
            "template_asset_id": "chapter_packet",
            "document_id": "cp-001",
        },
        "result_status": "ok",
        "fields": {"title": "The Arrival"},
        "open_questions": [],
        "warnings": [],
        "unmapped_source_material": [],
    }
    base.update(overrides)
    return base


def _to_json_bytes(data: dict) -> bytes:
    return json.dumps(data).encode("utf-8")


def _to_md_bytes(data: dict) -> bytes:
    json_str = json.dumps(data, indent=2)
    return f"```json\n{json_str}\n```".encode()


# ---------------------------------------------------------------------------
# JSON parsing
# ---------------------------------------------------------------------------


class TestJsonParsing:
    def test_valid_json(self):
        data = _make_valid_envelope()
        env = parse_v2_return_file(_to_json_bytes(data), "result.json")
        assert env.target_document.kind == PlanningDocumentKind.chapter_packet
        assert env.fields["title"] == "The Arrival"

    def test_empty_file_rejected(self):
        with pytest.raises(ValueError, match="empty"):
            parse_v2_return_file(b"", "result.json")

    def test_invalid_json(self):
        with pytest.raises(ValueError, match="Invalid JSON"):
            parse_v2_return_file(b"not json at all", "result.json")

    def test_json_array_rejected(self):
        with pytest.raises(ValueError, match="object"):
            parse_v2_return_file(b"[1, 2, 3]", "result.json")

    def test_wrong_contract_version(self):
        data = _make_valid_envelope(contract_version="v1.something.v0")
        with pytest.raises(ValueError, match="contract version"):
            parse_v2_return_file(_to_json_bytes(data), "result.json")

    def test_missing_target_document(self):
        data = _make_valid_envelope()
        del data["target_document"]
        with pytest.raises(ValueError, match="validation failed"):
            parse_v2_return_file(_to_json_bytes(data), "result.json")


# ---------------------------------------------------------------------------
# Markdown-wrapped JSON parsing
# ---------------------------------------------------------------------------


class TestMarkdownParsing:
    def test_valid_markdown_wrapped_json(self):
        data = _make_valid_envelope()
        env = parse_v2_return_file(_to_md_bytes(data), "result.md")
        assert env.target_document.kind == PlanningDocumentKind.chapter_packet

    def test_no_fenced_block(self):
        with pytest.raises(ValueError, match="No fenced JSON"):
            parse_v2_return_file(b"Just some text", "result.md")

    def test_multiple_fenced_blocks(self):
        content = b"```json\n{}\n```\n\n```json\n{}\n```"
        with pytest.raises(ValueError, match="Multiple"):
            parse_v2_return_file(content, "result.md")

    def test_prose_outside_block(self):
        data = _make_valid_envelope()
        json_str = json.dumps(data, indent=2)
        content = f"Here is some prose.\n\n```json\n{json_str}\n```".encode()
        with pytest.raises(ValueError, match="Prose"):
            parse_v2_return_file(content, "result.md")


# ---------------------------------------------------------------------------
# File validation
# ---------------------------------------------------------------------------


class TestFileValidation:
    def test_unsupported_extension(self):
        with pytest.raises(ValueError, match="Unsupported file type"):
            parse_v2_return_file(b"data", "result.txt")

    def test_no_filename(self):
        with pytest.raises(ValueError, match="No filename"):
            parse_v2_return_file(b"data", "")

    def test_file_too_large(self):
        large = b"x" * (11 * 1024 * 1024)
        with pytest.raises(ValueError, match="too large"):
            parse_v2_return_file(large, "result.json")


# ---------------------------------------------------------------------------
# Safe parsing
# ---------------------------------------------------------------------------


class TestSafeParsing:
    def test_valid_returns_envelope_and_acceptable(self):
        data = _make_valid_envelope()
        env, result = parse_v2_return_file_safe(_to_json_bytes(data), "result.json")
        assert env is not None
        assert result.classification == ClassificationState.acceptable

    def test_invalid_returns_none_and_malformed(self):
        env, result = parse_v2_return_file_safe(b"not json", "result.json")
        assert env is None
        assert result.classification == ClassificationState.malformed
        assert len(result.errors) > 0

    def test_warnings_propagated(self):
        data = _make_valid_envelope(warnings=["Blueprint partial"])
        env, result = parse_v2_return_file_safe(_to_json_bytes(data), "result.json")
        assert "Blueprint partial" in result.warnings

    def test_open_questions_propagated(self):
        data = _make_valid_envelope(open_questions=["Which chapter?"])
        env, result = parse_v2_return_file_safe(_to_json_bytes(data), "result.json")
        assert "Which chapter?" in result.open_questions
