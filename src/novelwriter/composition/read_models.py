from __future__ import annotations

from typing import Any


def compose_run_lookup_response(
    *,
    run: dict[str, Any],
    snapshot: dict[str, Any] | None,
    lookup_mode: str | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {**run, "snapshot": snapshot}
    if lookup_mode is not None:
        payload["lookup_mode"] = lookup_mode
    return payload


def compose_chapter_response(
    *,
    run_id: str,
    snapshot_id: str,
    project_id: str,
    chapter_id: str,
    packet_id: str,
    status: str,
    version_id: str | None,
    operation_receipt_id: str,
    initiated_at: str,
    completed_at: str,
    error: str | None,
    writing_studio_path: str | None,
) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "snapshot_id": snapshot_id,
        "project_id": project_id,
        "chapter_id": chapter_id,
        "packet_id": packet_id,
        "status": status,
        "version_id": version_id,
        "operation_receipt_id": operation_receipt_id,
        "initiated_at": initiated_at,
        "completed_at": completed_at,
        "error": error,
        "writing_studio_path": writing_studio_path,
    }
