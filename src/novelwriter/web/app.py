from __future__ import annotations

import json
import mimetypes
import os
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from difflib import unified_diff
from pathlib import Path
from typing import Any
from urllib.parse import quote

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from novelwriter.artifacts import EvalReport
from novelwriter.editorial import ContextBundleInspector, RunInspector
from novelwriter.eval_engine import BenchmarkFixtures, EvalHarness, EvaluatorRegistry
from novelwriter.models import NovelSpec
from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
from novelwriter.providers import MockProvider, ProviderRegistry
from novelwriter.web.workflow_jobs import execute_locked_spec_job

try:
    from redis import Redis
    from rq import Queue
except Exception:  # pragma: no cover - optional dependency guard
    Redis = None
    Queue = None

REPO_ROOT = Path(__file__).resolve().parents[3]
CHECKPOINT_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "checkpoints"
EDITORIAL_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "editorial"
BENCHMARK_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "benchmarks"
ARTIFACT_DIR = REPO_ROOT / "pipeline" / "06_EXPORTS" / "artifacts"
WEB_STATIC_DIR = Path(__file__).resolve().parent / "static"
FRONTEND_DIST_DIR = REPO_ROOT / "frontend" / "dist"
EXAMPLE_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE" / "schemas" / "examples"
ARTIFACT_METADATA_FIELDS = {
    "lock_owner",
    "lock_reason",
    "lock_updated_at",
    "revision_id",
    "parent_revision",
    "revision_history",
    "updated_by",
    "updated_at",
}
MANUSCRIPT_ARTIFACT_TYPES = {"chapter_draft", "scene_draft", "manuscript"}


def _library_ids(path: Path, prefix: str) -> list[str]:
    if not path.exists():
        return []
    values = []
    for entry in sorted(path.glob(f"{prefix}_*.md")):
        stem = entry.stem
        values.append(stem.upper().replace("_", "-"))
    return values


def _interim_story_framework_values() -> list[str]:
    """
    INTERIM framework registry seam.

    This list is intentionally isolated from `_artifact_editor_profile()` so we can
    migrate to a canonical spec-framework registry once one exists in repo assets.
    """
    return ["3-act", "4-act", "hero-journey", "save-the-cat", "snowflake"]


class RunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pipeline: str = Field(default="full", pattern="^(full|chapter|repair|benchmark)$")
    project_id: str = "PROJ-001"
    resume_from: str | None = None


class GoldenPathRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seed_idea: str = Field(min_length=10)
    title: str = "Untitled Novel"
    genre: str = "Literary Fiction"
    chapter_count: int = Field(default=12, ge=3, le=60)
    target_word_count: int = Field(default=60000, ge=10000, le=200000)
    enable_revision: bool = False
    max_revision_cycles: int = Field(default=3, ge=1, le=10)
    use_ai_spec_builder: bool = False
    enable_enhanced_qa: bool = False
    narrative_pass_threshold: float = Field(default=0.6, ge=0.0, le=1.0)


class GoldenPathGreenlightRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    concept_id: str


class GoldenPathSessionState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    status: str
    created_at: str
    updated_at: str
    prepared: dict
    spec_review: dict | None = None
    result: dict | None = None


class PlanningBoardReorderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chapter_ids: list[str]
    selected_chapter_id: str | None = None
    board_id: str | None = None


class PlanningBoardCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    variant_key: str = Field(default="default", min_length=1, max_length=64)
    branch_label: str | None = None


class EvalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_id: str = "TARGET-001"
    content: str


class ContextSummaryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bundle_json: str


class ArtifactSaveRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    payload: dict
    editor: str = "control-plane"
    parent_revision: str | None = None
    create_revision: bool = False
    revision_note: str | None = None


class ArtifactLockRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    editor: str = "control-plane"
    reason: str | None = None


class BinderRenameRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    node_id: str
    title: str = Field(min_length=1, max_length=200)


class BinderReorderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    parent_id: str
    ordered_ids: list[str]
    sorted_mode: bool = False
    filtered_mode: bool = False


class PlanningRowUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    structure_role: str | None = None
    pov: str | None = None
    target_words: int | None = Field(default=None, ge=0)
    status: str | None = None
    notes: str | None = None


class PlanningReorderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ordered_ids: list[str]
    sorted_mode: bool = False
    filtered_mode: bool = False


def _build_lock_success_response(artifact: dict) -> dict:
    lock = {
        "status": "locked",
        "locked_by": artifact.get("lock_owner"),
        "locked_at": artifact.get("lock_updated_at"),
    }
    return {
        "ok": True,
        "artifact": artifact,
        "lock": lock,
    }


def _lock_state(artifact: dict) -> dict:
    return {
        "status": artifact.get("lock_status", "unlocked"),
        "locked_by": artifact.get("lock_owner"),
        "locked_at": artifact.get("lock_updated_at"),
    }


def _lock_payload(
    artifact_id: str,
    artifact: dict,
    request: ArtifactLockRequest,
) -> dict:
    lock_owner = artifact.get("lock_owner")
    if artifact.get("lock_status") == "locked" and lock_owner and lock_owner != request.editor:
        raise HTTPException(status_code=409, detail="Artifact is already locked by another editor.")
    if artifact.get("lock_status") != "locked" or not lock_owner:
        _apply_lock_metadata(artifact, request.editor, request.reason, "locked")
        _write_json(_artifact_path(artifact_id), artifact)
    return _build_lock_success_response(artifact)


def _new_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _golden_path_session_path(run_id: str) -> Path:
    return CHECKPOINT_DIR / f"golden-path-session-{run_id}.json"


def _workflow_state_path(run_id: str) -> Path:
    return CHECKPOINT_DIR / f"workflow-state-{run_id}.json"


def _workflow_event_path(run_id: str) -> Path:
    return CHECKPOINT_DIR / f"workflow-events-{run_id}.jsonl"


def _planning_state_path(run_id: str) -> Path:
    # Legacy path retained for migration from older run-scoped planning state.
    return CHECKPOINT_DIR / f"planning-state-{run_id}.json"


def _save_golden_path_session(session: GoldenPathSessionState) -> None:
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    _golden_path_session_path(session.run_id).write_text(
        session.model_dump_json(indent=2),
        encoding="utf-8",
    )


def _load_golden_path_session(run_id: str) -> GoldenPathSessionState:
    path = _golden_path_session_path(run_id)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Golden Path run not found")
    return GoldenPathSessionState.model_validate_json(path.read_text(encoding="utf-8"))


def _golden_path_planning_summary(result: dict) -> dict | None:
    planning = result.get("planning") if result else None
    if not planning:
        return None
    chapter_outlines = planning.get("chapter_outlines", [])
    return {
        "spec_id": planning.get("spec_id"),
        "arc_summary": planning.get("arc_summary"),
        "total_planned_words": planning.get("total_planned_words"),
        "chapter_count": len(chapter_outlines),
        "narrative_beats": planning.get("narrative_beats", []),
        "chapters": [
            {
                "chapter_id": outline.get("chapter_id"),
                "chapter_number": outline.get("chapter_number"),
                "title": outline.get("title"),
                "summary": outline.get("summary"),
                "pov_character": outline.get("pov_character"),
                "word_count_target": outline.get("word_count_target"),
                "key_events": outline.get("key_events", []),
                "emotional_arc": outline.get("emotional_arc"),
            }
            for outline in chapter_outlines
        ],
    }


def _extract_planning_chapters(session: GoldenPathSessionState) -> list[dict]:
    result = session.result or {}
    planning = result.get("planning") or {}
    chapters = planning.get("chapter_outlines", [])
    return [
        {
            "chapter_id": chapter.get("chapter_id"),
            "chapter_number": chapter.get("chapter_number"),
            "title": chapter.get("title"),
            "summary": chapter.get("summary"),
            "pov_character": chapter.get("pov_character"),
            "word_count_target": chapter.get("word_count_target"),
            "key_events": chapter.get("key_events", []),
            "emotional_arc": chapter.get("emotional_arc"),
        }
        for chapter in chapters
    ]


def _planning_board_ids() -> list[str]:
    ids = []
    for artifact_id in _all_artifact_ids():
        if not artifact_id.startswith("PLAN-"):
            continue
        try:
            artifact = _seed_artifact_if_missing(artifact_id)
        except HTTPException:
            continue
        if artifact.get("metadata", {}).get("type") == "planning_board":
            ids.append(artifact_id)
    return sorted(ids)


def _find_planning_board(
    *,
    run_id: str | None = None,
    spec_id: str | None = None,
    variant_key: str | None = None,
    board_id: str | None = None,
) -> dict | None:
    if board_id:
        artifact = _seed_artifact_if_missing(board_id)
        if artifact.get("metadata", {}).get("type") != "planning_board":
            return None
        return artifact
    for candidate_id in _planning_board_ids():
        artifact = _seed_artifact_if_missing(candidate_id)
        if run_id and artifact.get("run_id") != run_id:
            continue
        if spec_id and artifact.get("parent_spec_id") != spec_id and artifact.get("spec_id") != spec_id:
            continue
        if variant_key and artifact.get("variant_key") != variant_key:
            continue
        return artifact
    return None


def _planning_board_artifact_payload(
    *,
    artifact_id: str,
    run_id: str,
    spec_id: str,
    chapters: list[dict],
    chapter_order: list[str],
    selected_chapter_id: str | None,
    variant_key: str,
    branch_label: str,
) -> dict:
    stamp = datetime.now(tz=UTC).isoformat()
    return {
        "metadata": {
            "id": artifact_id,
            "type": "planning_board",
            "status": "active",
            "version": "v1.0",
            "created": stamp,
            "updated": stamp,
            "depends_on": [spec_id],
            "tags": ["planning", "binder", "outliner", "corkboard"],
            "summary": f"Planning board variant '{variant_key}' for {spec_id}.",
            "provenance": {"source": "generated", "rights": "owned"},
        },
        "run_id": run_id,
        "parent_spec_id": spec_id,
        "variant_key": variant_key,
        "branch_label": branch_label,
        "chapter_order": chapter_order,
        "selected_chapter_id": selected_chapter_id,
        "chapters": chapters,
        "revision_id": artifact_id,
        "parent_revision": None,
        "revision_history": [artifact_id],
        "updated_by": "planning-workstation",
        "updated_at": stamp,
        "lock_status": "unlocked",
    }


def _create_planning_board_for_run(
    *,
    run_id: str,
    spec_id: str,
    chapters: list[dict],
    variant_key: str = "default",
    branch_label: str = "Default",
) -> dict:
    artifact_id = _new_id("PLAN")
    order = [chapter["chapter_id"] for chapter in chapters]
    payload = _planning_board_artifact_payload(
        artifact_id=artifact_id,
        run_id=run_id,
        spec_id=spec_id,
        chapters=chapters,
        chapter_order=order,
        selected_chapter_id=(order[0] if order else None),
        variant_key=variant_key,
        branch_label=branch_label,
    )
    _write_json(_artifact_path(artifact_id), payload)
    return payload


