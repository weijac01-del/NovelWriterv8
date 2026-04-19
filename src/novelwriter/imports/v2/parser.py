"""V2 return-file parser.

Accepts raw JSON or Markdown-wrapped JSON and produces a validated V2Envelope.
"""

from __future__ import annotations

import json
import re
from typing import Any

from pydantic import ValidationError

from novelwriter.imports.v2.types import (
    CONTRACT_VERSION,
    ImportError,
    ImportErrorSeverity,
    V2Envelope,
    ValidationResult,
    ClassificationState,
)

# Match a single fenced JSON block: ```json ... ```  (or ``` ... ```)
_FENCED_JSON_RE = re.compile(
    r"```(?:json)?\s*\n(.*?)```",
    re.DOTALL,
)

ALLOWED_EXTENSIONS = frozenset({".json", ".md"})
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


def _extract_json_from_markdown(text: str) -> str:
    """Extract JSON from a Markdown file containing exactly one fenced block.

    Raises ValueError when the file has zero or more than one JSON block,
    or when there is significant non-whitespace prose outside the block.
    """
    matches = _FENCED_JSON_RE.findall(text)
    if len(matches) == 0:
        raise ValueError("No fenced JSON block found in Markdown file.")
    if len(matches) > 1:
        raise ValueError(
            "Multiple fenced JSON blocks found in Markdown file. "
            "Exactly one JSON payload is required."
        )

    # Check for significant prose outside the JSON block
    stripped = _FENCED_JSON_RE.sub("", text).strip()
    if stripped:
        raise ValueError(
            "Prose or content found outside the JSON block. "
            "The file must contain only one JSON payload."
        )

    return matches[0]


def _validate_file(filename: str, content: bytes) -> str:
    """Validate filename and size. Returns lowercased extension."""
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
        raise ValueError(f"Unsupported file type. Allowed types: {allowed}.")

    if len(content) == 0:
        raise ValueError("The selected file is empty.")

    if len(content) > MAX_FILE_SIZE_BYTES:
        max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
        raise ValueError(f"File is too large. Maximum size is {max_mb} MB.")

    return ext


def parse_v2_return_file(content: bytes, filename: str) -> V2Envelope:
    """Parse a V2 return file into a validated V2Envelope.

    Accepts:
    - Raw ``.json`` files
    - ``.md`` files containing exactly one fenced JSON block

    Raises ``ValueError`` with user-facing messages on any parse failure.
    """
    ext = _validate_file(filename, content)

    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"File is not valid UTF-8 text: {exc}") from exc

    # Extract raw JSON string
    if ext == ".md":
        json_str = _extract_json_from_markdown(text)
    else:
        json_str = text

    # Parse JSON
    try:
        data: Any = json.loads(json_str)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("Top-level JSON value must be an object.")

    # Validate contract version
    version = data.get("contract_version")
    if version != CONTRACT_VERSION:
        raise ValueError(
            f"Unsupported contract version: {version!r}. "
            f"Expected {CONTRACT_VERSION!r}."
        )

    # Validate against Pydantic model
    try:
        envelope = V2Envelope.model_validate(data)
    except ValidationError as exc:
        raise ValueError(f"Envelope validation failed: {exc}") from exc

    return envelope


def parse_v2_return_file_safe(
    content: bytes, filename: str
) -> tuple[V2Envelope | None, ValidationResult]:
    """Parse a return file, capturing errors into a ValidationResult.

    Returns ``(envelope, result)`` — envelope is ``None`` when malformed.
    """
    try:
        envelope = parse_v2_return_file(content, filename)
    except ValueError as exc:
        return None, ValidationResult(
            classification=ClassificationState.malformed,
            errors=[
                ImportError(
                    error_code="parse_error",
                    message=str(exc),
                    severity=ImportErrorSeverity.error,
                )
            ],
        )

    return envelope, ValidationResult(
        classification=ClassificationState.acceptable,
        warnings=list(envelope.warnings),
        open_questions=list(envelope.open_questions),
        unmapped_material=list(envelope.unmapped_source_material),
    )
