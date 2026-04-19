"""Scene Card ERC → IAC mapper and note synthesis.

Maps the Scene Card ERC into the live-writable fields:
``title``, ``pov``, ``structure_role``, ``target_words``, and ``notes``
(synthesized from rich scene-planning content).
"""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from novelwriter.imports.v2.types import (
    ImportError,
    ImportErrorSeverity,
    SceneCardERC,
)


def synthesize_notes(erc: SceneCardERC) -> str:
    """Synthesize a notes body from rich Scene Card ERC fields."""
    sections: list[str] = []

    if erc.scene_identity:
        sections.append(f"Scene Identity\n{erc.scene_identity}")

    if erc.pressure_conflict:
        sections.append(f"Pressure / Conflict\n{erc.pressure_conflict}")

    if erc.turn_reveal:
        sections.append(f"Turn / Reveal\n{erc.turn_reveal}")

    if erc.continuity_handoff:
        sections.append(f"Continuity Handoff\n{erc.continuity_handoff}")

    if erc.scene_mode_cues:
        sections.append(f"Scene Mode Cues\n{erc.scene_mode_cues}")

    if erc.sensory_subtext_cues:
        sections.append(f"Sensory / Subtext Cues\n{erc.sensory_subtext_cues}")

    return "\n\n".join(sections)


def _coerce_target_words(raw: Any) -> int | None:
    """Coerce target_words to int, returning None if unclear."""
    if raw is None:
        return None
    if isinstance(raw, int):
        return raw if raw > 0 else None
    if isinstance(raw, str):
        cleaned = raw.strip().replace(",", "")
        if cleaned.isdigit():
            val = int(cleaned)
            return val if val > 0 else None
    return None


def parse_scene_card_erc(fields: dict[str, Any]) -> SceneCardERC:
    """Parse raw fields into a SceneCardERC model."""
    try:
        return SceneCardERC.model_validate(fields)
    except ValidationError as exc:
        raise ValueError(f"Scene Card ERC validation failed: {exc}") from exc


def map_scene_card(fields: dict[str, Any]) -> dict[str, Any]:
    """Map Scene Card ERC fields to the IAC-writable surface.

    Returns a dict with ``title``, ``pov``, ``structure_role``,
    ``target_words``, and ``notes``.

    Uncertain scalar fields are set to empty/None — the importer must
    not overwrite existing values with guessed data.
    """
    erc = parse_scene_card_erc(fields)
    target_words = _coerce_target_words(erc.target_words)

    return {
        "title": erc.title,
        "pov": erc.pov,
        "structure_role": erc.structure_role,
        "target_words": target_words,
        "notes": synthesize_notes(erc),
    }


def check_scene_card_semantics(fields: dict[str, Any]) -> list[ImportError]:
    """Semantic-sufficiency checker for Scene Cards."""
    errors: list[ImportError] = []

    # target_words should be numeric if present
    raw_tw = fields.get("target_words")
    if raw_tw is not None and not isinstance(raw_tw, int):
        if isinstance(raw_tw, str) and not raw_tw.strip().replace(",", "").isdigit():
            errors.append(
                ImportError(
                    error_code="field_type_error",
                    message=f"target_words must be a positive integer, got: {raw_tw!r}",
                    field_path="target_words",
                    severity=ImportErrorSeverity.error,
                )
            )

    return errors
