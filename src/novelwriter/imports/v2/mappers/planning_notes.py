"""Planning Notes ERC → IAC mapper and note synthesis.

Maps the Planning Notes ERC into a single ``notes`` body.
"""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from novelwriter.imports.v2.types import (
    ImportError,
    ImportErrorSeverity,
    PlanningNotesERC,
)


def synthesize_notes(erc: PlanningNotesERC) -> str:
    """Synthesize a notes body from Planning Notes ERC fields."""
    sections: list[str] = []

    if erc.note_context:
        sections.append(f"Note Context\n{erc.note_context}")

    if erc.note_content:
        sections.append(f"Note Content\n{erc.note_content}")

    if erc.linked_scope:
        sections.append(f"Linked Scope\n{erc.linked_scope}")

    if erc.downstream_action:
        sections.append(f"Downstream Action\n{erc.downstream_action}")

    if erc.working_answer:
        sections.append(f"Working Answer\n{erc.working_answer}")

    return "\n\n".join(sections)


def parse_planning_notes_erc(fields: dict[str, Any]) -> PlanningNotesERC:
    """Parse raw fields into a PlanningNotesERC model."""
    try:
        return PlanningNotesERC.model_validate(fields)
    except ValidationError as exc:
        raise ValueError(f"Planning Notes ERC validation failed: {exc}") from exc


def map_planning_notes(fields: dict[str, Any]) -> dict[str, str]:
    """Map Planning Notes ERC fields to the IAC-writable surface.

    Returns a dict with a single ``notes`` key.
    """
    erc = parse_planning_notes_erc(fields)
    return {
        "notes": synthesize_notes(erc),
    }


def check_planning_notes_semantics(fields: dict[str, Any]) -> list[ImportError]:
    """Semantic-sufficiency checker for Planning Notes."""
    errors: list[ImportError] = []

    note_content = fields.get("note_content", "")
    if isinstance(note_content, str) and note_content.strip():
        words = note_content.strip().split()
        if len(words) < 3:
            errors.append(
                ImportError(
                    error_code="shallow_note_content",
                    message="Note content appears too brief to be actionable.",
                    field_path="note_content",
                    severity=ImportErrorSeverity.warning,
                )
            )

    return errors
