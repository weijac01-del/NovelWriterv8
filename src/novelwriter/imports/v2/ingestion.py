"""V2 file-ingestion helper.

High-level entry point that accepts raw file bytes + filename and returns
a parsed envelope plus validation result.
"""

from __future__ import annotations

from novelwriter.imports.v2.types import (
    PlanningDocumentKind,
    V2Envelope,
    ValidationResult,
)
from novelwriter.imports.v2.validation import validate_return_file


def ingest_file(
    filename: str,
    content: bytes,
    expected_kind: PlanningDocumentKind,
) -> tuple[V2Envelope | None, ValidationResult]:
    """Ingest a V2 return file: parse, validate, classify.

    Parameters
    ----------
    filename:
        Original filename (used to determine format).
    content:
        Raw file bytes.
    expected_kind:
        The planning-document kind the user selected before upload.

    Returns
    -------
    (envelope, validation_result)
        Envelope is ``None`` when the file is malformed.
    """
    return validate_return_file(content, filename, expected_kind)
