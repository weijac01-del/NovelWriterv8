"""Shared V2 validation pipeline.

Orchestrates: structural parse → target-match → semantic → classification.
"""

from __future__ import annotations

from novelwriter.imports.v2.classifier import classify_result
from novelwriter.imports.v2.parser import parse_v2_return_file_safe
from novelwriter.imports.v2.types import (
    ClassificationState,
    PlanningDocumentKind,
    V2Envelope,
    ValidationResult,
)


def validate_envelope(
    envelope: V2Envelope,
    expected_kind: PlanningDocumentKind,
) -> ValidationResult:
    """Run the full classification pipeline on an already-parsed envelope."""
    return classify_result(envelope, expected_kind)


def validate_return_file(
    content: bytes,
    filename: str,
    expected_kind: PlanningDocumentKind,
) -> tuple[V2Envelope | None, ValidationResult]:
    """Parse + validate a V2 return file in one call.

    Returns ``(envelope, result)``.  Envelope is ``None`` when malformed.
    """
    envelope, parse_result = parse_v2_return_file_safe(content, filename)

    if envelope is None:
        return None, parse_result

    # The parser succeeded — run classification
    result = classify_result(envelope, expected_kind)

    # Merge any parse-level warnings into the classification result
    merged_warnings = list(result.warnings)
    for w in parse_result.warnings:
        if w not in merged_warnings:
            merged_warnings.append(w)

    return envelope, ValidationResult(
        classification=result.classification,
        errors=result.errors,
        warnings=merged_warnings,
        open_questions=result.open_questions,
        unmapped_material=result.unmapped_material,
    )
