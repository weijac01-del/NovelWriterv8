"""Sequence Notes ERC → IAC mapper and note synthesis.

Maps the Sequence Notes ERC into a single ``notes`` body.
"""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from novelwriter.imports.v2.types import (
    ImportError,
    ImportErrorSeverity,
    SequenceNotesERC,
)


def synthesize_notes(erc: SequenceNotesERC) -> str:
    """Synthesize a notes body from Sequence Notes ERC fields."""
    sections: list[str] = []

    if erc.sequence_scope:
        sections.append(f"Sequence Scope\n{erc.sequence_scope}")

    if erc.ordering_logic:
        sections.append(f"Ordering Logic\n{erc.ordering_logic}")

    if erc.causality_and_escalation:
        sections.append(f"Causality and Escalation\n{erc.causality_and_escalation}")

    if erc.planned_changes:
        sections.append(f"Planned Changes\n{erc.planned_changes}")

    if erc.weak_links:
        sections.append(f"Weak Links\n{erc.weak_links}")

    if erc.redundancy_drag_risks:
        sections.append(f"Redundancy / Drag Risks\n{erc.redundancy_drag_risks}")

    return "\n\n".join(sections)


def parse_sequence_notes_erc(fields: dict[str, Any]) -> SequenceNotesERC:
    """Parse raw fields into a SequenceNotesERC model."""
    try:
        return SequenceNotesERC.model_validate(fields)
    except ValidationError as exc:
        raise ValueError(f"Sequence Notes ERC validation failed: {exc}") from exc


def map_sequence_notes(fields: dict[str, Any]) -> dict[str, str]:
    """Map Sequence Notes ERC fields to the IAC-writable surface.

    Returns a dict with a single ``notes`` key.
    """
    erc = parse_sequence_notes_erc(fields)
    return {
        "notes": synthesize_notes(erc),
    }


def check_sequence_notes_semantics(fields: dict[str, Any]) -> list[ImportError]:
    """Semantic-sufficiency checker for Sequence Notes."""
    errors: list[ImportError] = []

    sequence_scope = fields.get("sequence_scope", "")
    if isinstance(sequence_scope, str) and sequence_scope.strip():
        words = sequence_scope.strip().split()
        if len(words) < 3:
            errors.append(
                ImportError(
                    error_code="shallow_sequence_scope",
                    message="Sequence scope appears too brief.",
                    field_path="sequence_scope",
                    severity=ImportErrorSeverity.warning,
                )
            )

    return errors