def _load_planning_board(run_id: str, board_id: str | None = None) -> dict:
    """Load a planning board artifact.

    Current truth posture:
    - planning boards are first-class artifacts with variant support;
    - chapter payload still bridges from Golden Path planning output for MVP;
    - this is an interim bridge, not final independent planning ontology.
    """
    session = _load_golden_path_session(run_id)
    chapters = _extract_planning_chapters(session)
    if not chapters:
        raise HTTPException(
            status_code=409,
            detail="Planning artifacts are not available yet. Complete planning stage first.",
        )
    result = session.result or {}
    planning = result.get("planning") or {}
    spec_id = planning.get("spec_id")
    if not spec_id:
        raise HTTPException(status_code=409, detail="Planning spec id is unavailable.")

    artifact = _find_planning_board(
        run_id=run_id,
        spec_id=spec_id,
        variant_key="default",
        board_id=board_id,
    )
    chapter_by_id = {chapter["chapter_id"]: chapter for chapter in chapters}
    default_order = [chapter["chapter_id"] for chapter in chapters]
    selected_id = default_order[0] if default_order else None
    if artifact:
        persisted_order = artifact.get("chapter_order", [])
        if set(persisted_order) == set(default_order):
            default_order = persisted_order
        if artifact.get("selected_chapter_id") in chapter_by_id:
            selected_id = artifact.get("selected_chapter_id")
    else:
        # migrate legacy run-scoped planning state if present
        legacy_path = _planning_state_path(run_id)
        if legacy_path.exists():
            legacy = json.loads(legacy_path.read_text(encoding="utf-8"))
            persisted_order = legacy.get("chapter_order", [])
            if set(persisted_order) == set(default_order):
                default_order = persisted_order
            if legacy.get("selected_chapter_id") in chapter_by_id:
                selected_id = legacy.get("selected_chapter_id")
        artifact = _create_planning_board_for_run(
            run_id=run_id,
            spec_id=spec_id,
            chapters=chapters,
            variant_key="default",
            branch_label="Default",
        )
        artifact["chapter_order"] = default_order
        artifact["selected_chapter_id"] = selected_id
        _write_json(_artifact_path(artifact["metadata"]["id"]), artifact)
    ordered = [chapter_by_id[ch_id] for ch_id in default_order if ch_id in chapter_by_id]
    return {
        "run_id": run_id,
        "spec_id": spec_id,
        "artifact_id": artifact["metadata"]["id"],
        "variant_key": artifact.get("variant_key", "default"),
        "branch_label": artifact.get("branch_label", "Default"),
        "truth_status": "interim_bridge_from_golden_path_planning",
        "source_model": "golden_path.result.planning.chapter_outlines",
        "selected_chapter_id": selected_id,
        "chapter_order": [chapter["chapter_id"] for chapter in ordered],
        "chapters": ordered,
    }


def _persist_planning_board(
    run_id: str,
    order: list[str],
    selected_id: str | None,
    board_id: str | None = None,
) -> None:
    board = _load_planning_board(run_id, board_id=board_id)
    artifact_id = board["artifact_id"]
    artifact = _seed_artifact_if_missing(artifact_id)
    artifact["chapter_order"] = order
    artifact["selected_chapter_id"] = selected_id
    artifact["chapters"] = board["chapters"]
    artifact["run_id"] = run_id
    artifact["parent_spec_id"] = board["spec_id"]
    artifact["updated_by"] = "planning-workstation"
    artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
    artifact.setdefault("metadata", {})["updated"] = artifact["updated_at"]
    _write_json(_artifact_path(artifact_id), artifact)


def _workflow_state_payload(run_id: str) -> dict:
    path = _workflow_state_path(run_id)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    session = _load_golden_path_session(run_id)
    return {
        "run_id": run_id,
        "status": session.status,
        "semantic_stages": [],
        "stage_completion": {"completed": 0, "total": 0},
        "artifact_links": [],
        "warnings": [],
        "next_required_action": (
            "Select a concept, review the generated spec, and lock it to continue."
            if session.status != "completed"
            else "Review final export artifacts."
        ),
        "updated_at": session.updated_at,
    }


def _rq_queue() -> Queue:
    if Redis is None or Queue is None:
        raise HTTPException(
            status_code=503,
            detail="RQ and redis dependencies are not installed in this environment.",
        )
    redis_url = os.environ.get("NOVELWRITER_REDIS_URL", "redis://localhost:6379/0")
    queue_name = os.environ.get("NOVELWRITER_QUEUE_NAME", "novelwriter")
    connection = Redis.from_url(redis_url)
    return Queue(queue_name, connection=connection)


def _queue_mode() -> str:
    # Default posture is degraded_threadpool for safer local/dev startup.
    # Production can opt into strict queue dependency via "required".
    mode = os.environ.get("NOVELWRITER_QUEUE_MODE", "degraded_threadpool").strip().lower()
    if mode not in {"required", "degraded_threadpool"}:
        raise RuntimeError(
            "Invalid NOVELWRITER_QUEUE_MODE. Use 'required' or 'degraded_threadpool'."
        )
    return mode


def _validate_queue_startup() -> None:
    mode = _queue_mode()
    if mode == "degraded_threadpool":
        return
    try:
        queue = _rq_queue()
        queue.connection.ping()
    except Exception as exc:
        raise RuntimeError(
            "Queue startup validation failed in required mode. "
            "Set NOVELWRITER_REDIS_URL to a reachable Redis/Valkey instance or "
            "set NOVELWRITER_QUEUE_MODE=degraded_threadpool for explicit fallback."
        ) from exc


def _export_roots() -> tuple[Path, ...]:
    return (
        REPO_ROOT / "pipeline" / "06_EXPORTS",
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "editorial",
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "benchmarks",
        REPO_ROOT / "pipeline" / "06_EXPORTS" / "research",
    )


def _resolve_export_path(relative_path: str) -> Path:
    candidate = (REPO_ROOT / relative_path).resolve()
    for base in _export_roots():
        if not base.exists():
            continue
        resolved_base = base.resolve()
        if candidate.is_relative_to(resolved_base) and candidate.is_file():
            return candidate
    raise HTTPException(status_code=404, detail="Export file not found")


def _golden_path_detail_payload(session: GoldenPathSessionState) -> dict:
    prepared = session.prepared
    spec_review = session.spec_review or {}
    result = session.result or {}
    # Resolve the most advanced state for stages/artifacts
    active = result if result else spec_review if spec_review else prepared
    stages = active.get("stages", [])
    artifact_ids = [
        artifact_id
        for stage in stages
        for artifact_id in stage.get("artifact_ids", [])
    ]
    # Build spec summary from spec_review data when available
    spec_summary: dict | None = None
    if spec_review:
        raw_spec = spec_review.get("spec", {})
        spec_summary = {
            "spec_id": raw_spec.get("metadata", {}).get("id"),
            "lock_status": raw_spec.get("lock_status", "unlocked"),
            "genre": raw_spec.get("commercial_positioning", {}).get("genre"),
            "audience": raw_spec.get("commercial_positioning", {}).get("audience_segment"),
            "promise": raw_spec.get("commercial_positioning", {}).get("promise_statement"),
            "beat_model": raw_spec.get("story_architecture", {}).get("beat_model"),
            "theme": raw_spec.get("story_architecture", {}).get("theme_statement"),
            "chapter_count": raw_spec.get("chapter_plan", {}).get("chapter_count"),
            "target_word_count": raw_spec.get("chapter_plan", {}).get("target_word_count"),
            "characters": [
                {"name": ch.get("name"), "role": ch.get("role"), "arc": ch.get("arc")}
                for ch in raw_spec.get("characters", [])
            ],
            "setting": raw_spec.get("setting_plan", {}).get("setting_overview"),
            "valid": spec_review.get("spec_valid", False),
            "issues": spec_review.get("spec_issues", []),
        }

    return {
        "run_id": session.run_id,
        "status": session.status,
        "created_at": session.created_at,
        "updated_at": session.updated_at,
        "input": prepared.get("input"),
        "stages": stages,
        "concept_candidates": prepared.get("concept_candidates", []),
        "auto_selected_concept_id": prepared.get("auto_selected_concept_id"),
        "selected_concept_id": (
            spec_review.get("selected_concept_id")
            or result.get("selected_concept_id")
        ),
        "artifact_ids": artifact_ids,
        "spec_id": result.get("spec_id") or (
            spec_review.get("spec", {}).get("metadata", {}).get("id")
            if spec_review else None
        ),
        "spec_locked": result.get("spec_locked", False),
        "spec_summary": spec_summary,
        "planning_summary": _golden_path_planning_summary(result),
        "qa_passed": result.get("qa_passed"),
        "revision_applied": result.get("revision_applied", False),
        "error": result.get("error"),
        "success": result.get("success", False),
    }


def _make_engine() -> ExecutionEngine:
    reg = ProviderRegistry()
    mock = MockProvider()
    reg.register(mock.get_config().provider_id, mock)
    return ExecutionEngine(provider_registry=reg, checkpoint_dir=CHECKPOINT_DIR)


class EventBus:
    def __init__(self) -> None:
        self._events: dict[str, list[dict]] = {}
        self._conds: dict[str, threading.Condition] = {}
        self._lock = threading.Lock()

    def publish(self, run_id: str, event: dict) -> None:
        with self._lock:
            self._events.setdefault(run_id, []).append(event)
            cond = self._conds.setdefault(run_id, threading.Condition())
        with cond:
            cond.notify_all()

    def get_since(self, run_id: str, index: int) -> tuple[list[dict], int]:
        with self._lock:
            events = self._events.get(run_id, [])
            new_events = events[index:]
            new_index = len(events)
        return new_events, new_index

    def wait(self, run_id: str, timeout: float = 5.0) -> None:
        with self._lock:
            cond = self._conds.setdefault(run_id, threading.Condition())
        with cond:
            cond.wait(timeout=timeout)


EVENT_BUS = EventBus()
RUN_EXECUTOR = ThreadPoolExecutor(max_workers=2, thread_name_prefix="novelwriter-runner")


def _load_graph(pipeline: str):
    if pipeline == "full":
        return PipelineFactory.full_novel_pipeline()
    if pipeline == "chapter":
        return PipelineFactory.chapter_pipeline("CH-001")
    if pipeline == "repair":
        return PipelineFactory.repair_pipeline()
    if pipeline == "benchmark":
        return PipelineFactory.benchmark_pipeline()
    raise HTTPException(status_code=400, detail=f"Unknown pipeline: {pipeline}")


def _artifact_path(artifact_id: str) -> Path:
    return ARTIFACT_DIR / f"{artifact_id}.json"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _persist_artifact_record(payload: dict, *, updated_by: str = "control-plane") -> None:
    artifact_id = payload.get("metadata", {}).get("id")
    if not artifact_id:
        return
    artifact_payload = json.loads(json.dumps(payload))
    artifact_payload.setdefault("revision_id", artifact_id)
    artifact_payload.setdefault("parent_revision", None)
    artifact_payload.setdefault("revision_history", [artifact_id])
    artifact_payload.setdefault("updated_by", updated_by)
    _write_json(_artifact_path(artifact_id), artifact_payload)


def _seed_artifact_if_missing(artifact_id: str) -> dict:
    path = _artifact_path(artifact_id)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    if artifact_id == "SPEC-000001":
        payload = json.loads((EXAMPLE_DIR / "novel_spec.json").read_text(encoding="utf-8"))
        payload["metadata"]["id"] = artifact_id
        payload["revision_id"] = artifact_id
        payload["parent_revision"] = None
        payload["revision_history"] = [artifact_id]
        payload["updated_by"] = "system-seed"
        _write_json(path, payload)
        return payload
    if artifact_id == "MANU-000001":
        payload = {
            "metadata": {
                "id": artifact_id,
                "type": "manuscript",
                "status": "active",
                "version": "v1.0",
                "created": "2026-01-01",
                "updated": "2026-01-01",
                "depends_on": ["SPEC-000001"],
                "tags": ["manuscript", "chapter"],
                "provenance": {"source": "generated", "rights": "owned"},
                "summary": "Opening chapter manuscript artifact.",
            },
            "chapter_number": 1,
            "title": "Chapter One",
            "manuscript_html": "<p>Rain found the station long before dawn.</p>",
            "lock_status": "unlocked",
            "revision_id": artifact_id,
            "parent_revision": None,
            "revision_history": [artifact_id],
            "updated_by": "system-seed",
            "updated_at": datetime.now(tz=UTC).isoformat(),
        }
        _write_json(path, payload)
        return payload

    raise HTTPException(status_code=404, detail="Artifact not found")


