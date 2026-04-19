"""Tests for the V1 Chapter Draft Import feature.

Covers:
- File validation (type, size, empty)
- Extraction: .txt, .md, .docx
- Normalization / sanitization
- API endpoint: POST /api/workstation/chapter-import/preview
"""

from __future__ import annotations

import io
from pathlib import Path

import pytest

from novelwriter.imports.chapter_import import (
    ALLOWED_EXTENSIONS,
    MAX_FILE_SIZE_BYTES,
    count_words_from_html,
    extract_and_normalize,
    extract_docx,
    extract_md,
    extract_txt,
    sanitize_html,
    validate_file,
)
from novelwriter.web.archive_siege_seed import ARCHIVE_SIEGE_DEMO_PROJECT_ID

REPO_ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_docx_bytes(paragraphs: list[tuple[str, str]]) -> bytes:
    """Build a minimal .docx in memory.

    Each element is (style_name, text). Use "Normal" for body text,
    "Heading 1" / "Heading 2" / "Heading 3" for headings.
    """
    from docx import Document

    doc = Document()
    for style, text in paragraphs:
        if style.lower().startswith("heading"):
            level = int(style.split()[-1])
            doc.add_heading(text, level=level)
        else:
            doc.add_paragraph(text)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# File validation
# ---------------------------------------------------------------------------


class TestValidateFile:
    def test_accepts_txt(self):
        ext = validate_file("chapter.txt", b"some content")
        assert ext == ".txt"

    def test_accepts_md(self):
        ext = validate_file("chapter.md", b"# Title")
        assert ext == ".md"

    def test_accepts_docx(self):
        content = _make_docx_bytes([("Normal", "Hello world")])
        ext = validate_file("chapter.docx", content)
        assert ext == ".docx"

    def test_rejects_pdf(self):
        with pytest.raises(ValueError, match="Unsupported file type"):
            validate_file("draft.pdf", b"%PDF content")

    def test_rejects_zip(self):
        with pytest.raises(ValueError, match="Unsupported file type"):
            validate_file("bundle.zip", b"PK content")

    def test_rejects_empty_file(self):
        with pytest.raises(ValueError, match="empty"):
            validate_file("empty.txt", b"")

    def test_rejects_oversized_file(self):
        big = b"x" * (6 * 1024 * 1024)
        with pytest.raises(ValueError, match="too large"):
            validate_file("big.txt", big)

    def test_rejects_missing_filename(self):
        with pytest.raises(ValueError, match="No filename"):
            validate_file("", b"content")

    def test_case_insensitive_extension(self):
        ext = validate_file("CHAPTER.TXT", b"content")
        assert ext == ".txt"

    def test_allowed_extensions_set(self):
        assert ".txt" in ALLOWED_EXTENSIONS
        assert ".md" in ALLOWED_EXTENSIONS
        assert ".docx" in ALLOWED_EXTENSIONS
        assert ".pdf" not in ALLOWED_EXTENSIONS


# ---------------------------------------------------------------------------
# TXT extraction
# ---------------------------------------------------------------------------


class TestExtractTxt:
    def test_single_paragraph(self):
        content = b"Hello world, this is a paragraph."
        html = extract_txt(content)
        assert "<p>Hello world, this is a paragraph.</p>" in html

    def test_multiple_paragraphs_split_by_blank_line(self):
        content = b"First paragraph.\n\nSecond paragraph."
        html = extract_txt(content)
        assert "<p>First paragraph.</p>" in html
        assert "<p>Second paragraph.</p>" in html

    def test_skips_blank_only_blocks(self):
        content = b"Para one.\n\n\n\nPara two."
        html = extract_txt(content)
        parts = [p for p in html.split("\n") if p.strip()]
        assert len(parts) == 2

    def test_collapses_single_newlines_within_paragraph(self):
        content = b"Line one\nLine two\nLine three"
        html = extract_txt(content)
        assert "<p>Line one Line two Line three</p>" in html

    def test_escapes_html_special_chars(self):
        content = b"A & B < C > D"
        html = extract_txt(content)
        assert "&amp;" in html
        assert "&lt;" in html
        assert "&gt;" in html
        assert "<p>" in html

    def test_normalizes_windows_line_endings(self):
        content = b"First paragraph.\r\n\r\nSecond line one.\r\nSecond line two."
        html = extract_txt(content)
        assert "<p>First paragraph.</p>" in html
        assert "<p>Second line one. Second line two.</p>" in html


# ---------------------------------------------------------------------------
# Markdown extraction
# ---------------------------------------------------------------------------


class TestExtractMd:
    def test_converts_paragraph(self):
        content = b"Hello world."
        html = extract_md(content)
        assert "<p>Hello world.</p>" in html

    def test_converts_heading(self):
        content = b"# Title\n\nBody text."
        html = extract_md(content)
        assert "<h1>" in html
        assert "Title" in html

    def test_converts_bold(self):
        content = b"**bold text**"
        html = extract_md(content)
        assert "<strong>bold text</strong>" in html

    def test_converts_italic(self):
        content = b"_italic text_"
        html = extract_md(content)
        assert "<em>italic text</em>" in html


