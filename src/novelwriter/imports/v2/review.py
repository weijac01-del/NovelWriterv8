"""V2 review artifact construction.

Builds the ReviewArtifact shown to the user during review-before-commit.
"""

from __future__ import annotations

from typing import Any

from novelwriter.imports.v2.types import (
    ClassificationState,
    PlanningDocumentKind,
    ReviewArtifact,
    V2Envelope,
    ValidationResult,
)


def build_review_artifact(
    envelope: V2Envelope,
    validation: ValidationResult,
    synthesized_preview: str = "",
) -> ReviewArtifact:
    """Construct a ReviewArtifact from a parsed envelope and validation result.

    Parameters
    ----------
    envelope:
        The parsed V2 return-file envelope.
    validation:
        The validation/classification result.
    synthesized_preview:
        Pre-rendered preview of what will be committed (e.g. synthesized
        planning notes).
    """
    target = envelope.target_document
    target_summary = (
        f"{target.kind.value}: {target.label} "
        f"(template: {target.template_asset_id}, id: {target.document_id})"
    )

    return ReviewArtifact(
        target_summary=target_summary,
        result_status=envelope.result_status.value,
        parsed_fields=dict(envelope.fields),
        synthesized_preview=synthesized_preview,
        warnings=list(validation.warnings),
        open_questions=list(validation.open_questions),
        unmapped_source_material=list(validation.unmapped_material),
        validation_failures=list(validation.errors),
        classification=validation.classification,
    )
