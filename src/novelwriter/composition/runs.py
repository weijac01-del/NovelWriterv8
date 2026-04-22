from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Callable

from fastapi import HTTPException

from novelwriter.composition.contracts import (
    BATCH_REFRESH_OPERATION_FAMILY,
    BATCH_REFRESH_RUN_DOCUMENT_TYPE,
    BATCH_REFRESH_TARGET_DOCUMENT_TYPE,
    COMPOSITION_OPERATION_FAMILY,
    COMPOSITION_RUN_DOCUMENT_TYPE,
)


def next_compose_seq(artifact_dir: Path, project_id: str, chapter_id: str) -> int:
    prefix = f"CRUN-{project_id}-{chapter_id}-"
    return len(list(artifact_dir.glob(f"{prefix}*.json"))) + 1


def build_running_run_record(
    *,
    run_id: str,
    snapshot_id: str,
    project_id: str,
    chapter_id: str,
    packet_id: str,
    receipt_id: str,
    initiated_at: str,
    operation_family: str = COMPOSITION_OPERATION_FAMILY,
) -> dict[str, Any]:
    return {
        "document_type": COMPOSITION_RUN_DOCUMENT_TYPE,
        "run_id": run_id,
        "snapshot_id": snapshot_id,
        "project_id": project_id,
        "chapter_id": chapter_id,
        "packet_id": packet_id,
        "operation_family": operation_family,
        "status": "running",
        "version_id": None,
        "operation_receipt_id": receipt_id,
        "initiated_at": initiated_at,
        "completed_at": None,
        "error": None,
        "writing_studio_path": None,
    }


def build_terminal_run_record(
    *,
    running_record: dict[str, Any],
    status: str,
    version_id: str | None,
    completed_at: str,
    error: str | None,
    writing_studio_path: str | None,
) -> dict[str, Any]:
    return {
        **running_record,
        "status": status,
        "version_id": version_id,
        "completed_at": completed_at,
        "error": error,
        "writing_studio_path": writing_studio_path,
    }


