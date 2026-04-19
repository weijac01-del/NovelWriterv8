"""V2 four-state classification engine.

Classifies a parsed V2Envelope into one of:
Acceptable, Incomplete, Ambiguous, or Malformed.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from novelwriter.imports.v2.types import (
    ClassificationState,
    ImportError,
    ImportErrorSeverity,
    PlanningDocumentKind,
    V2Envelope,
    ValidationResult,
)

# ---------------------------------------------------------------------------
# Per-kind required field definitions
# ---------------------------------------------------------------------------

_CHAPTER_PACKET_REQUIRED_OK: list[str] = [
    "title",
    "chapter_job",
    "opening_state",
    "closing_state",
    "planned_scenes",
    "goal_conflict_chain",
]

_SCENE_CARD_REQUIRED_OK: list[str] = [
    "title",
]

_PLANNING_NOTES_REQUIRED_OK: list[str] = [
    "note_content",
]

_SEQUENCE_NOTES_REQUIRED_OK: list[str] = [
    "sequence_scope",
]

_REQUIRED_FIELDS_BY_KIND: dict[PlanningDocumentKind, list[str]] = {
    PlanningDocumentKind.chapter_packet: _CHAPTER_PACKET_REQUIRED_OK,
    PlanningDocumentKind.scene_card: _SCENE_CARD_REQUIRED_OK,
    PlanningDocumentKind.planning_notes: _PLANNING_NOTES_REQUIRED_OK,
    PlanningDocumentKind.sequence_notes: _SEQUENCE_NOTES_REQUIRED_OK,
}


# ---------------------------------------------------------------------------
# Semantic-sufficiency hooks (per-kind)
# ---------------------------------------------------------------------------

SemanticChecker = Callable[[dict[str, Any]], list[ImportError]]

_semantic_checkers: dict[PlanningDocumentKind, SemanticChecker] = {}


def register_semantic_checker(
    kind: PlanningDocumentKind,
    checker: SemanticChecker,
) -> None:
    """Register a per-kind semantic sufficiency checker.

    Called by wave-specific mapper modules to plug in deeper validation
    without the classifier having direct knowledge of every document type.
    """
    _semantic_checkers[kind] = checker


# ---------------------------------------------------------------------------
# Core classifier
# ---------------------------------------------------------------------------


def classify_result(
    envelope: V2Envelope,
    expected_kind: PlanningDocumentKind,
) -> ValidationResult:
    """Classify a parsed envelope against an expected document kind.

    Returns a ``ValidationResult`` with the determined classification and
    any errors/warnings discovered.
    """
    errors: list[ImportError] = []
    warnings: list[str] = list(envelope.warnings)

    # 1. Target-document kind must match
    actual_kind = envelope.target_document.kind
    if actual_kind != expected_kind:
        errors.append(
            ImportError(
                error_code="kind_mismatch",
                message=(
                    f"Target document kind '{actual_kind}' does not match "
                    f"expected kind '{expected_kind}'."
                ),
                severity=ImportErrorSeverity.error,
            )
        )
        return ValidationResult(
            classification=ClassificationState.ambiguous,
            errors=errors,
            warnings=warnings,
            open_questions=list(envelope.open_questions),
            unmapped_material=list(envelope.unmapped_source_material),
        )

    # 2. Required-field check when result_status == ok
    fields = envelope.fields
    if envelope.result_status == "ok":
        required = _REQUIRED_FIELDS_BY_KIND.get(expected_kind, [])
        for field_name in required:
            value = fields.get(field_name)
            if value is None or (isinstance(value, str) and not value.strip()):
                errors.append(
                    ImportError(
                        error_code="missing_required_field",
                        message=f"Required field '{field_name}' is missing or empty.",
                        field_path=field_name,
                        severity=ImportErrorSeverity.error,
                    )
                )
            elif isinstance(value, list) and len(value) == 0:
                errors.append(
                    ImportError(
                        error_code="empty_required_field",
                        message=f"Required field '{field_name}' is an empty list.",
                        field_path=field_name,
                        severity=ImportErrorSeverity.error,
                    )
                )

    # 3. Semantic sufficiency (delegated to per-kind checkers)
    checker = _semantic_checkers.get(expected_kind)
    if checker is not None:
        semantic_errors = checker(fields)
        errors.extend(semantic_errors)

    # 4. Determine classification
    if any(e.severity == ImportErrorSeverity.error for e in errors):
        # Missing required fields → incomplete; wrong types → malformed
        has_type_errors = any(e.error_code == "field_type_error" for e in errors)
        classification = (
            ClassificationState.malformed if has_type_errors else ClassificationState.incomplete
        )
    elif envelope.result_status == "insufficient_source":
        classification = ClassificationState.incomplete
    elif envelope.result_status == "conflicted_source":
        classification = ClassificationState.ambiguous
    else:
        classification = ClassificationState.acceptable

    return ValidationResult(
        classification=classification,
        errors=errors,
        warnings=warnings,
        open_questions=list(envelope.open_questions),
        unmapped_material=list(envelope.unmapped_source_material),
    )
