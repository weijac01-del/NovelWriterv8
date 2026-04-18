from __future__ import annotations

import re
from io import BytesIO
from typing import Any

ALLOWED_EXTENSIONS = frozenset({".txt", ".md", ".docx"})
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

# Tags allowed in sanitized output (Tiptap StarterKit-compatible prose tags).
_SAFE_TAGS = frozenset({
    "p", "h1", "h2", "h3", "h4", "h5", "h6",
    "strong", "em", "code", "pre", "blockquote",
    "ul", "ol", "li", "br", "hr",
})

_HTML_ESCAPE_TABLE = str.maketrans({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
})


def _escape(text: str) -> str:
    return text.translate(_HTML_ESCAPE_TABLE)


def validate_file(filename: str, content: bytes) -> str:
    """Validate filename and file size. Returns the lowercased extension on success.

    Raises ValueError with a user-facing message on any validation failure.
    """
    if not filename or not filename.strip():
        raise ValueError("No filename provided.")

    lower = filename.lower()
    ext: str | None = None
    for candidate in ALLOWED_EXTENSIONS:
        if lower.endswith(candidate):
            ext = candidate
            break

    if ext is None:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise ValueError(
            f"Unsupported file type. Allowed types: {allowed}."
        )

    if len(content) == 0:
        raise ValueError("The selected file is empty.")

    if len(content) > MAX_FILE_SIZE_BYTES:
        max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
        raise ValueError(f"File is too large. Maximum size is {max_mb} MB.")

    return ext


def extract_txt(content: bytes) -> str:
    """Convert .txt bytes to HTML paragraphs.

    Each blank-line-delimited paragraph becomes a <p> element.
    Single newlines within a paragraph collapse to spaces.
    """
    try:
        text = content.decode("utf-8", errors="replace")
    except Exception as exc:
        raise ValueError("Could not decode the text file.") from exc

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    raw_blocks = re.split(r"\n[ \t]*\n", text)
    parts: list[str] = []
    for block in raw_blocks:
        stripped = re.sub(r"\n+", " ", block).strip()
        if stripped:
            parts.append(f"<p>{_escape(stripped)}</p>")

    return "\n".join(parts)


def extract_md(content: bytes) -> str:
    """Convert .md bytes to HTML using the markdown library."""
    try:
        text = content.decode("utf-8", errors="replace")
    except Exception as exc:
        raise ValueError("Could not decode the Markdown file.") from exc

    try:
        import markdown
        html = markdown.markdown(text, extensions=["extra"])
    except ImportError as exc:
        raise ValueError(
            "Markdown conversion is not available. The 'markdown' package is required."
        ) from exc
    except Exception as exc:
        raise ValueError("Markdown conversion failed.") from exc

    return html


def _runs_to_html(para: Any) -> str:
    """Convert a python-docx paragraph's runs to inline HTML.

    Applies bold → <strong> and italic → <em> for basic inline formatting.
    """
    parts: list[str] = []
    for run in para.runs:
        text = run.text
        if not text:
            continue
        escaped = _escape(text)
        if run.bold and run.italic:
            escaped = f"<strong><em>{escaped}</em></strong>"
        elif run.bold:
            escaped = f"<strong>{escaped}</strong>"
        elif run.italic:
            escaped = f"<em>{escaped}</em>"
        parts.append(escaped)
    return "".join(parts)


def extract_docx(content: bytes) -> str:
    """Convert .docx bytes to HTML.

    Heading styles map to h1–h3; all other non-empty paragraphs become <p>.
    Basic inline bold/italic formatting is preserved from runs.
    """
    try:
        from docx import Document
    except ImportError as exc:
        raise ValueError(
            "DOCX extraction requires python-docx. Install it to import .docx files."
        ) from exc

    try:
        doc = Document(BytesIO(content))
    except Exception as exc:
        raise ValueError(
            "Could not read the DOCX file. The file may be corrupt or invalid."
        ) from exc

    parts: list[str] = []
    for para in doc.paragraphs:
        style_name = (para.style.name or "").lower() if para.style else ""
        text = para.text.strip()
        if not text:
            continue

        if "heading 1" in style_name:
            parts.append(f"<h1>{_escape(text)}</h1>")
        elif "heading 2" in style_name:
            parts.append(f"<h2>{_escape(text)}</h2>")
        elif "heading 3" in style_name:
            parts.append(f"<h3>{_escape(text)}</h3>")
        else:
            inline = _runs_to_html(para)
            body = inline.strip() or _escape(text)
            if body:
                parts.append(f"<p>{body}</p>")

    return "\n".join(parts)


def sanitize_html(html: str) -> str:
    """Strip unsafe tags and all attributes, keeping only safe prose markup.

    Falls back to stripping all tags if bleach is unavailable.
    """
    try:
        import bleach
        return bleach.clean(
            html,
            tags=_SAFE_TAGS,
            attributes={},
            strip=True,
        )
    except ImportError:
        return re.sub(r"<[^>]+>", "", html)


def count_words_from_html(html: str) -> int:
    """Return an approximate word count from HTML content."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = text.replace("&nbsp;", " ")
    return len([w for w in text.split() if w])


def extract_and_normalize(filename: str, content: bytes) -> dict[str, Any]:
    """Full extraction pipeline: validate → extract → sanitize → count words.

    Returns a preview payload dict on success.
    Raises ValueError with a user-facing message on any failure.
    """
    ext = validate_file(filename, content)

    if ext == ".txt":
        raw_html = extract_txt(content)
    elif ext == ".md":
        raw_html = extract_md(content)
    elif ext == ".docx":
        raw_html = extract_docx(content)
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    clean_html = sanitize_html(raw_html)
    word_count = count_words_from_html(clean_html)

    if not clean_html.strip() or word_count == 0:
        raise ValueError("The selected file did not contain usable prose content.")

    return {
        "filename": filename,
        "file_type": ext.lstrip("."),
        "preview_content": clean_html,
        "word_count": word_count,
        "warnings": [],
    }