def load_run_record(
    *,
    run_id: str,
    project_id: str,
    artifact_path: Callable[[str], Path],
    load_classified_json: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    path = artifact_path(run_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Composition run not found.")
    record = load_classified_json(path, allow_non_live=False, context=f"Composition run {run_id}")
    if record.get("document_type") != COMPOSITION_RUN_DOCUMENT_TYPE:
        raise HTTPException(status_code=404, detail="Composition run not found.")
    if record.get("project_id") != project_id:
        raise HTTPException(
            status_code=403, detail="Composition run does not belong to this project."
        )
    return record


def list_runs_for_chapter(
    *,
    artifact_dir: Path,
    project_id: str,
    chapter_id: str,
    load_classified_json: Callable[..., dict[str, Any]],
) -> list[dict[str, Any]]:
    prefix = f"CRUN-{project_id}-{chapter_id}-"
    records: list[tuple[int, dict[str, Any]]] = []
    for path in artifact_dir.glob(f"{prefix}*.json"):
        run_id = path.stem
        seq_match = re.fullmatch(rf"{re.escape(prefix)}(\d+)", run_id)
        if not seq_match:
            continue
        try:
            record = load_classified_json(
                path,
                allow_non_live=False,
                context=f"Composition run {run_id}",
            )
        except Exception:
            continue
        if (
            record.get("document_type") == COMPOSITION_RUN_DOCUMENT_TYPE
            and record.get("project_id") == project_id
            and record.get("chapter_id") == chapter_id
        ):
            records.append((int(seq_match.group(1)), record))
    records.sort(key=lambda item: item[0])
    return [record for _, record in records]


def chapter_active_or_latest_run(
    *,
    artifact_dir: Path,
    project_id: str,
    chapter_id: str,
    load_classified_json: Callable[..., dict[str, Any]],
) -> dict[str, Any] | None:
    runs = list_runs_for_chapter(
        artifact_dir=artifact_dir,
        project_id=project_id,
        chapter_id=chapter_id,
        load_classified_json=load_classified_json,
    )
    if not runs:
        return None
    running = [run for run in runs if run.get("status") == "running"]
    if running:
        return running[-1]
    return runs[-1]


def next_batch_refresh_seq(artifact_dir: Path, project_id: str) -> int:
    prefix = f"BRRUN-{project_id}-"
    return len(list(artifact_dir.glob(f"{prefix}*.json"))) + 1


def build_batch_refresh_run_record(
    *,
    run_id: str,
    project_id: str,
    status: str,
    initiated_at: str,
    requested_chapter_ids: list[str],
    snapshot_id: str | None = None,
    requested_packet_ids: list[str] | None = None,
    target_ids: list[str] | None = None,
    completed_at: str | None = None,
    successful_targets: list[str] | None = None,
    failed_targets: list[str] | None = None,
    writing_studio_path: str | None = None,
) -> dict[str, Any]:
    successful = list(successful_targets or [])
    failed = list(failed_targets or [])
    return {
        "document_type": BATCH_REFRESH_RUN_DOCUMENT_TYPE,
        "run_id": run_id,
        "snapshot_id": snapshot_id,
        "project_id": project_id,
        "operation_family": BATCH_REFRESH_OPERATION_FAMILY,
        "status": status,
        "initiated_at": initiated_at,
        "completed_at": completed_at,
        "requested_chapter_ids": list(requested_chapter_ids),
        "requested_packet_ids": list(requested_packet_ids or []),
        "target_ids": list(target_ids or []),
        "target_count": len(requested_chapter_ids),
        "succeeded_count": len(successful),
        "failed_count": len(failed),
        "successful_targets": successful,
        "failed_targets": failed,
        "writing_studio_path": writing_studio_path,
    }


def build_batch_refresh_target_record(
    *,
    target_id: str,
    run_id: str,
    project_id: str,
    requested_order_index: int,
    chapter_id: str,
    packet_id: str | None,
    status: str,
    prior_version_id: str | None = None,
    compare_version_id: str | None = None,
    version_id: str | None = None,
    operation_receipt_id: str | None = None,
    writing_studio_path: str | None = None,
    error: str | None = None,
) -> dict[str, Any]:
    return {
        "document_type": BATCH_REFRESH_TARGET_DOCUMENT_TYPE,
        "target_id": target_id,
        "run_id": run_id,
        "project_id": project_id,
        "requested_order_index": requested_order_index,
        "chapter_id": chapter_id,
        "packet_id": packet_id,
        "status": status,
        "version_id": version_id,
        "operation_receipt_id": operation_receipt_id,
        "prior_version_id": prior_version_id,
        "compare_version_id": compare_version_id,
        "writing_studio_path": writing_studio_path,
        "error": error,
    }


def load_batch_refresh_run_record(
    *,
    run_id: str,
    project_id: str,
    artifact_path: Callable[[str], Path],
    load_classified_json: Callable[..., dict[str, Any]],
) -> dict[str, Any]:
    path = artifact_path(run_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Batch refresh run not found.")
    record = load_classified_json(
        path, allow_non_live=False, context=f"Batch refresh run {run_id}"
    )
    if record.get("document_type") != BATCH_REFRESH_RUN_DOCUMENT_TYPE:
        raise HTTPException(status_code=404, detail="Batch refresh run not found.")
    if record.get("project_id") != project_id:
        raise HTTPException(
            status_code=403, detail="Batch refresh run does not belong to this project."
        )
    return record


def list_batch_refresh_runs_for_project(
    *,
    artifact_dir: Path,
    project_id: str,
    load_classified_json: Callable[..., dict[str, Any]],
) -> list[dict[str, Any]]:
    """List all batch refresh runs for a project, sorted by sequence number."""
    prefix = f"BRRUN-{project_id}-"
    records: list[tuple[int, dict[str, Any]]] = []
    for path in artifact_dir.glob(f"{prefix}*.json"):
        run_id = path.stem
        seq_match = re.fullmatch(rf"{re.escape(prefix)}(\d+)", run_id)
        if not seq_match:
            continue
        try:
            record = load_classified_json(
                path,
                allow_non_live=False,
                context=f"Batch refresh run {run_id}",
            )
        except Exception:
            continue
        if (
            record.get("document_type") == BATCH_REFRESH_RUN_DOCUMENT_TYPE
            and record.get("project_id") == project_id
        ):
            records.append((int(seq_match.group(1)), record))
    records.sort(key=lambda item: item[0])
    return [record for _, record in records]


def project_active_or_latest_batch_refresh_run(
    *,
    artifact_dir: Path,
    project_id: str,
    load_classified_json: Callable[..., dict[str, Any]],
) -> dict[str, Any] | None:
    """Return the currently running batch refresh run, or the latest terminal run.

    Follows the same pattern as chapter_active_or_latest_run for consistency.
    """
    runs = list_batch_refresh_runs_for_project(
        artifact_dir=artifact_dir,
        project_id=project_id,
        load_classified_json=load_classified_json,
    )
    if not runs:
        return None
    running = [run for run in runs if run.get("status") == "running"]
    if running:
        return running[-1]
    return runs[-1]


def list_batch_refresh_targets_for_run(
    *,
    artifact_path: Callable[[str], Path],
    parent_run_id: str,
    project_id: str,
    target_ids: list[str],
    run_id: str,
    load_classified_json: Callable[..., dict[str, Any]],
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for expected_index, target_id in enumerate(target_ids):
        path = artifact_path(target_id)
        if not path.exists():
            raise HTTPException(
                status_code=500,
                detail=f"Batch refresh target artifact missing for target_id {target_id}.",
            )
        try:
            record = load_classified_json(
                path,
                allow_non_live=False,
                context=f"Batch refresh target {target_id}",
            )
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail=f"Batch refresh target {target_id} could not be loaded: {exc}",
            ) from exc

        if record.get("document_type") != BATCH_REFRESH_TARGET_DOCUMENT_TYPE:
            raise HTTPException(
                status_code=500,
                detail=f"Batch refresh target {target_id} has invalid document_type.",
            )
        if record.get("target_id") != target_id:
            raise HTTPException(
                status_code=500,
                detail=f"Batch refresh target {target_id} has mismatched target_id payload.",
            )
        if record.get("run_id") != parent_run_id or run_id != parent_run_id:
            raise HTTPException(
                status_code=500,
                detail=f"Batch refresh target {target_id} does not belong to run {parent_run_id}.",
            )
        if record.get("project_id") != project_id:
            raise HTTPException(
                status_code=500,
                detail=f"Batch refresh target {target_id} does not belong to project {project_id}.",
            )
        if int(record.get("requested_order_index", -1)) != expected_index:
            raise HTTPException(
                status_code=500,
                detail=(
                    f"Batch refresh target {target_id} has inconsistent requested_order_index "
                    f"(expected {expected_index})."
                ),
            )
        records.append(record)
    return records