def _validate_novel_spec(payload: dict) -> NovelSpec:
    schema_payload = {
        key: value
        for key, value in payload.items()
        if key not in ARTIFACT_METADATA_FIELDS
    }
    try:
        return NovelSpec.model_validate(schema_payload)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid NovelSpec payload: {exc}") from exc


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        normalized = value.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def _all_artifact_ids() -> set[str]:
    artifact_ids = {path.stem for path in ARTIFACT_DIR.glob("*.json")}
    artifact_ids.add("SPEC-000001")
    artifact_ids.add("MANU-000001")
    return artifact_ids


def _looks_like_manuscript_artifact(payload: dict) -> bool:
    metadata = payload.get("metadata", {})
    artifact_type = metadata.get("type") if isinstance(metadata, dict) else None
    if artifact_type in MANUSCRIPT_ARTIFACT_TYPES:
        return True
    # Tight detection: only explicit manuscript-oriented fields should trigger manuscript mode.
    for key in ("draft_text", "manuscript_html"):
        if isinstance(payload.get(key), str):
            return True
    manuscript_block = payload.get("manuscript")
    if isinstance(manuscript_block, dict) and isinstance(manuscript_block.get("html"), str):
        return True
    return False


def _manuscript_text_field(payload: dict) -> str:
    if isinstance(payload.get("manuscript_html"), str):
        return "manuscript_html"
    manuscript_block = payload.get("manuscript")
    if isinstance(manuscript_block, dict) and isinstance(manuscript_block.get("html"), str):
        return "manuscript.html"
    return "draft_text"


def _read_manuscript_text(payload: dict) -> str | None:
    text_field = _manuscript_text_field(payload)
    if text_field == "manuscript.html":
        manuscript_block = payload.get("manuscript")
        if isinstance(manuscript_block, dict):
            text = manuscript_block.get("html")
            return text if isinstance(text, str) else None
        return None
    text = payload.get(text_field)
    return text if isinstance(text, str) else None


def _artifact_editor_profile(artifact_id: str, artifact: dict) -> dict:
    def novel_spec_ui_schema(schema_properties: dict[str, Any]) -> dict:
        section_scopes: dict[str, list[str]] = {
            "Positioning": ["commercial_positioning"],
            "Story & Planning": ["story_architecture", "chapter_plan"],
            "Characters & Continuity": ["characters", "continuity_plan", "setting_plan"],
            "Style Controls": ["style_controls"],
            "Metadata": ["metadata", "lock_status"],
        }
        consumed: set[str] = set()
        categories = []
        for label, keys in section_scopes.items():
            elements = []
            for key in keys:
                if key not in schema_properties:
                    continue
                consumed.add(key)
                elements.append({"type": "Control", "scope": f"#/properties/{key}"})
            if elements:
                categories.append({"type": "Category", "label": label, "elements": elements})

        # Future-proof fallback: expose any newly added schema sections automatically.
        remaining_keys = [key for key in schema_properties if key not in consumed]
        for key in remaining_keys:
            categories.append(
                {
                    "type": "Category",
                    "label": key.replace("_", " ").title(),
                    "elements": [{"type": "Control", "scope": f"#/properties/{key}"}],
                }
            )
        return {"type": "Categorization", "elements": categories}

    def novel_spec_editor_schema() -> dict:
        base = NovelSpec.model_json_schema()
        properties = dict(base.get("properties", {}))
        palette_ids = _library_ids(REPO_ROOT / "libraries" / "style_presets", "sp")
        beat_model_values = _interim_story_framework_values()
        properties["metadata"] = {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
                "status": {"type": "string"},
                "version": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}},
            },
            "additionalProperties": True,
        }
        properties["lock_status"] = {"type": "string"}
        if "story_architecture" in properties:
            architecture_props = properties["story_architecture"].setdefault("properties", {})
            architecture_props["beat_model"] = {
                "type": "string",
                "enum": beat_model_values,
            }
        if "style_controls" in properties:
            style_props = properties["style_controls"].setdefault("properties", {})
            style_props["palette_id"] = {
                "type": "string",
                "enum": palette_ids or ["STYLE-000001"],
            }
        return {
            "type": "object",
            "properties": properties,
            "required": ["metadata", "commercial_positioning", "story_architecture", "chapter_plan", "style_controls"],
            "additionalProperties": True,
        }

    artifact_type = artifact.get("metadata", {}).get("type")
    if artifact_id.startswith("SPEC-") or artifact_type == "novel_spec":
        schema = novel_spec_editor_schema()
        return {
            "artifact_id": artifact_id,
            "artifact_type": artifact.get("metadata", {}).get("type", "novel_spec"),
            "canonical_mode": "structured",
            "supported_modes": ["structured", "raw"],
            "guided_label": "Novel Spec Guided Editor",
            "json_schema": schema,
            "ui_schema": novel_spec_ui_schema(schema.get("properties", {})),
            "manuscript_field": None,
        }
    if _looks_like_manuscript_artifact(artifact):
        return {
            "artifact_id": artifact_id,
            "artifact_type": artifact.get("metadata", {}).get("type", "manuscript"),
            "canonical_mode": "manuscript",
            "supported_modes": ["manuscript", "raw"],
            "guided_label": "Manuscript Editor",
            "json_schema": None,
            "ui_schema": None,
            "manuscript_field": _manuscript_text_field(artifact),
        }
    return {
        "artifact_id": artifact_id,
        "artifact_type": artifact.get("metadata", {}).get("type", "artifact"),
        "canonical_mode": "structured",
        "supported_modes": ["structured", "raw"],
        "guided_label": "Structured Artifact Editor",
        "json_schema": None,
        "ui_schema": None,
        "manuscript_field": None,
    }


def _get_artifact_refs() -> dict[str, list[dict]]:
    inspector = RunInspector(CHECKPOINT_DIR)
    refs: dict[str, list[dict]] = {}
    for row in inspector.list_checkpoints():
        cp = inspector.load_checkpoint(row["checkpoint_id"])
        if cp is None:
            continue
        for step in cp.step_records:
            for out_id in step.output_artifact_ids:
                refs.setdefault(out_id, []).append(
                    {
                        "checkpoint_id": row["checkpoint_id"],
                        "project_id": cp.project_id,
                        "producer_step": step.step_id,
                        "producer_type": step.step_type,
                    }
                )
    return refs


def _artifact_validation_result(artifact_id: str, payload: dict) -> dict:
    warnings: list[dict] = []
    if not isinstance(payload, dict):
        return {
            "ok": False,
            "status": "failed",
            "errors": [
                {
                    "field": "payload",
                    "message": "Payload must be a JSON object.",
                    "type": "type_error.dict",
                    "severity": "error",
                }
            ],
            "warnings": warnings,
            "summary": {"error_count": 1, "warning_count": len(warnings)},
        }

    if "metadata" not in payload:
        warnings.append(
            {
                "field": "metadata",
                "message": "Payload does not include metadata; validation is limited.",
                "type": "missing_metadata",
                "severity": "warning",
            }
        )

    artifact_type = payload.get("metadata", {}).get("type")
    if artifact_id.startswith("SPEC-") or artifact_type == "novel_spec":
        errors = _structured_validation_errors(payload)
        return {
            "ok": not errors,
            "status": "passed" if not errors else "failed",
            "errors": [{**err, "severity": "error"} for err in errors],
            "warnings": warnings,
            "summary": {"error_count": len(errors), "warning_count": len(warnings)},
        }
    if _looks_like_manuscript_artifact(payload):
        text_field = _manuscript_text_field(payload)
        text = _read_manuscript_text(payload) or ""
        manuscript_errors: list[dict] = []
        if not isinstance(text, str) or not text.strip():
            manuscript_errors.append(
                {
                    "field": text_field,
                    "message": "Manuscript content cannot be empty.",
                    "type": "value_error.empty",
                }
            )
        return {
            "ok": not manuscript_errors,
            "status": "passed" if not manuscript_errors else "failed",
            "errors": [{**err, "severity": "error"} for err in manuscript_errors],
            "warnings": warnings,
            "summary": {"error_count": len(manuscript_errors), "warning_count": len(warnings)},
        }

    return {
        "ok": True,
        "status": "passed_with_warnings" if warnings else "passed",
        "errors": [],
        "warnings": warnings,
        "summary": {"error_count": 0, "warning_count": len(warnings)},
    }


def _next_revision_id(existing: dict, artifact_id: str) -> str:
    artifact_type = existing.get("metadata", {}).get("type")
    if artifact_type == "novel_spec" or artifact_id.startswith("SPEC-"):
        return _new_id("SPEC")
    if artifact_type in MANUSCRIPT_ARTIFACT_TYPES or _looks_like_manuscript_artifact(existing):
        return _new_id("MANU")
    return _new_id("ART")


def _canonicalize_manuscript_payload(payload: dict, existing: dict | None = None) -> dict:
    """
    Canonical manuscript artifact contract:
    - metadata.type == "manuscript"
    - prose persisted in `manuscript_html`
    - manuscript-oriented stable fields retained (`chapter_number`, `title`, `word_count_estimate`)
    """
    normalized = json.loads(json.dumps(payload))
    metadata = normalized.setdefault("metadata", {})
    if not isinstance(metadata, dict):
        metadata = {}
        normalized["metadata"] = metadata
    metadata.setdefault("type", "manuscript")
    metadata["type"] = "manuscript"
    metadata.setdefault("summary", "Manuscript artifact")

    text_field = _manuscript_text_field(normalized)
    text: str | None = None
    if text_field == "manuscript.html":
        manuscript_block = normalized.get("manuscript")
        if isinstance(manuscript_block, dict):
            text = manuscript_block.get("html")
    else:
        text = normalized.get(text_field)

    if isinstance(text, str):
        normalized["manuscript_html"] = text

    normalized.pop("draft_text", None)
    if "manuscript" in normalized and isinstance(normalized["manuscript"], dict):
        normalized["manuscript"].pop("html", None)

    normalized.setdefault("chapter_number", (existing or {}).get("chapter_number", 1))
    normalized.setdefault("title", (existing or {}).get("title", "Untitled Chapter"))
    if isinstance(normalized.get("manuscript_html"), str):
        plain = normalized["manuscript_html"]
        normalized["word_count_estimate"] = max(
            0,
            len([token for token in plain.replace("<", " ").replace(">", " ").split() if token.strip()]),
        )
    return normalized


def _artifact_related_ids(payload: dict) -> list[str]:
    related = set()
    metadata = payload.get("metadata", {})
    if isinstance(metadata, dict):
        for dep in metadata.get("depends_on", []) or []:
            if isinstance(dep, str):
                related.add(dep)
    parent_revision = payload.get("parent_revision")
    if isinstance(parent_revision, str):
        related.add(parent_revision)
    return sorted(related)


def _artifact_children(artifact_id: str) -> list[str]:
    children = []
    for candidate_id in _all_artifact_ids():
        if candidate_id == artifact_id:
            continue
        candidate = _seed_artifact_if_missing(candidate_id)
        if candidate.get("parent_revision") == artifact_id:
            children.append(candidate_id)
    return sorted(children)


