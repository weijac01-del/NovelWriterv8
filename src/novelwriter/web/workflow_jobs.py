from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from novelwriter.golden_path import GoldenPathResult, GoldenPathRunner, PreparedSpecRun


def _session_path(checkpoint_dir: str, run_id: str) -> Path:
    return Path(checkpoint_dir) / f"golden-path-session-{run_id}.json"


def _workflow_state_path(checkpoint_dir: str, run_id: str) -> Path:
    return Path(checkpoint_dir) / f"workflow-state-{run_id}.json"


def _event_log_path(checkpoint_dir: str, run_id: str) -> Path:
    return Path(checkpoint_dir) / f"workflow-events-{run_id}.jsonl"


def _now() -> str:
    return datetime.now(tz=UTC).isoformat()


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _load_json_with_health(path: Path) -> tuple[dict[str, Any] | None, str]:
    if not path.exists():
        return None, "missing"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None, "unreadable"
    if not isinstance(payload, dict):
        return None, "invalid_root"
    return payload, "loaded"


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _append_event(
    checkpoint_dir: str, run_id: str, event_type: str, payload: dict[str, Any]
) -> None:
    event = {
        "event_type": event_type,
        "run_id": run_id,
        "timestamp": _now(),
        "payload": payload,
    }
    path = _event_log_path(checkpoint_dir, run_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")


def workflow_runtime_metadata(
    *,
    queue_mode: str | None,
    execution_mode: str,
    runtime_origin: str,
    seeded: bool = False,
    queue_error: str | None = None,
) -> dict[str, Any]:
    return {
        "queue_mode": queue_mode,
        "execution_mode": execution_mode,
        "runtime_origin": runtime_origin,
        "seeded": seeded,
        "degraded_fallback_active": (
            queue_mode == "degraded_threadpool" and execution_mode == "threadpool"
        ),
        "queue_error": queue_error,
    }


def _semantic_stages(result: GoldenPathResult) -> list[dict[str, Any]]:
    """Map pipeline-native stage IDs to user-facing semantic stages.

    Important: this mapping must use *actual* Golden Path stage identifiers,
    not guessed aliases, so workflow progress remains faithful to backend
    execution vocabulary.
    """
    stage_index = {stage.stage: stage for stage in result.stages}

    def status_for(*keys: str) -> str:
        for key in keys:
            stage = stage_index.get(key)
            if stage:
                if stage.status.value == "success":
                    return "completed"
                if stage.status.value == "failed":
                    return "failed"
                if stage.status.value == "running":
                    return "running"
        return "pending"

    stages = [
        {
            "id": "concepting",
            "label": "Concepting",
            "status": "completed",
            "summary": (
                "Concept generation, evaluation, and" " greenlight were completed before queueing."
            ),
        },
        {
            "id": "planning",
            "label": "Planning",
            "status": status_for("planning"),
            "summary": stage_index.get("planning").summary if stage_index.get("planning") else "",
        },
        {
            "id": "drafting",
            "label": "Drafting",
            "status": status_for("drafting", "continuity_update", "qa_evaluation"),
            "summary": stage_index.get("drafting").summary if stage_index.get("drafting") else "",
        },
        {
            "id": "revision",
            "label": "Revision",
            "status": status_for("revision"),
            "summary": stage_index.get("revision").summary if stage_index.get("revision") else "",
        },
        {
            "id": "export",
            "label": "Export",
            "status": status_for("export"),
            "summary": stage_index.get("export").summary if stage_index.get("export") else "",
        },
    ]
    return stages


def _workflow_payload(
    result: GoldenPathResult,
    *,
    job_id: str | None = None,
    queue_mode: str | None,
    execution_mode: str,
    runtime_origin: str,
    seeded: bool = False,
    queue_error: str | None = None,
) -> dict[str, Any]:
    """Build app-owned semantic workflow state.

    Queue/backend job state is execution infrastructure only. This payload is
    the user-facing product truth consumed by workstation surfaces.
    """
    stages = _semantic_stages(result)
    completed = sum(1 for stage in stages if stage["status"] == "completed")
    payload = {
        "run_id": result.run_id,
        "job_id": job_id,
        "updated_at": _now(),
        "status": "failed" if result.error else ("completed" if result.success else "running"),
        "semantic_stages": stages,
        "stage_completion": {"completed": completed, "total": len(stages)},
        "artifact_links": (
            [
                {
                    "label": "Locked Spec",
                    "artifact_id": result.spec_id,
                    "route": f"/artifacts/{result.spec_id}",
                }
            ]
            if result.spec_id
            else []
        ),
        "warnings": (
            []
            if result.qa_passed is not False
            else ["QA checks reported failures; revision was applied."]
        ),
        "next_required_action": (
            "Review exported artifacts and manuscript output."
            if result.success
            else "Inspect the failed stage and rerun after addressing issues."
        ),
    }
    payload.update(
        workflow_runtime_metadata(
            queue_mode=queue_mode,
            execution_mode=execution_mode,
            runtime_origin=runtime_origin,
            seeded=seeded,
            queue_error=queue_error,
        )
    )
    return payload


def execute_locked_spec_job(
    *,
    run_id: str,
    checkpoint_dir: str,
    output_dir: str,
    spec_run_payload: dict[str, Any],
    job_id: str | None = None,
    queue_mode: str | None = None,
    execution_mode: str = "unknown",
    runtime_origin: str = "golden_path_session",
    seeded: bool = False,
    queue_error: str | None = None,
) -> dict[str, Any]:
    """RQ job body: continue a Golden Path run from an approved + lockable spec."""
    runner = GoldenPathRunner(output_dir=Path(output_dir))
    spec_run = PreparedSpecRun.model_validate(spec_run_payload)

    state_path = _workflow_state_path(checkpoint_dir, run_id)
    existing_state, existing_state_health = _load_json_with_health(state_path)
    if existing_state_health in {"unreadable", "invalid_root"}:
        raise RuntimeError(
            "Workflow state is unreadable/invalid; refusing to proceed with non-authoritative state."
        )
    existing_state = existing_state or {}
    resolved_queue_mode = queue_mode if queue_mode is not None else existing_state.get("queue_mode")
    resolved_execution_mode = execution_mode or existing_state.get("execution_mode") or "unknown"
    resolved_runtime_origin = (
        runtime_origin or existing_state.get("runtime_origin") or "golden_path_session"
    )
    resolved_seeded = seeded or bool(existing_state.get("seeded"))
    resolved_queue_error = (
        queue_error if queue_error is not None else existing_state.get("queue_error")
    )

    def _persist_progress(progress_result: GoldenPathResult) -> None:
        payload = _workflow_payload(
            progress_result,
            job_id=job_id,
            queue_mode=resolved_queue_mode,
            execution_mode=resolved_execution_mode,
            runtime_origin=resolved_runtime_origin,
            seeded=resolved_seeded,
            queue_error=resolved_queue_error,
        )
        _write_json(state_path, payload)
        _append_event(checkpoint_dir, run_id, "workflow_progress", payload)

        session_path = _session_path(checkpoint_dir, run_id)
        session, session_health = _load_json_with_health(session_path)
        if session is None:
            raise RuntimeError(f"Session state for {run_id} is unavailable ({session_health}); refusing to fabricate session authority.")
        session["status"] = "running"
        session["updated_at"] = _now()
        session["result"] = progress_result.model_dump(mode="json")
        session["session_state_health"] = session_health
        payload["workflow_state_health"] = existing_state_health
        _write_json(session_path, session)

    result = runner.complete_from_locked_spec(spec_run, progress_callback=_persist_progress)
    final_payload = _workflow_payload(
        result,
        job_id=job_id,
        queue_mode=resolved_queue_mode,
        execution_mode=resolved_execution_mode,
        runtime_origin=resolved_runtime_origin,
        seeded=resolved_seeded,
        queue_error=resolved_queue_error,
    )
    _write_json(state_path, final_payload)
    _append_event(checkpoint_dir, run_id, "workflow_completed", final_payload)

    session_path = _session_path(checkpoint_dir, run_id)
    session, session_health = _load_json_with_health(session_path)
    if session is None:
        raise RuntimeError(f"Session state for {run_id} is unavailable ({session_health}); refusing to fabricate session authority.")
    session["status"] = "completed" if result.success else "failed"
    session["updated_at"] = _now()
    session["result"] = result.model_dump(mode="json")
    session["session_state_health"] = session_health
    final_payload["workflow_state_health"] = existing_state_health
    _write_json(session_path, session)

    return {"run_id": run_id, "success": result.success, "status": final_payload["status"]}
