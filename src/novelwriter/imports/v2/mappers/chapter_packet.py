"""Chapter Packet ERC → IAC mapper and note synthesis.

Maps the rich Chapter Packet ERC into the live-writable fields:
``title`` and ``planning_notes`` (synthesized from ERC fields).
"""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from novelwriter.imports.v2.types import (
    ChapterPacketERC,
    ImportError,
    ImportErrorSeverity,
    PlannedScene,
)


def _format_scene(idx: int, scene: PlannedScene) -> str:
    """Format one scene entry for planning-notes synthesis."""
    parts = [scene.scene_label or f"Scene {idx}"]
    if scene.pov:
        parts.append(f"POV: {scene.pov}")
    if scene.scene_job:
        parts.append(f"Job: {scene.scene_job}")
    if scene.pressure_source:
        parts.append(f"Pressure: {scene.pressure_source}")
    if scene.turn_or_reveal:
        parts.append(f"Turn: {scene.turn_or_reveal}")
    if scene.exit_state:
        parts.append(f"Exit: {scene.exit_state}")
    return f"{idx}. " + " — ".join(parts)


def synthesize_planning_notes(erc: ChapterPacketERC) -> str:
    """Synthesize a deterministic planning-notes body from the Chapter Packet ERC.

    Follows the canonical synthesis structure defined in spec §13A.4.
    """
    sections: list[str] = []

    if erc.chapter_job:
        sections.append(f"Chapter Job\n{erc.chapter_job}")

    if erc.opening_state:
        sections.append(f"Opening State\n{erc.opening_state}")

    if erc.closing_state:
        sections.append(f"Closing State\n{erc.closing_state}")

    if erc.irreversible_change:
        sections.append(f"Irreversible Change\n{erc.irreversible_change}")

    if erc.chapter_end_pull:
        sections.append(f"Chapter-End Pull\n{erc.chapter_end_pull}")

    if erc.planned_scenes:
        scene_lines = [_format_scene(i + 1, s) for i, s in enumerate(erc.planned_scenes)]
        sections.append("Planned Scenes\n" + "\n".join(scene_lines))

    if erc.goal_conflict_chain:
        sections.append(f"Goal / Conflict Chain\n{erc.goal_conflict_chain}")

    if erc.continuity_checks:
        checks = "\n".join(f"- {item}" for item in erc.continuity_checks)
        sections.append(f"Continuity Checks\n{checks}")

    if erc.writing_studio_emphasis:
        sections.append(f"Writing Studio Emphasis\n{erc.writing_studio_emphasis}")

    return "\n\n".join(sections)


def parse_chapter_packet_erc(fields: dict[str, Any]) -> ChapterPacketERC:
    """Parse raw fields into a ChapterPacketERC model.

    Raises ``ValueError`` on validation failure.
    """
    try:
        return ChapterPacketERC.model_validate(fields)
    except ValidationError as exc:
        raise ValueError(f"Chapter Packet ERC validation failed: {exc}") from exc


def map_chapter_packet(fields: dict[str, Any]) -> dict[str, str]:
    """Map Chapter Packet ERC fields to the IAC-writable surface.

    Returns a dict with ``title`` and ``planning_notes``.
    """
    erc = parse_chapter_packet_erc(fields)
    return {
        "title": erc.title,
        "planning_notes": synthesize_planning_notes(erc),
    }


def check_chapter_packet_semantics(fields: dict[str, Any]) -> list[ImportError]:
    """Semantic-sufficiency checker for Chapter Packets.

    Returns a list of import errors for issues that don't prevent parsing
    but indicate incomplete, shallow, or type-invalid content.
    """
    errors: list[ImportError] = []

    # Type checks — wrong types are hard errors (malformed)
    title = fields.get("title")
    if title is not None and not isinstance(title, str):
        errors.append(
            ImportError(
                error_code="field_type_error",
                message=f"Field 'title' must be a string, got {type(title).__name__}.",
                field_path="title",
                severity=ImportErrorSeverity.error,
            )
        )

    chapter_job = fields.get("chapter_job")
    if chapter_job is not None and not isinstance(chapter_job, str):
        errors.append(
            ImportError(
                error_code="field_type_error",
                message=f"Field 'chapter_job' must be a string, got {type(chapter_job).__name__}.",
                field_path="chapter_job",
                severity=ImportErrorSeverity.error,
            )
        )

    planned_scenes = fields.get("planned_scenes")
    if planned_scenes is not None and not isinstance(planned_scenes, list):
        errors.append(
            ImportError(
                error_code="field_type_error",
                message=(
                    f"Field 'planned_scenes' must be a list, "
                    f"got {type(planned_scenes).__name__}."
                ),
                field_path="planned_scenes",
                severity=ImportErrorSeverity.error,
            )
        )

    # Semantic checks (warnings only — these don't block commit)
    scenes = fields.get("planned_scenes", [])
    if isinstance(scenes, list) and len(scenes) > 0:
        for i, scene in enumerate(scenes):
            if isinstance(scene, dict):
                if not scene.get("scene_label") and not scene.get("scene_job"):
                    errors.append(
                        ImportError(
                            error_code="shallow_scene",
                            message=f"Scene {i + 1} has no label or job description.",
                            field_path=f"planned_scenes[{i}]",
                            severity=ImportErrorSeverity.warning,
                        )
                    )

    # chapter_job must have enough substance to be actionable (hard error)
    if isinstance(chapter_job, str) and chapter_job.strip():
        words = chapter_job.strip().split()
        if len(words) < 5:
            errors.append(
                ImportError(
                    error_code="shallow_chapter_job",
                    message=(
                        "Chapter job description is too brief to be actionable "
                        "(fewer than 5 words)."
                    ),
                    field_path="chapter_job",
                    severity=ImportErrorSeverity.error,
                )
            )

    return errors


# Register semantic checker for the live classifier path
def _register_checkers() -> None:
    from novelwriter.imports.v2.classifier import register_semantic_checker
    from novelwriter.imports.v2.types import PlanningDocumentKind
    register_semantic_checker(PlanningDocumentKind.chapter_packet, check_chapter_packet_semantics)


_register_checkers()