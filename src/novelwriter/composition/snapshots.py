from __future__ import annotations

from typing import Any

from novelwriter.composition.contracts import (
    COMPOSITION_OPERATION_FAMILY,
    COMPOSITION_INITIATOR,
    COMPOSITION_SNAPSHOT_DOCUMENT_TYPE,
)


def build_snapshot_record(
    *,
    snapshot_id: str,
    project_id: str,
    chapter_id: str,
    created_at: str,
    blueprint_revision_id: str | None,
    planning_packet_revision_id: str | None,
    workflow_mode: str | None,
    pack_references: dict[str, str],
    operation_family: str = COMPOSITION_OPERATION_FAMILY,
    upstream_versions: dict[str, str] | None = None,
) -> dict[str, Any]:
    return {
        "document_type": COMPOSITION_SNAPSHOT_DOCUMENT_TYPE,
        "snapshot_id": snapshot_id,
        "project_id": project_id,
        "chapter_id": chapter_id,
        "created_at": created_at,
        "initiated_by": COMPOSITION_INITIATOR,
        "blueprint_revision_id": blueprint_revision_id,
        "planning_packet_revision_id": planning_packet_revision_id,
        "workflow_mode": workflow_mode,
        "pack_references": pack_references,
        "upstream_versions": dict(upstream_versions or {}),
        "description": (
            f"Snapshot for {operation_family} on chapter {chapter_id} in project {project_id}."
        ),
    }
