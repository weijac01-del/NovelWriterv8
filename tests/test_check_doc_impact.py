"""Tests for the check_doc_impact validator.

Tests cover:
- Placeholder token detection in justifications
- Real text validation
- Exact-match behavior preservation
"""

from __future__ import annotations

import pytest

from scripts.check_doc_impact import _is_real_text, PLACEHOLDER_TOKENS


class TestIsRealText:
    """Verify the _is_real_text function correctly identifies placeholders."""

    def test_placeholder_tokens_rejected(self):
        """All defined placeholder tokens must be rejected as non-real text."""
        for token in PLACEHOLDER_TOKENS:
            assert _is_real_text(token) is False, f"Token {token!r} should be rejected"

    def test_wip_rejected(self):
        """The 'wip' token must be rejected."""
        assert _is_real_text("wip") is False
        assert _is_real_text("WIP") is False
        assert _is_real_text("  wip  ") is False

    def test_in_progress_rejected(self):
        """The 'in progress' token must be rejected."""
        assert _is_real_text("in progress") is False
        assert _is_real_text("In Progress") is False
        assert _is_real_text("  in progress  ") is False

    def test_coming_soon_rejected(self):
        """The 'coming soon' token must be rejected."""
        assert _is_real_text("coming soon") is False
        assert _is_real_text("Coming Soon") is False

    def test_not_yet_implemented_rejected(self):
        """The 'not yet implemented' token must be rejected."""
        assert _is_real_text("not yet implemented") is False
        assert _is_real_text("Not Yet Implemented") is False

    def test_under_construction_rejected(self):
        """The 'under construction' token must be rejected."""
        assert _is_real_text("under construction") is False
        assert _is_real_text("Under Construction") is False

    def test_real_sentence_justification_accepted(self):
        """A real sentence justification must pass validation."""
        justification = (
            "Correction pass for Prompt 1 batch durable contract truth: adds "
            "self-identifying/ordered batch target fields and expanded regression tests."
        )
        assert _is_real_text(justification) is True

    def test_exact_match_behavior_preserved(self):
        """Exact-match behavior must be preserved; substring matching must not occur."""
        # These contain placeholder-like words but are not exact matches
        assert _is_real_text("This is a draft document") is True  # contains "draft" but not exact
        assert _is_real_text("wip status update") is True  # contains "wip" as substring
        assert _is_real_text("work in progress report") is True  # contains "in" and "progress"
        assert _is_real_text("Feature coming soon to users") is True  # contains "coming soon"

    def test_non_string_values_rejected(self):
        """Non-string values must be rejected."""
        assert _is_real_text(None) is False
        assert _is_real_text(123) is False
        assert _is_real_text([]) is False
        assert _is_real_text({}) is False

    def test_empty_string_rejected(self):
        """Empty string must be rejected."""
        assert _is_real_text("") is False