# ---------------------------------------------------------------------------
# DOCX extraction
# ---------------------------------------------------------------------------


class TestExtractDocx:
    def test_extracts_body_paragraph(self):
        content = _make_docx_bytes([("Normal", "Body paragraph text.")])
        html = extract_docx(content)
        assert "<p>" in html
        assert "Body paragraph text." in html

    def test_extracts_heading_1(self):
        content = _make_docx_bytes([("Heading 1", "Chapter Title")])
        html = extract_docx(content)
        assert "<h1>" in html
        assert "Chapter Title" in html

    def test_extracts_heading_2(self):
        content = _make_docx_bytes([("Heading 2", "Section Title")])
        html = extract_docx(content)
        assert "<h2>" in html

    def test_extracts_heading_3(self):
        content = _make_docx_bytes([("Heading 3", "Sub Section")])
        html = extract_docx(content)
        assert "<h3>" in html

    def test_skips_empty_paragraphs(self):
        content = _make_docx_bytes(
            [
                ("Normal", "First."),
                ("Normal", ""),
                ("Normal", "Second."),
            ]
        )
        html = extract_docx(content)
        assert "First." in html
        assert "Second." in html
        assert html.count("<p>") == 2

    def test_rejects_invalid_docx(self):
        with pytest.raises(ValueError, match="Could not read"):
            extract_docx(b"not a docx file at all")


# ---------------------------------------------------------------------------
# Sanitization
# ---------------------------------------------------------------------------


class TestSanitizeHtml:
    def test_allows_paragraph(self):
        result = sanitize_html("<p>Hello</p>")
        assert "<p>Hello</p>" in result

    def test_allows_headings(self):
        for tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            result = sanitize_html(f"<{tag}>Text</{tag}>")
            assert f"<{tag}>" in result

    def test_allows_strong_and_em(self):
        result = sanitize_html("<p><strong>bold</strong> and <em>italic</em></p>")
        assert "<strong>" in result
        assert "<em>" in result

    def test_strips_script_tags(self):
        result = sanitize_html("<p>Safe</p><script>alert('xss')</script>")
        assert "<script>" not in result
        assert "Safe" in result

    def test_strips_style_tags(self):
        result = sanitize_html("<style>body{color:red}</style><p>Text</p>")
        assert "<style>" not in result

    def test_strips_all_attributes(self):
        result = sanitize_html('<p class="danger" style="color:red" onclick="bad()">Text</p>')
        assert "class=" not in result
        assert "onclick=" not in result
        assert "Text" in result

    def test_strips_iframe(self):
        result = sanitize_html('<iframe src="evil.com"></iframe><p>safe</p>')
        assert "<iframe" not in result


# ---------------------------------------------------------------------------
# Word count
# ---------------------------------------------------------------------------


class TestCountWords:
    def test_counts_words_in_paragraphs(self):
        html = "<p>Hello world from NovelWriter</p>"
        assert count_words_from_html(html) == 4

    def test_counts_across_multiple_tags(self):
        html = "<p>One two</p><p>three four five</p>"
        assert count_words_from_html(html) == 5

    def test_empty_html_returns_zero(self):
        assert count_words_from_html("") == 0

    def test_html_only_no_text_returns_zero(self):
        assert count_words_from_html("<p></p><p></p>") == 0


# ---------------------------------------------------------------------------
# Full pipeline: extract_and_normalize
# ---------------------------------------------------------------------------


class TestExtractAndNormalize:
    def test_txt_full_pipeline(self):
        result = extract_and_normalize("story.txt", b"Once upon a time there was a writer.")
        assert result["filename"] == "story.txt"
        assert result["file_type"] == "txt"
        assert "<p>" in result["preview_content"]
        assert result["word_count"] > 0
        assert result["warnings"] == []

    def test_md_full_pipeline(self):
        result = extract_and_normalize("chapter.md", b"# Heading\n\nA paragraph.")
        assert result["file_type"] == "md"
        assert "<h1>" in result["preview_content"]
        assert result["word_count"] > 0

    def test_docx_full_pipeline(self):
        content = _make_docx_bytes([("Normal", "A docx chapter paragraph.")])
        result = extract_and_normalize("draft.docx", content)
        assert result["file_type"] == "docx"
        assert "A docx chapter paragraph." in result["preview_content"]
        assert result["word_count"] >= 4

    def test_rejects_unsupported_type(self):
        with pytest.raises(ValueError, match="Unsupported"):
            extract_and_normalize("draft.pdf", b"content")

    def test_rejects_empty_file(self):
        with pytest.raises(ValueError, match="empty"):
            extract_and_normalize("empty.txt", b"")

    def test_rejects_blank_content_file(self):
        with pytest.raises(ValueError, match="usable prose"):
            extract_and_normalize("blank.txt", b"   \n\n   \n")

    def test_sanitizes_script_in_md(self):
        content = b"Normal text.\n\n<script>alert('xss')</script>\n\nMore text."
        result = extract_and_normalize("chapter.md", content)
        assert "<script>" not in result["preview_content"]
        assert "Normal text." in result["preview_content"]

    def test_rejects_textless_sanitized_markdown(self):
        with pytest.raises(ValueError, match="usable prose"):
            extract_and_normalize("diagram.md", b"![Diagram only](diagram.png)")


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------