def _workstation_state_path(project_id: str) -> Path:
    return CHECKPOINT_DIR / f"workstation-state-{project_id}.json"


def _load_workstation_state(project_id: str) -> dict:
    path = _workstation_state_path(project_id)
    if not path.exists():
        return {
            "project_id": project_id,
            "revision": 0,
            "binder_order": [],
            "binder_titles": {},
            "planning": {},
        }
    return json.loads(path.read_text(encoding="utf-8"))


def _save_workstation_state(project_id: str, state: dict) -> None:
    state["revision"] = int(state.get("revision", 0)) + 1
    _write_json(_workstation_state_path(project_id), state)


def _artifact_kind(artifact: dict) -> str:
    artifact_type = artifact.get("metadata", {}).get("type", "")
    mapping = {
        "novel_spec": "spec",
        "chapter_draft": "scene",
        "continuity_ledger": "note",
        "context_bundle": "research",
        "qa_report": "snapshot",
    }
    return mapping.get(artifact_type, "artifact")


def _coerce_planning_rows(spec_id: str, spec_payload: dict, existing_rows: list[dict] | None = None) -> list[dict]:
    chapter_plan = spec_payload.get("chapter_plan", {})
    chapter_count = int(chapter_plan.get("chapter_count") or 0)
    target_total_words = int(chapter_plan.get("target_word_count") or 0)
    targets = chapter_plan.get("chapter_targets") or []
    existing_by_id = {row["id"]: row for row in (existing_rows or []) if isinstance(row, dict) and row.get("id")}
    rows: list[dict] = []
    for index in range(max(chapter_count, 1)):
        row_id = f"PLAN-{spec_id}-{index + 1:03d}"
        existing = existing_by_id.get(row_id, {})
        role = targets[index % len(targets)] if targets else f"Chapter {index + 1}"
        target_words = target_total_words // chapter_count if chapter_count else target_total_words
        rows.append(
            {
                "id": row_id,
                "order": index,
                "spec_id": spec_id,
                "chapter_number": index + 1,
                "title": existing.get("title") or f"Chapter {index + 1}",
                "structure_role": existing.get("structure_role") or role,
                "pov": existing.get("pov") or chapter_plan.get("pov_plan") or "Unassigned",
                "target_words": int(existing.get("target_words") or target_words),
                "status": existing.get("status") or "planned",
                "notes": existing.get("notes") or "",
            }
        )
    return rows


def _planning_artifact_id(spec_id: str) -> str:
    # Migration seam: stable ID prefix isolates interim planning-board storage so a
    # future first-class planning artifact can coexist/migrate cleanly.
    return f"PLAN-{spec_id}"


def _seed_planning_artifact(spec_id: str) -> dict:
    planning_id = _planning_artifact_id(spec_id)
    path = _artifact_path(planning_id)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    spec = _seed_artifact_if_missing(spec_id)
    rows = _coerce_planning_rows(spec_id, spec)
    stamp = datetime.now(tz=UTC).isoformat()
    payload = {
        "metadata": {
            "id": planning_id,
            "type": "interim_planning_board",
            "status": "active",
            "version": "v1.0",
            "created": stamp,
            "updated": stamp,
            "depends_on": [spec_id],
            "tags": ["planning", "workstation"],
            "provenance": {"source": "generated", "rights": "owned"},
            "summary": f"Planning board for {spec_id}",
        },
        "spec_id": spec_id,
        "rows": rows,
        "canonical_order": [row["id"] for row in rows],
        "revision_id": planning_id,
        "parent_revision": None,
        "revision_history": [planning_id],
        "updated_by": "workstation-bootstrap",
        "updated_at": stamp,
        "lock_status": "unlocked",
        "lock_owner": None,
        "lock_updated_at": stamp,
    }
    _write_json(path, payload)
    return payload


def _artifact_revision_entries(revision_ids: list[str]) -> list[dict]:
    entries = []
    current_id = revision_ids[-1] if revision_ids else None
    for rid in revision_ids:
        payload = _seed_artifact_if_missing(rid)
        entries.append(
            {
                "revision_id": rid,
                "parent_revision": payload.get("parent_revision"),
                "updated_at": payload.get("updated_at"),
                "updated_by": payload.get("updated_by"),
                "lock_status": payload.get("lock_status", "unlocked"),
                "is_current": rid == current_id,
            }
        )
    return entries


def _artifact_detail_payload(
    artifact_id: str, include_raw: bool = True, refs_by_artifact: dict[str, list[dict]] | None = None
) -> dict:
    artifact = _seed_artifact_if_missing(artifact_id)
    refs = (refs_by_artifact or _get_artifact_refs()).get(artifact_id, [])
    revision_history = artifact.get("revision_history", [artifact_id])
    validation = _artifact_validation_result(artifact_id, artifact)
    detail = {
        "artifact_id": artifact_id,
        "type": artifact.get("metadata", {}).get("type"),
        "project_links": sorted({ref["project_id"] for ref in refs}),
        "run_links": sorted({ref["checkpoint_id"] for ref in refs}),
        "producer_steps": sorted({ref["producer_step"] for ref in refs}),
        "lock": {
            "status": artifact.get("lock_status", "unlocked"),
            "locked_by": artifact.get("lock_owner"),
            "locked_at": artifact.get("lock_updated_at"),
        },
        "timestamps": {
            "created": artifact.get("metadata", {}).get("created"),
            "updated": artifact.get("metadata", {}).get("updated"),
            "updated_at": artifact.get("updated_at"),
        },
        "revision": {
            "revision_id": artifact.get("revision_id", artifact_id),
            "parent_revision": artifact.get("parent_revision"),
            "history": revision_history,
            "children": _artifact_children(artifact_id),
        },
        "provenance": artifact.get("metadata", {}).get("provenance"),
        "validation": validation,
        "related_artifacts": _artifact_related_ids(artifact),
    }
    if include_raw:
        detail["artifact"] = artifact
    return detail


def _flatten_paths(value: Any, prefix: str = "") -> dict[str, Any]:
    flattened: dict[str, Any] = {}
    if isinstance(value, dict):
        for key, nested in value.items():
            next_prefix = f"{prefix}.{key}" if prefix else str(key)
            flattened.update(_flatten_paths(nested, next_prefix))
        return flattened
    if isinstance(value, list):
        for idx, nested in enumerate(value):
            next_prefix = f"{prefix}[{idx}]"
            flattened.update(_flatten_paths(nested, next_prefix))
        return flattened
    return {prefix or "$": value}


def _apply_lock_metadata(artifact: dict, editor: str, reason: str | None, status: str) -> None:
    stamp = datetime.now(tz=UTC).isoformat()
    artifact["lock_status"] = status
    artifact["lock_owner"] = editor if status == "locked" else None
    artifact["lock_reason"] = reason
    artifact["lock_updated_at"] = stamp
    artifact["updated_by"] = editor
    artifact["updated_at"] = stamp


def _structured_validation_errors(payload: dict) -> list[dict]:
    """Return structured validation errors instead of raising."""
    schema_payload = {
        key: value
        for key, value in payload.items()
        if key not in ARTIFACT_METADATA_FIELDS
    }
    try:
        NovelSpec.model_validate(schema_payload)
        return []
    except ValidationError as exc:
        errors = []
        for err in exc.errors():
            errors.append({
                "field": ".".join(str(x) for x in err.get("loc", [])),
                "message": err.get("msg", "Validation error"),
                "type": err.get("type", "value_error"),
            })
        return errors


