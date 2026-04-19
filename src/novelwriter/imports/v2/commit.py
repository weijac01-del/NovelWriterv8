"""V2 IAC-validated commit layer.

Validates the import result against the IAC and writes only the allowed
live-writable fields to the selected Planning Studio target.
"""

from __future__ import annotations

from typing import Any

from novelwriter.imports.v2.types import (
    ClassificationState,
    PlanningDocumentKind,
    V2Envelope,
    ValidationResult,
)


class CommitResult:
    """Outcome of a commit attempt."""

    def __init__(
        self,
        success: bool,
        committed_fields: dict[str, Any] | None = None,
        error: str | None = None,
    ):
        self.success = success
        self.committed_fields = committed_fields or {}
        self.error = error

    def __repr__(self) -> str:
        if self.success:
            return f"CommitResult(success=True, fields={list(self.committed_fields)})"
        return f"CommitResult(success=False, error={self.error!r})"


def validate_commit_allowed(
    validation: ValidationResult,
) -> str | None:
    """Check whether commit should be allowed.

    Returns ``None`` if commit is allowed, or an error message if blocked.
    Only acceptable results can be committed.
    """
    if validation.classification != ClassificationState.acceptable:
        return (
            f"Cannot commit: classification is '{validation.classification.value}'. "
            "Only results classified as 'acceptable' can be committed."
        )
    return None


def prepare_commit_payload(
    kind: PlanningDocumentKind,
    envelope: V2Envelope,
    mapped_fields: dict[str, Any],
) -> dict[str, Any]:
    """Build the bounded commit payload for the given document kind.

    Parameters
    ----------
    kind:
        Target document kind.
    envelope:
        The parsed V2 envelope.
    mapped_fields:
        Fields already mapped by the per-kind IAC mapper (e.g. title,
        synthesized planning_notes).

    Returns the payload dict ready for the save-path API call.
    """
    # Only pass through mapped fields — never raw ERC fields
    return dict(mapped_fields)