class TestChapterImportApiEndpoint:
    """Integration tests for POST /api/workstation/chapter-import/preview."""

    @pytest.fixture()
    def client(self, tmp_path, monkeypatch):
        from fastapi.testclient import TestClient

        from novelwriter.web import app as web_app_module

        monkeypatch.setenv("NOVELWRITER_QUEUE_MODE", "degraded_threadpool")
        monkeypatch.setattr(web_app_module, "CHECKPOINT_DIR", tmp_path / "checkpoints")
        monkeypatch.setattr(web_app_module, "EDITORIAL_DIR", tmp_path / "editorial")
        monkeypatch.setattr(web_app_module, "BENCHMARK_DIR", tmp_path / "benchmarks")
        monkeypatch.setattr(web_app_module, "ARTIFACT_DIR", tmp_path / "artifacts")
        monkeypatch.setattr(web_app_module, "REPO_ROOT", tmp_path)

        for d in [
            web_app_module.CHECKPOINT_DIR,
            web_app_module.EDITORIAL_DIR,
            web_app_module.BENCHMARK_DIR,
            web_app_module.ARTIFACT_DIR,
        ]:
            d.mkdir(parents=True, exist_ok=True)

        app = web_app_module.create_app()
        return TestClient(app)

    def _upload(self, client, filename: str, content: bytes, content_type: str = "text/plain"):
        return client.post(
            "/api/workstation/chapter-import/preview",
            params={"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
            files={"file": (filename, content, content_type)},
        )

    def test_requires_project_id(self, client):
        resp = client.post(
            "/api/workstation/chapter-import/preview",
            files={"file": ("story.txt", b"Once upon a time.", "text/plain")},
        )
        assert resp.status_code == 400
        assert "Project selection is required" in resp.json()["detail"]

    def test_txt_upload_returns_preview(self, client):
        resp = self._upload(client, "story.txt", b"Once upon a time in a land far away.")
        assert resp.status_code == 200
        data = resp.json()
        assert data["ok"] is True
        assert data["file_type"] == "txt"
        assert "<p>" in data["preview_content"]
        assert data["word_count"] > 0
        assert data["filename"] == "story.txt"
        assert isinstance(data["warnings"], list)

    def test_md_upload_returns_preview(self, client):
        md = b"# Chapter One\n\nThe story begins on a rainy evening."
        resp = self._upload(client, "chapter.md", md, "text/markdown")
        assert resp.status_code == 200
        data = resp.json()
        assert data["file_type"] == "md"
        assert "<h1>" in data["preview_content"]

    def test_docx_upload_returns_preview(self, client):
        docx_bytes = _make_docx_bytes([("Normal", "A full chapter of prose.")])
        resp = self._upload(
            client,
            "draft.docx",
            docx_bytes,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["file_type"] == "docx"
        assert "A full chapter of prose." in data["preview_content"]

    def test_unsupported_type_returns_422(self, client):
        resp = self._upload(client, "draft.pdf", b"%PDF-1.4 content", "application/pdf")
        assert resp.status_code == 422

    def test_empty_file_returns_422(self, client):
        resp = self._upload(client, "empty.txt", b"", "text/plain")
        assert resp.status_code == 422

    def test_oversized_file_returns_422(self, client):
        resp = self._upload(client, "big.txt", b"x" * (MAX_FILE_SIZE_BYTES + 1), "text/plain")
        assert resp.status_code == 422
        assert "Maximum size is 5 MB" in resp.json()["detail"]

    def test_preview_content_is_sanitized(self, client):
        malicious = b"Safe text.\n\n<script>alert('xss')</script>\n\nMore text."
        resp = self._upload(client, "chapter.md", malicious, "text/markdown")
        assert resp.status_code == 200
        assert "<script>" not in resp.json()["preview_content"]

    def test_textless_sanitized_markdown_returns_422(self, client):
        resp = self._upload(client, "diagram.md", b"![Diagram only](diagram.png)", "text/markdown")
        assert resp.status_code == 422
        assert "usable prose" in resp.json()["detail"]

    def test_no_chapter_is_mutated_by_preview(self, client, monkeypatch):
        """Preview endpoint must not touch chapter mutation helpers — it is read-only extraction."""
        from novelwriter.web import app as web_app_module

        def _unexpected_mutation(*args, **kwargs):
            raise AssertionError("preview endpoint must not call chapter mutation helpers")

        monkeypatch.setattr(web_app_module, "_bootstrap_chapter_packets", _unexpected_mutation)
        monkeypatch.setattr(web_app_module, "_update_packet_manuscript", _unexpected_mutation)

        txt = b"A test chapter paragraph."
        resp = self._upload(client, "draft.txt", txt)
        assert resp.status_code == 200
        data = resp.json()
        assert data["ok"] is True
        # The endpoint returns extraction only — no chapter packet write payload.
        assert "packet_id" not in data
        assert "packet" not in data
        assert "release_state" not in data