def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        _validate_queue_startup()
        try:
            yield
        finally:
            RUN_EXECUTOR.shutdown(wait=False, cancel_futures=True)

    app = FastAPI(
        title="NovelWriter Control Plane",
        version="0.1.0",
        description="Local-first control plane for NovelWriter runtime.",
        lifespan=lifespan,
    )

    # Mount platform reliability & governance API endpoints
    try:
        from workstreams.platform_reliability_governance.api_router import (
            router as platform_router,
        )

        app.include_router(platform_router)
    except ImportError:
        pass  # Governance workstream not installed — non-fatal

    frontend_dist = REPO_ROOT / "frontend" / "dist"

    app.mount("/assets", StaticFiles(directory=WEB_STATIC_DIR), name="assets")

    if frontend_dist.exists() and (frontend_dist / "assets").exists():
        app.mount(
            "/static",
            StaticFiles(directory=frontend_dist / "assets"),
            name="frontend-assets",
        )

    @app.get("/", response_class=HTMLResponse)
    def index() -> str:
        if frontend_dist.exists() and (frontend_dist / "index.html").exists():
            return (frontend_dist / "index.html").read_text(encoding="utf-8")
        return (WEB_STATIC_DIR / "index.html").read_text(encoding="utf-8")

    @app.get("/api/health")
    def health() -> dict:
        mode = _queue_mode()
        return {
            "ok": True,
            "timestamp": datetime.now(tz=UTC).isoformat(),
            "queue_mode": mode,
        }

    @app.get("/api/examples/novel-spec")
    def example_novel_spec() -> dict:
        path = EXAMPLE_DIR / "novel_spec.json"
        return json.loads(path.read_text(encoding="utf-8"))

    @app.get("/api/examples/context-bundle")
    def example_context_bundle() -> dict:
        from novelwriter.artifacts import ContextBundle, ContextEntry, ContextSource
        from novelwriter.models import (
            ArtifactStatus,
            BaseMetadata,
            Provenance,
            ProvenanceRights,
            ProvenanceSource,
        )

        now = datetime.now(tz=UTC).date()
        bundle = ContextBundle(
            metadata=BaseMetadata(
                id="CTX-EXAMPLE",
                type="context_bundle",
                status=ArtifactStatus.active,
                version="v1.0",
                created=now,
                updated=now,
                depends_on=["SPEC-000001"],
                tags=["context", "example"],
                provenance=Provenance(
                    source=ProvenanceSource.generated,
                    rights=ProvenanceRights.owned,
                ),
                summary="Example context bundle for UI inspector.",
            ),
            task_type="drafting",
            context_budget=3200,
            entries=[
                ContextEntry(
                    source=ContextSource.canonical,
                    artifact_id="SPEC-000001",
                    content_key="canonical::SPEC-000001",
                    priority=10,
                    token_estimate=900,
                    compressed=False,
                    rationale="Locked canonical spec required for drafting.",
                ),
                ContextEntry(
                    source=ContextSource.continuity,
                    artifact_id="LEDGER-000001",
                    content_key="continuity::LEDGER-000001",
                    priority=8,
                    token_estimate=500,
                    compressed=False,
                    rationale="Continuity ledger maintains narrative consistency.",
                ),
            ],
            total_tokens_estimated=1400,
            assembly_strategy="priority-ordered:drafting",
            assembled_at=datetime.now(tz=UTC).isoformat(),
        )
        return bundle.model_dump(mode="json")

    @app.get("/api/dashboard")
    def dashboard() -> dict:
        inspector = RunInspector(CHECKPOINT_DIR)
        checkpoints = inspector.list_checkpoints()
        recent = sorted(checkpoints, key=lambda c: c["created_at"], reverse=True)[:8]

        status_counts: dict[str, int] = {"completed": 0, "failed": 0, "running": 0, "other": 0}
        continuity_warnings = 0
        repair_candidates = 0
        artifacts_recent = 0

        for item in recent:
            cp = inspector.load_checkpoint(item["checkpoint_id"])
            if cp is None:
                continue
            artifacts_recent += sum(len(s.output_artifact_ids) for s in cp.step_records)
            failed = any(s.status.value == "failed" for s in cp.step_records)
            running = any(s.status.value == "running" for s in cp.step_records)
            if failed:
                status_counts["failed"] += 1
            elif running:
                status_counts["running"] += 1
            else:
                status_counts["completed"] += 1
            continuity_warnings += sum(
                1
                for s in cp.step_records
                if "continuity" in s.step_id and s.status.value != "completed"
            )
            repair_candidates += sum(1 for s in cp.step_records if "repair" in s.step_id)

        bench_files = sorted(BENCHMARK_DIR.glob("benchmark_*.json"))
        benchmark_summary = {
            "runs": len(bench_files),
            "latest": bench_files[-1].name if bench_files else None,
        }

        return {
            "saved_views": [
                "Failing Runs",
                "Continuity Risks",
                "Recent Benchmark Deltas",
                "Spec Lock Integrity",
            ],
            "quick_actions": [
                "Run Full Pipeline",
                "Open Latest Run",
                "Generate QA Report",
                "Start Benchmark Suite",
            ],
            "pinned_projects": ["PROJ-001"],
            "provider_usage": [{"provider": "mock-provider", "runs": len(recent)}],
            "recent_runs": recent,
            "status_counts": status_counts,
            "continuity_warnings": continuity_warnings,
            "repair_queue": repair_candidates,
            "recent_artifacts": artifacts_recent,
            "benchmark_summary": benchmark_summary,
        }

    @app.get("/api/runs")
    def runs(
        status: str | None = None,
        project_id: str | None = None,
    ) -> dict:
        inspector = RunInspector(CHECKPOINT_DIR)
        rows = sorted(inspector.list_checkpoints(), key=lambda c: c["created_at"], reverse=True)
        enriched: list[dict] = []

        for row in rows:
            cp = inspector.load_checkpoint(row["checkpoint_id"])
            if cp is None:
                continue
            failed = any(s.status.value == "failed" for s in cp.step_records)
            running = any(s.status.value == "running" for s in cp.step_records)
            run_status = "failed" if failed else "running" if running else "completed"
            if status and run_status != status:
                continue
            if project_id and cp.project_id != project_id:
                continue
            enriched.append(
                {
                    **row,
                    "status": run_status,
                    "providers": sorted(
                        {s.provider_used for s in cp.step_records if s.provider_used}
                    ),
                    "token_total": sum(s.token_count or 0 for s in cp.step_records),
                    "cost_total": round(sum(s.cost_estimate or 0.0 for s in cp.step_records), 4),
                }
            )

        return {"runs": enriched}

    @app.get("/api/planning-boards")
    def planning_boards() -> dict:
        boards: list[dict] = []
        for artifact_id in _planning_board_ids():
            artifact = _seed_artifact_if_missing(artifact_id)
            metadata = artifact.get("metadata", {})
            boards.append(
                {
                    "artifact_id": artifact_id,
                    "run_id": artifact.get("run_id"),
                    "spec_id": artifact.get("parent_spec_id"),
                    "variant_key": artifact.get("variant_key", "default"),
                    "branch_label": artifact.get("branch_label", "Default"),
                    "chapter_count": len(artifact.get("chapters", [])),
                    "updated_at": artifact.get("updated_at"),
                    "summary": metadata.get("summary"),
                }
            )
        boards.sort(key=lambda item: item.get("updated_at") or "", reverse=True)
        return {"planning_boards": boards}

    @app.post("/api/runs")
    def create_run(request: RunRequest) -> dict:
        graph = _load_graph(request.pipeline)
        run_id = _new_id("RUN")
        EVENT_BUS.publish(
            run_id,
            {
                "type": "run_queued",
                "run_id": run_id,
                "pipeline": request.pipeline,
                "project_id": request.project_id,
                "timestamp": datetime.now(tz=UTC).isoformat(),
            },
        )

        def _execute() -> None:
            EVENT_BUS.publish(
                run_id,
                {"type": "run_started", "run_id": run_id, "timestamp": datetime.now(tz=UTC).isoformat()},
            )
            engine = _make_engine()
            trace = engine.execute(
                graph=graph,
                project_id=request.project_id,
                initial_context={},
                resume_from=request.resume_from,
            )
            for step in trace.steps:
                EVENT_BUS.publish(
                    run_id,
                    {
                        "type": "step_status",
                        "run_id": run_id,
                        "step_id": step.step_id,
                        "status": step.status.value,
                        "tokens": step.token_count,
                        "cost": step.cost_estimate,
                        "timestamp": datetime.now(tz=UTC).isoformat(),
                    },
                )
            EVENT_BUS.publish(
                run_id,
                {
                    "type": "run_completed",
                    "run_id": run_id,
                    "success": trace.success,
                    "failure_step": trace.failure_step,
                    "timestamp": datetime.now(tz=UTC).isoformat(),
                },
            )

        RUN_EXECUTOR.submit(_execute)
        return {"run_id": run_id, "status": "queued"}

    @app.get("/api/runs/{run_id}/events")
    def run_events_stream(run_id: str) -> StreamingResponse:
        def event_gen():
            index = 0
            keepalive_start = time.monotonic()
            stream_started = time.monotonic()
            while True:
                events, index = EVENT_BUS.get_since(run_id, index)
                for event in events:
                    yield f"data: {json.dumps(event)}\n\n"
                if events and any(e.get("type") == "run_completed" for e in events):
                    break
                if time.monotonic() - stream_started > 120:
                    yield "event: timeout\ndata: {\"reason\":\"stream_timeout\"}\n\n"
                    break
                if time.monotonic() - keepalive_start > 15:
                    yield "event: keepalive\ndata: {}\n\n"
                    keepalive_start = time.monotonic()
                EVENT_BUS.wait(run_id, timeout=1.0)

        return StreamingResponse(event_gen(), media_type="text/event-stream")

    @app.get("/api/runs/{checkpoint_id}")
    def run_detail(checkpoint_id: str) -> dict:
        inspector = RunInspector(CHECKPOINT_DIR)
        cp = inspector.load_checkpoint(checkpoint_id)
        if cp is None:
            raise HTTPException(status_code=404, detail="Checkpoint not found")

        timeline = inspector.get_step_timeline(cp)
        issues = [
            {
                "id": _new_id("ISSUE"),
                "severity": "medium" if "qa" in s.step_id else "low",
                "description": (
                    f"{s.step_id} requires review"
                    if s.status.value != "completed"
                    else ""
                ),
            }
            for s in cp.step_records
            if s.status.value != "completed"
        ]

        graph_nodes = [
            {
                "id": s.step_id,
                "label": s.step_type,
                "status": s.status.value,
                "tokens": s.token_count or 0,
                "cost": s.cost_estimate or 0.0,
            }
            for s in cp.step_records
        ]
        graph_edges = [
            {"source": cp.step_records[idx - 1].step_id, "target": cp.step_records[idx].step_id}
            for idx in range(1, len(cp.step_records))
        ]

        return {
            "checkpoint": cp.model_dump(mode="json"),
            "timeline": timeline,
            "graph": {"nodes": graph_nodes, "edges": graph_edges},
            "issues": issues,
            "continuity": [n for n in graph_nodes if "continuity" in n["id"]],
            "artifacts": [a for s in cp.step_records for a in s.output_artifact_ids],
        }

    @app.get("/api/artifacts")
    def artifacts(
        query: str | None = None,
        artifact_type: str | None = None,
        project_id: str | None = None,
        run_id: str | None = None,
        lock_status: str | None = None,
        has_revisions: bool | None = None,
        updated_after: str | None = None,
        updated_before: str | None = None,
    ) -> dict:
        artifacts: list[dict] = []
        refs = _get_artifact_refs()
        after_dt = _parse_datetime(updated_after)
        before_dt = _parse_datetime(updated_before)

        for artifact_id in sorted(_all_artifact_ids()):
            artifact = _seed_artifact_if_missing(artifact_id)
            artifact_dt = _parse_datetime(artifact.get("updated_at"))
            artifact_refs = refs.get(artifact_id, [])
            item = {
                "artifact_id": artifact_id,
                "type": artifact.get("metadata", {}).get("type"),
                "lock_status": artifact.get("lock_status", "unlocked"),
                "project_ids": sorted({ref["project_id"] for ref in artifact_refs}),
                "run_ids": sorted({ref["checkpoint_id"] for ref in artifact_refs}),
                "revision_id": artifact.get("revision_id", artifact_id),
                "revision_count": len(artifact.get("revision_history", [artifact_id])),
                "updated_at": artifact.get("updated_at"),
                "updated_by": artifact.get("updated_by"),
            }

            if artifact_type and artifact_type != item["type"]:
                continue
            if project_id and project_id not in item["project_ids"]:
                continue
            if run_id and run_id not in item["run_ids"]:
                continue
            if lock_status and lock_status != item["lock_status"]:
                continue
            if has_revisions is True and item["revision_count"] <= 1:
                continue
            if has_revisions is False and item["revision_count"] > 1:
                continue
            if after_dt and (artifact_dt is None or artifact_dt < after_dt):
                continue
            if before_dt and (artifact_dt is None or artifact_dt > before_dt):
                continue
            if query:
                search_blob = json.dumps({**item, "refs": artifact_refs}).lower()
                if query.lower() not in search_blob:
                    continue
            artifacts.append(item)

        artifacts.sort(key=lambda a: (a.get("updated_at") or "", a["artifact_id"]), reverse=True)
        return {"artifacts": artifacts[:300]}

    @app.get("/api/artifacts/search")
    def artifact_search(
        q: str | None = None,
        artifact_id: str | None = None,
        artifact_type: str | None = None,
        project_id: str | None = None,
        run_id: str | None = None,
        lock_status: str | None = None,
        has_revisions: bool | None = None,
        updated_after: str | None = None,
        updated_before: str | None = None,
    ) -> dict:
        params = {
            "query": q,
            "artifact_type": artifact_type,
            "project_id": project_id,
            "run_id": run_id,
            "lock_status": lock_status,
            "has_revisions": has_revisions,
            "updated_after": updated_after,
            "updated_before": updated_before,
        }
        rows = artifacts(**params).get("artifacts", [])
        if artifact_id:
            rows = [row for row in rows if row["artifact_id"] == artifact_id]
        return {"results": rows, "count": len(rows)}

    @app.get("/api/artifacts/{artifact_id}")
    def artifact_detail(artifact_id: str, include_raw: bool = True) -> dict:
        return _artifact_detail_payload(artifact_id, include_raw=include_raw, refs_by_artifact=_get_artifact_refs())

    @app.get("/api/artifacts/{artifact_id}/editor-profile")
    def artifact_editor_profile(artifact_id: str) -> dict:
        artifact = _seed_artifact_if_missing(artifact_id)
        return _artifact_editor_profile(artifact_id, artifact)

    @app.post("/api/artifacts/{artifact_id}/validate")
    def artifact_validate(artifact_id: str, request: ArtifactSaveRequest) -> dict:
        result = _artifact_validation_result(artifact_id, request.payload)
        if result["ok"] and artifact_id.startswith("SPEC-"):
            validated = _validate_novel_spec(request.payload)
            result["artifact"] = validated.model_dump(mode="json")
        return result

    @app.post("/api/artifacts/{artifact_id}/lock")
    def artifact_lock(artifact_id: str, request: ArtifactLockRequest | None = None) -> dict:
        request = request or ArtifactLockRequest()
        artifact = _seed_artifact_if_missing(artifact_id)
        return _lock_payload(artifact_id, artifact, request)

    @app.post("/api/artifacts/{artifact_id}/validate-lock")
    def artifact_validate_lock(artifact_id: str, request: ArtifactLockRequest | None = None) -> dict:
        request = request or ArtifactLockRequest()
        artifact = _seed_artifact_if_missing(artifact_id)
        validation = _artifact_validation_result(artifact_id, artifact)
        if not validation["ok"]:
            return {
                **validation,
                "artifact": artifact,
                "lock": _lock_state(artifact),
            }
        lock_result = _lock_payload(artifact_id, artifact, request)
        return {
            **validation,
            "artifact": lock_result["artifact"],
            "lock": lock_result["lock"],
        }

    @app.post("/api/artifacts/{artifact_id}/unlock")
    def artifact_unlock(artifact_id: str, request: ArtifactLockRequest | None = None) -> dict:
        request = request or ArtifactLockRequest()
        artifact = _seed_artifact_if_missing(artifact_id)
        lock_owner = artifact.get("lock_owner")
        if artifact.get("lock_status") == "locked" and lock_owner and lock_owner != request.editor:
            raise HTTPException(
                status_code=409,
                detail="Artifact is locked by another editor.",
            )
        _apply_lock_metadata(artifact, request.editor, request.reason, "unlocked")
        _write_json(_artifact_path(artifact_id), artifact)
        return {
            "ok": True,
            "artifact": artifact,
            "lock": {"status": "unlocked", "locked_by": None, "locked_at": artifact.get("lock_updated_at")},
        }

    @app.get("/api/artifacts/{artifact_id}/history")
    def artifact_history(artifact_id: str) -> dict:
        artifact = _seed_artifact_if_missing(artifact_id)
        history = artifact.get("revision_history", [artifact_id])
        return {
            "artifact_id": artifact_id,
            "current_revision": artifact.get("revision_id", artifact_id),
            "revisions": _artifact_revision_entries(history),
        }

    @app.get("/api/artifacts/{artifact_id}/lineage")
    def artifact_lineage(artifact_id: str) -> dict:
        artifact = _seed_artifact_if_missing(artifact_id)
        history = artifact.get("revision_history", [artifact_id])
        revision_payloads = {rid: _seed_artifact_if_missing(rid) for rid in history}
        return {
            "artifact_id": artifact_id,
            "parent_revision": artifact.get("parent_revision"),
            "children": _artifact_children(artifact_id),
            "revision_history": history,
            "lineage": {
                "nodes": _artifact_revision_entries(history),
                "edges": [
                    {"from": revision_payloads[rid].get("parent_revision"), "to": rid}
                    for rid in history
                    if revision_payloads[rid].get("parent_revision")
                ],
            },
        }

    @app.get("/api/artifacts/{artifact_id}/diff/{other_revision}")
    def artifact_diff(artifact_id: str, other_revision: str) -> dict:
        current = _seed_artifact_if_missing(artifact_id)
        other = _seed_artifact_if_missing(other_revision)
        current_text = json.dumps(current, indent=2).splitlines()
        other_text = json.dumps(other, indent=2).splitlines()
        diff = "\n".join(
            unified_diff(other_text, current_text, fromfile=other_revision, tofile=artifact_id, lineterm="")
        )
        current_flat = _flatten_paths(current)
        other_flat = _flatten_paths(other)
        all_keys = sorted(set(current_flat) | set(other_flat))
        changed_fields = []
        for key in all_keys:
            if current_flat.get(key) != other_flat.get(key):
                changed_fields.append(
                    {
                        "field": key,
                        "from": other_flat.get(key),
                        "to": current_flat.get(key),
                    }
                )
        return {
            "artifact_id": artifact_id,
            "other_revision": other_revision,
            "diff": diff,
            "metadata": {
                "changed_field_count": len(changed_fields),
                "left_revision": other.get("revision_id", other_revision),
                "right_revision": current.get("revision_id", artifact_id),
            },
            "changed_fields": changed_fields,
        }

    @app.post("/api/artifacts/{artifact_id}")
    def artifact_save(artifact_id: str, request: ArtifactSaveRequest) -> dict:
        existing = _seed_artifact_if_missing(artifact_id)

        if existing.get("lock_status") == "locked" and not request.create_revision:
            raise HTTPException(
                status_code=409,
                detail="Artifact is locked. Create a revision or unlock before editing.",
            )
        validation_result = _artifact_validation_result(artifact_id, request.payload)
        if not validation_result["ok"]:
            raise HTTPException(status_code=400, detail={"message": "Validation failed.", **validation_result})
        validated_payload = request.payload
        artifact_type = existing.get("metadata", {}).get("type")
        if artifact_id.startswith("SPEC-") or artifact_type == "novel_spec":
            validated_payload = _validate_novel_spec(request.payload).model_dump(mode="json")
        elif artifact_type == "manuscript" or artifact_id.startswith("MANU-"):
            validated_payload = _canonicalize_manuscript_payload(request.payload, existing)

        target_id = artifact_id
        parent_revision = request.parent_revision or artifact_id
        revision_history = list(existing.get("revision_history", [artifact_id]))

        if request.create_revision:
            target_id = _next_revision_id(existing, artifact_id)
            revision_history.append(target_id)

        payload = validated_payload
        payload["metadata"]["id"] = target_id
        payload["revision_id"] = target_id
        payload["parent_revision"] = parent_revision
        payload["revision_history"] = revision_history
        payload["updated_by"] = request.editor
        payload["updated_at"] = datetime.now(tz=UTC).isoformat()
        payload["lock_status"] = existing.get("lock_status", "unlocked") if not request.create_revision else "unlocked"
        payload["lock_owner"] = None
        payload["lock_updated_at"] = payload["updated_at"]
        payload["revision_note"] = request.revision_note

        _write_json(_artifact_path(target_id), payload)
        if request.create_revision:
            existing["revision_history"] = revision_history
            _write_json(_artifact_path(artifact_id), existing)

        return {
            "ok": True,
            "artifact_id": target_id,
            "artifact": payload,
            "save": {
                "created_revision": request.create_revision,
                "parent_revision": parent_revision,
                "new_revision_id": target_id if request.create_revision else None,
            },
            "validation": validation_result,
            "lock_conflict": None,
        }

    @app.get("/api/workstation/project-graph")
    def workstation_project_graph(project_id: str = "PROJ-001") -> dict:
        state = _load_workstation_state(project_id)
        artifact_ids = sorted(_all_artifact_ids())
        order = [item for item in state.get("binder_order", []) if item in artifact_ids]
        order.extend([item for item in artifact_ids if item not in order])

        nodes: dict[str, dict] = {}
        root_id = f"project::{project_id}"
        nodes[root_id] = {
            "id": root_id,
            "parent_id": None,
            "title": state.get("binder_titles", {}).get(root_id, project_id),
            "kind": "folder",
            "status": "active",
            "lock_status": "unlocked",
            "artifact_id": None,
            "editor_route": None,
        }

        for artifact_id in order:
            artifact = _seed_artifact_if_missing(artifact_id)
            kind = _artifact_kind(artifact)
            node_id = f"artifact::{artifact_id}"
            nodes[node_id] = {
                "id": node_id,
                "parent_id": root_id,
                "title": state.get("binder_titles", {}).get(node_id, artifact_id),
                "kind": kind,
                "status": artifact.get("metadata", {}).get("status", "active"),
                "lock_status": artifact.get("lock_status", "unlocked"),
                "artifact_id": artifact_id,
                "editor_route": f"/editor/{quote(artifact_id)}",
                "metadata": {
                    "type": artifact.get("metadata", {}).get("type"),
                    "revision_id": artifact.get("revision_id", artifact_id),
                },
            }
            if artifact.get("metadata", {}).get("type") == "novel_spec":
                planning_artifact = _seed_planning_artifact(artifact_id)
                rows = planning_artifact.get("rows", [])
                row_map = {row["id"]: row for row in rows if isinstance(row, dict) and row.get("id")}
                ordered_row_ids = [
                    row_id
                    for row_id in planning_artifact.get("canonical_order", [])
                    if row_id in row_map
                ]
                ordered_row_ids.extend([row_id for row_id in row_map if row_id not in ordered_row_ids])
                for row_id in ordered_row_ids:
                    row = row_map[row_id]
                    scene_node_id = f"plan::{row_id}"
                    nodes[scene_node_id] = {
                        "id": scene_node_id,
                        "parent_id": node_id,
                        "title": state.get("binder_titles", {}).get(scene_node_id, row["title"]),
                        "kind": "planning_row",
                        "status": row.get("status", "planned"),
                        "lock_status": planning_artifact.get("lock_status", "unlocked"),
                        "artifact_id": artifact_id,
                        "planning_row_id": row_id,
                        "editor_route": f"/workstation?artifact_id={quote(artifact_id)}&row_id={quote(row_id)}",
                    }

        return {
            "project_id": project_id,
            "root_id": root_id,
            "nodes": list(nodes.values()),
            "canonical_order": order,
            "revision": state.get("revision", 0),
            "ambiguities": [
                "Interim planning model: planning rows are seeded from NovelSpec.chapter_plan and persisted in an interim planning board contract.",
                "Future migration path: replace PLAN-* interim boards with first-class planning artifacts without changing binder node IDs.",
            ],
        }

    @app.patch("/api/workstation/project-graph/rename")
    def workstation_rename_node(request: BinderRenameRequest, project_id: str = "PROJ-001") -> dict:
        state = _load_workstation_state(project_id)
        titles = state.setdefault("binder_titles", {})
        titles[request.node_id] = request.title.strip()
        _save_workstation_state(project_id, state)
        return {"ok": True, "node_id": request.node_id, "title": titles[request.node_id], "revision": state["revision"]}

    @app.patch("/api/workstation/project-graph/reorder")
    def workstation_reorder_nodes(request: BinderReorderRequest, project_id: str = "PROJ-001") -> dict:
        if request.sorted_mode or request.filtered_mode:
            raise HTTPException(
                status_code=409,
                detail="Canonical reorder is disabled while sorted or filtered mode is active.",
            )
        state = _load_workstation_state(project_id)
        if request.parent_id.startswith("project::"):
            known_artifacts = sorted(_all_artifact_ids())
            ordered_artifacts = [
                item.replace("artifact::", "", 1)
                for item in request.ordered_ids
                if item.startswith("artifact::")
            ]
            ordered_artifacts = [artifact_id for artifact_id in ordered_artifacts if artifact_id in known_artifacts]
            ordered_artifacts.extend([artifact_id for artifact_id in known_artifacts if artifact_id not in ordered_artifacts])
            state["binder_order"] = ordered_artifacts
        elif request.parent_id.startswith("artifact::"):
            spec_id = request.parent_id.replace("artifact::", "", 1)
            planning_artifact = _seed_planning_artifact(spec_id)
            requested_order = [
                item.replace("plan::", "", 1)
                for item in request.ordered_ids
                if item.startswith("plan::")
            ]
            known_row_ids = [row["id"] for row in planning_artifact.get("rows", []) if isinstance(row, dict) and row.get("id")]
            requested_order = [row_id for row_id in requested_order if row_id in known_row_ids]
            requested_order.extend([row_id for row_id in known_row_ids if row_id not in requested_order])
            planning_artifact["canonical_order"] = requested_order
            planning_artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
            planning_artifact["updated_by"] = "workstation-binder-reorder"
            _write_json(_artifact_path(_planning_artifact_id(spec_id)), planning_artifact)
        _save_workstation_state(project_id, state)
        return {"ok": True, "revision": state["revision"]}

    @app.get("/api/workstation/planning-grid")
    def workstation_planning_grid(
        project_id: str = "PROJ-001",
        spec_id: str = "SPEC-000001",
        sort_by: str | None = None,
        filter_status: str | None = None,
    ) -> dict:
        planning_artifact = _seed_planning_artifact(spec_id)
        rows = planning_artifact.get("rows", [])
        rows_by_id = {row["id"]: row for row in rows if isinstance(row, dict) and row.get("id")}
        canonical_order = [row_id for row_id in planning_artifact.get("canonical_order", []) if row_id in rows_by_id]
        canonical_order.extend([row_id for row_id in rows_by_id if row_id not in canonical_order])
        ordered_rows = [rows_by_id[row_id] for row_id in canonical_order]

        filtered_rows = ordered_rows
        if filter_status:
            filtered_rows = [row for row in filtered_rows if row.get("status") == filter_status]
        if sort_by == "target_words":
            filtered_rows = sorted(filtered_rows, key=lambda row: int(row.get("target_words") or 0))
        elif sort_by == "chapter_number":
            filtered_rows = sorted(filtered_rows, key=lambda row: int(row.get("chapter_number") or 0))
        reorder_enabled = sort_by is None and filter_status is None
        return {
            "project_id": project_id,
            "spec_id": spec_id,
            "planning_artifact_id": planning_artifact.get("metadata", {}).get("id"),
            "planning_model": "interim_spec_seeded",
            "planning_source": "NovelSpec.chapter_plan",
            "rows": filtered_rows,
            "canonical_order": canonical_order,
            "reorder_enabled": reorder_enabled,
            "reorder_disabled_reason": None if reorder_enabled else "Disable sorting/filtering to edit canonical manuscript order.",
            "lock_status": planning_artifact.get("lock_status", "unlocked"),
            "revision_id": planning_artifact.get("revision_id"),
            "ambiguities": [
                "Interim planning model: this board is seeded from NovelSpec.chapter_plan and is not yet the final planning source-of-truth artifact family.",
                "Migration seam: planning_artifact_id is stable so future first-class planning artifacts can replace interim board internals.",
            ],
        }

    @app.patch("/api/workstation/planning-grid/{row_id}")
    def workstation_update_planning_row(row_id: str, request: PlanningRowUpdateRequest, project_id: str = "PROJ-001", spec_id: str = "SPEC-000001") -> dict:
        planning_artifact = _seed_planning_artifact(spec_id)
        if planning_artifact.get("lock_status") == "locked":
            raise HTTPException(status_code=409, detail="Planning artifact is locked. Create a revision or unlock before editing.")
        rows = planning_artifact.get("rows", [])
        row = next((candidate for candidate in rows if candidate["id"] == row_id), None)
        if row is None:
            raise HTTPException(status_code=404, detail="Planning row not found.")
        updates = request.model_dump(exclude_none=True)
        row.update(updates)
        planning_artifact["rows"] = rows
        planning_artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
        planning_artifact["updated_by"] = "workstation-planning-grid"
        _write_json(_artifact_path(_planning_artifact_id(spec_id)), planning_artifact)
        return {"ok": True, "row": row, "revision_id": planning_artifact.get("revision_id")}

    @app.post("/api/workstation/planning-grid/reorder")
    def workstation_reorder_planning(request: PlanningReorderRequest, project_id: str = "PROJ-001", spec_id: str = "SPEC-000001") -> dict:
        if request.sorted_mode or request.filtered_mode:
            raise HTTPException(
                status_code=409,
                detail="Canonical reorder is disabled while sorted or filtered mode is active.",
            )
        planning_artifact = _seed_planning_artifact(spec_id)
        if planning_artifact.get("lock_status") == "locked":
            raise HTTPException(status_code=409, detail="Planning artifact is locked. Create a revision or unlock before reordering.")
        rows = planning_artifact.get("rows", [])
        row_map = {row["id"]: row for row in rows}
        ordered_ids = [row_id for row_id in request.ordered_ids if row_id in row_map]
        ordered_ids.extend([row["id"] for row in rows if row["id"] not in ordered_ids])
        planning_artifact["rows"] = [row_map[row_id] for row_id in ordered_ids]
        planning_artifact["canonical_order"] = ordered_ids
        planning_artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
        planning_artifact["updated_by"] = "workstation-planning-reorder"
        _write_json(_artifact_path(_planning_artifact_id(spec_id)), planning_artifact)
        return {"ok": True, "canonical_order": ordered_ids, "revision_id": planning_artifact.get("revision_id")}

    @app.post("/api/golden-path")
    def run_golden_path(request: GoldenPathRequest) -> dict:
        """Execute the full Golden Path pipeline, optionally with revision."""
        from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

        user_input = GoldenPathInput(
            seed_idea=request.seed_idea,
            title=request.title,
            genre=request.genre,
            chapter_count=request.chapter_count,
            target_word_count=request.target_word_count,
            use_ai_spec_builder=request.use_ai_spec_builder,
            enable_revision=request.enable_revision,
            max_revision_cycles=request.max_revision_cycles,
            enable_enhanced_qa=request.enable_enhanced_qa,
            narrative_pass_threshold=request.narrative_pass_threshold,
        )

        output_dir = CHECKPOINT_DIR / f"golden-path-{_new_id('GP')}"
        runner = GoldenPathRunner(output_dir=output_dir)
        result = runner.run(user_input)

        response: dict[str, Any] = {
            "run_id": result.run_id,
            "success": result.success,
            "stages": [s.model_dump(mode="json") for s in result.stages],
            "spec_id": result.spec_id,
            "spec_locked": result.spec_locked,
            "qa_passed": result.qa_passed,
            "revision_applied": result.revision_applied,
        }

        if result.revision_log:
            response["revision_summary"] = {
                "total_passes": result.revision_log.total_passes,
                "total_issues_found": result.revision_log.total_issues_found,
                "total_issues_resolved": result.revision_log.total_issues_resolved,
                "revision_complete": result.revision_log.revision_complete,
                "initial_qa_status": result.revision_log.initial_qa_status,
                "final_qa_status": result.revision_log.final_qa_status,
                "summary": result.revision_log.summary,
            }

        if result.export:
            response["export"] = {
                "export_id": result.export.export_id,
                "chapter_count": result.export.chapter_count,
                "total_word_count": result.export.total_word_count,
                "qa_passed": result.export.qa_passed,
                "files_written": result.export.files_written,
            }

        if result.error:
            response["error"] = result.error

        return response

    @app.post("/api/golden-path/runs")
    def create_golden_path_run(request: GoldenPathRequest) -> dict:
        from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

        run_id = _new_id("GPRUN")
        user_input = GoldenPathInput(
            seed_idea=request.seed_idea,
            title=request.title,
            inspiration_text="",
            genre=request.genre,
            chapter_count=request.chapter_count,
            target_word_count=request.target_word_count,
            use_ai_spec_builder=request.use_ai_spec_builder,
            enable_revision=request.enable_revision,
            max_revision_cycles=request.max_revision_cycles,
            enable_enhanced_qa=request.enable_enhanced_qa,
            narrative_pass_threshold=request.narrative_pass_threshold,
        )
        output_dir = CHECKPOINT_DIR / f"golden-path-{run_id}"
        runner = GoldenPathRunner(output_dir=output_dir)
        prepared = runner.prepare_concepts(user_input, run_id=run_id)
        stamp = datetime.now(tz=UTC).isoformat()
        session = GoldenPathSessionState(
            run_id=run_id,
            status="awaiting_concept_greenlight",
            created_at=stamp,
            updated_at=stamp,
            prepared=prepared.model_dump(mode="json"),
        )
        _save_golden_path_session(session)
        return _golden_path_detail_payload(session)

    @app.get("/api/golden-path/runs/{run_id}")
    def golden_path_run_detail(run_id: str) -> dict:
        session = _load_golden_path_session(run_id)
        return _golden_path_detail_payload(session)

    @app.get("/api/golden-path/runs/{run_id}/planning-board")
    def golden_path_planning_board(run_id: str, board_id: str | None = None) -> dict:
        return _load_planning_board(run_id, board_id=board_id)

    @app.post("/api/planning-boards")
    def create_planning_board(request: PlanningBoardCreateRequest) -> dict:
        session = _load_golden_path_session(request.run_id)
        chapters = _extract_planning_chapters(session)
        if not chapters:
            raise HTTPException(status_code=409, detail="Planning artifacts are not available yet.")
        result = session.result or {}
        planning = result.get("planning") or {}
        spec_id = planning.get("spec_id")
        if not spec_id:
            raise HTTPException(status_code=409, detail="Planning spec id is unavailable.")

        existing = _find_planning_board(
            run_id=request.run_id,
            spec_id=spec_id,
            variant_key=request.variant_key,
        )
        if existing:
            return {
                "run_id": request.run_id,
                "spec_id": spec_id,
                "artifact_id": existing.get("metadata", {}).get("id"),
                "variant_key": existing.get("variant_key", request.variant_key),
                "branch_label": existing.get("branch_label", request.branch_label or request.variant_key),
            }
        created = _create_planning_board_for_run(
            run_id=request.run_id,
            spec_id=spec_id,
            chapters=chapters,
            variant_key=request.variant_key,
            branch_label=request.branch_label or request.variant_key,
        )
        return {
            "run_id": request.run_id,
            "spec_id": spec_id,
            "artifact_id": created["metadata"]["id"],
            "variant_key": created.get("variant_key"),
            "branch_label": created.get("branch_label"),
        }

    @app.post("/api/golden-path/runs/{run_id}/planning-board/reorder")
    def reorder_golden_path_planning_board(run_id: str, request: PlanningBoardReorderRequest) -> dict:
        board = _load_planning_board(run_id, board_id=request.board_id)
        expected_ids = board["chapter_order"]
        received_ids = request.chapter_ids
        if len(received_ids) != len(set(received_ids)):
            raise HTTPException(status_code=422, detail="Duplicate chapter ids are not allowed.")
        if set(expected_ids) != set(received_ids):
            raise HTTPException(
                status_code=422,
                detail="Reorder request must include exactly the canonical chapter set.",
            )
        selected_id = request.selected_chapter_id if request.selected_chapter_id in set(received_ids) else received_ids[0]
        _persist_planning_board(run_id, received_ids, selected_id, board_id=request.board_id)
        return _load_planning_board(run_id, board_id=request.board_id)

    @app.get("/api/golden-path/runs/{run_id}/workflow-state")
    def workflow_state(run_id: str) -> dict:
        return _workflow_state_payload(run_id)

    @app.get("/api/golden-path/runs/{run_id}/workflow-events")
    def workflow_events(run_id: str) -> StreamingResponse:
        def event_gen():
            event_path = _workflow_event_path(run_id)
            index = 0
            stream_started = time.monotonic()
            keepalive_at = time.monotonic()
            initial_state = _workflow_state_payload(run_id)
            yield f"event: workflow_state\ndata: {json.dumps(initial_state)}\n\n"
            while True:
                if event_path.exists():
                    lines = event_path.read_text(encoding="utf-8").splitlines()
                    while index < len(lines):
                        yield f"event: workflow_event\ndata: {lines[index]}\n\n"
                        index += 1
                if time.monotonic() - stream_started > 120:
                    break
                state = _workflow_state_payload(run_id)
                if state.get("status") in {"completed", "failed"}:
                    yield f"event: workflow_state\ndata: {json.dumps(state)}\n\n"
                    break
                if time.monotonic() - keepalive_at > 15:
                    yield "event: keepalive\ndata: {}\n\n"
                    keepalive_at = time.monotonic()
                time.sleep(0.4)

        return StreamingResponse(event_gen(), media_type="text/event-stream")

    @app.post("/api/golden-path/runs/{run_id}/greenlight")
    def greenlight_golden_path_concept(run_id: str, request: GoldenPathGreenlightRequest) -> dict:
        from novelwriter.golden_path import GoldenPathRunner, PreparedConceptRun

        session = _load_golden_path_session(run_id)
        prepared = PreparedConceptRun.model_validate(session.prepared)
        output_dir = CHECKPOINT_DIR / f"golden-path-{run_id}"
        runner = GoldenPathRunner(output_dir=output_dir)
        spec_run = runner.build_spec(prepared, request.concept_id)
        _persist_artifact_record(spec_run.spec.model_dump(mode="json"))
        session = session.model_copy(
            update={
                "status": "awaiting_spec_review",
                "updated_at": datetime.now(tz=UTC).isoformat(),
                "spec_review": spec_run.model_dump(mode="json"),
            }
        )
        _save_golden_path_session(session)
        return _golden_path_detail_payload(session)

    @app.post("/api/golden-path/runs/{run_id}/lock-and-continue")
    def lock_and_continue_golden_path(run_id: str) -> dict:
        from novelwriter.golden_path import PreparedSpecRun

        session = _load_golden_path_session(run_id)
        if session.status == "running":
            return _golden_path_detail_payload(session)
        if session.status in {"completed", "failed"} and session.result:
            return _golden_path_detail_payload(session)
        if session.status != "awaiting_spec_review" or not session.spec_review:
            raise HTTPException(
                status_code=409,
                detail="Run is not in spec-review state.",
            )
        spec_run = PreparedSpecRun.model_validate(session.spec_review)
        if not spec_run.spec_valid:
            raise HTTPException(
                status_code=422,
                detail=f"Cannot lock: spec validation failed — {'; '.join(spec_run.spec_issues)}",
            )
        output_dir = CHECKPOINT_DIR / f"golden-path-{run_id}"
        # Force enable_revision for MVP compliance (at least one revision pass)
        patched_input = spec_run.input.model_copy(update={"enable_revision": True})
        spec_run = spec_run.model_copy(update={"input": patched_input})
        session = session.model_copy(
            update={
                "status": "running",
                "updated_at": datetime.now(tz=UTC).isoformat(),
                "result": None,
            }
        )
        _save_golden_path_session(session)
        queue_mode = _queue_mode()
        job_id = f"job-{run_id.lower()}"
        queue_error: str | None = None
        if queue_mode == "required":
            try:
                queue = _rq_queue()
                job = queue.enqueue(
                    execute_locked_spec_job,
                    run_id=run_id,
                    checkpoint_dir=str(CHECKPOINT_DIR),
                    output_dir=str(output_dir),
                    spec_run_payload=spec_run.model_dump(mode="json"),
                    job_id=job_id,
                    result_ttl=86400,
                    job_timeout=1800,
                )
                job_id = job.id
            except Exception as exc:
                raise HTTPException(
                    status_code=503,
                    detail=(
                        "Queue mode is 'required' but Redis/Valkey queue infrastructure is unavailable. "
                        "Set NOVELWRITER_REDIS_URL correctly or switch to NOVELWRITER_QUEUE_MODE=degraded_threadpool."
                    ),
                ) from exc
        else:
            try:
                queue = _rq_queue()
                job = queue.enqueue(
                    execute_locked_spec_job,
                    run_id=run_id,
                    checkpoint_dir=str(CHECKPOINT_DIR),
                    output_dir=str(output_dir),
                    spec_run_payload=spec_run.model_dump(mode="json"),
                    job_id=job_id,
                    result_ttl=86400,
                    job_timeout=1800,
                )
                job_id = job.id
            except Exception as exc:  # explicit degraded mode
                queue_error = str(exc)
                RUN_EXECUTOR.submit(
                    execute_locked_spec_job,
                    run_id=run_id,
                    checkpoint_dir=str(CHECKPOINT_DIR),
                    output_dir=str(output_dir),
                    spec_run_payload=spec_run.model_dump(mode="json"),
                    job_id=f"threadpool-{run_id.lower()}",
                )
        _workflow_state_path(run_id).write_text(
            json.dumps(
                {
                    # App-owned workflow state is the user-facing semantic truth.
                    # Queue job state is infrastructure and must remain secondary.
                    "run_id": run_id,
                    "job_id": job_id,
                    "status": "running",
                    "execution_mode": queue_mode,
                    "queue_error": queue_error,
                    "semantic_stages": [
                        {
                            "id": "concepting",
                            "label": "Concepting",
                            "status": "completed",
                            "summary": "Concepting and spec review complete.",
                        },
                        {"id": "planning", "label": "Planning", "status": "running", "summary": ""},
                        {"id": "drafting", "label": "Drafting", "status": "pending", "summary": ""},
                        {"id": "revision", "label": "Revision", "status": "pending", "summary": ""},
                        {"id": "export", "label": "Export", "status": "pending", "summary": ""},
                    ],
                    "stage_completion": {"completed": 1, "total": 5},
                    "artifact_links": [{"label": "Locked Spec", "artifact_id": spec_run.spec.metadata.id}],
                    "warnings": [],
                    "next_required_action": "Wait for planning and drafting stages to complete.",
                    "updated_at": datetime.now(tz=UTC).isoformat(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return _golden_path_detail_payload(session)

    @app.post("/api/eval")
    def run_eval(request: EvalRequest) -> dict:
        registry = EvaluatorRegistry.create_default_registry()
        harness = EvalHarness(registry)
        report = harness.evaluate_target(request.target_id, request.content, {})
        return {"report": report.model_dump(mode="json")}

    @app.get("/api/benchmarks")
    def benchmark_summary() -> dict:
        files = sorted(BENCHMARK_DIR.glob("benchmark_*.json"))
        runs = []
        for f in files[-20:]:
            data = json.loads(f.read_text(encoding="utf-8"))
            runs.append(
                {
                    "id": data.get("metadata", {}).get("id", f.stem),
                    "aggregate_score": data.get("aggregate_score"),
                    "passed_count": data.get("passed_count"),
                    "failed_count": data.get("failed_count"),
                    "provider_id": data.get("provider_id"),
                    "path": str(f.relative_to(REPO_ROOT)),
                }
            )
        return {
            "scenarios": [s.model_dump(mode="json") for s in BenchmarkFixtures.all_scenarios()],
            "runs": runs,
        }

    @app.post("/api/context/inspect")
    def context_inspect(request: ContextSummaryRequest) -> dict:
        from novelwriter.artifacts import ContextBundle

        try:
            bundle = ContextBundle.model_validate_json(request.bundle_json)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail="Invalid ContextBundle JSON payload.") from exc

        inspector = ContextBundleInspector()
        return {
            "summary": inspector.summarize_bundle(bundle),
            "budget": inspector.check_budget_utilization(bundle),
        }

    @app.post("/api/editorial/run-report/{checkpoint_id}")
    def generate_run_report(checkpoint_id: str) -> dict:
        from novelwriter.editorial import HTMLReportGenerator

        inspector = RunInspector(CHECKPOINT_DIR)
        cp = inspector.load_checkpoint(checkpoint_id)
        if cp is None:
            raise HTTPException(status_code=404, detail="Checkpoint not found")

        EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
        path = EDITORIAL_DIR / f"run_report_{checkpoint_id}.html"
        HTMLReportGenerator().generate_run_report(cp, path)
        return {"path": str(path.relative_to(REPO_ROOT))}

    @app.post("/api/editorial/qa-report")
    def generate_qa_report(report: dict) -> dict:
        from novelwriter.editorial import HTMLReportGenerator

        try:
            parsed = EvalReport.model_validate(report)
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=400, detail="Invalid EvalReport payload.") from exc

        EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"qa_report_{parsed.metadata.id}.html"
        path = EDITORIAL_DIR / filename
        HTMLReportGenerator().generate_qa_report(parsed, path)
        return {"path": str(path.relative_to(REPO_ROOT))}

    @app.get("/api/providers")
    def providers() -> dict:
        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)
        data = []
        for pid in reg.list_providers():
            cfg = reg.get(pid).get_config()
            data.append(cfg.model_dump(mode="json"))
        return {"providers": data}

    @app.get("/api/search")
    def global_search(q: str) -> dict:
        qv = q.lower().strip()
        if not qv:
            return {"results": []}

        inspector = RunInspector(CHECKPOINT_DIR)
        results = []
        for row in inspector.list_checkpoints():
            blob = json.dumps(row).lower()
            if qv in blob:
                results.append({"kind": "run", "id": row["checkpoint_id"], "summary": row})
        for art in artifacts().get("artifacts", []):
            blob = json.dumps(art).lower()
            if qv in blob:
                results.append({"kind": "artifact", "id": art["artifact_id"], "summary": art})

        return {"results": results[:100]}

    # -- Pipeline Analytics --------------------------------------------------

    @app.get("/api/analytics/pipeline")
    def get_pipeline_analytics() -> dict:
        """Return aggregate pipeline analytics across all recorded runs."""
        from novelwriter.pipeline_analytics import PipelineAnalytics

        analytics = PipelineAnalytics(data_dir=CHECKPOINT_DIR)
        summary = analytics.get_summary()
        return summary.model_dump(mode="json")

    @app.get("/api/analytics/runs")
    def get_analytics_runs() -> dict:
        """Return all recorded run metrics."""
        from novelwriter.pipeline_analytics import PipelineAnalytics

        analytics = PipelineAnalytics(data_dir=CHECKPOINT_DIR)
        runs = analytics.get_runs()
        return {"runs": [r.model_dump(mode="json") for r in runs]}

    @app.get("/api/analytics/qa-trends")
    def get_qa_trends() -> dict:
        """Return QA trend data for charting."""
        from novelwriter.pipeline_analytics import PipelineAnalytics

        analytics = PipelineAnalytics(data_dir=CHECKPOINT_DIR)
        summary = analytics.get_summary()
        return {
            "trends": [t.model_dump(mode="json") for t in summary.qa_trends],
            "overall_pass_rate": summary.qa_pass_rate,
            "revision_rate": summary.revision_rate,
        }

    @app.get("/api/export-center")
    def export_center() -> dict:
        files = []
        for base in _export_roots():
            if not base.exists():
                continue
            for p in sorted(base.glob("**/*")):
                relative_path = str(p.relative_to(REPO_ROOT))
                if p.is_file() and p.suffix in {".json", ".md", ".html", ".epub"}:
                    files.append({
                        "name": p.name,
                        "path": relative_path,
                        "size": p.stat().st_size,
                        "format": p.suffix.lstrip("."),
                        "download_url": f"/api/export-center/download?path={quote(relative_path)}",
                    })
        return {"exports": files[:500]}

    @app.get("/api/export-center/download")
    def export_download(path: str) -> FileResponse:
        export_path = _resolve_export_path(path)
        media_type, _ = mimetypes.guess_type(export_path.name)
        return FileResponse(
            export_path,
            media_type=media_type or "application/octet-stream",
            filename=export_path.name,
        )

    # SPA catch-all: serve React app for client-side routes
    @app.get("/{full_path:path}", response_class=HTMLResponse)
    def spa_catchall(full_path: str) -> str:
        if full_path.startswith(("api/", "assets/", "static/")):
            raise HTTPException(status_code=404, detail="Not found")
        if frontend_dist.exists() and (frontend_dist / "index.html").exists():
            return (frontend_dist / "index.html").read_text(encoding="utf-8")
        return (WEB_STATIC_DIR / "index.html").read_text(encoding="utf-8")

    @app.exception_handler(HTTPException)
    async def http_error_handler(_, exc: HTTPException):
        return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})

    return app


app = create_app()
