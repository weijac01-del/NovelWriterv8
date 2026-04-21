from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Callable

from fastapi import HTTPException

from novelwriter.composition.contracts import (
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
