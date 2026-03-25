from __future__ import annotations

import json
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from difflib import unified_diff
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from novelwriter.artifacts import EvalReport
from novelwriter.editorial import ContextBundleInspector, RunInspector
from novelwriter.eval_engine import BenchmarkFixtures, EvalHarness, EvaluatorRegistry
from novelwriter.models import NovelSpec
from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
from novelwriter.providers import MockProvider, ProviderRegistry

REPO_ROOT = Path(__file__).resolve().parents[3]
CHECKPOINT_DIR = REPO_ROOT / "06_EXPORTS" / "checkpoints"
EDITORIAL_DIR = REPO_ROOT / "06_EXPORTS" / "editorial"
BENCHMARK_DIR = REPO_ROOT / "06_EXPORTS" / "benchmarks"
ARTIFACT_DIR = REPO_ROOT / "06_EXPORTS" / "artifacts"
WEB_STATIC_DIR = Path(__file__).resolve().parent / "static"
FRONTEND_DIST_DIR = REPO_ROOT / "frontend" / "dist"
EXAMPLE_DIR = REPO_ROOT / "03_PIPELINE" / "schemas" / "examples"


class RunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pipeline: str = Field(default="full", pattern="^(full|chapter|repair|benchmark)$")
    project_id: str = "PROJ-001"
    resume_from: str | None = None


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


def _new_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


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

    raise HTTPException(status_code=404, detail="Artifact not found")


def _validate_novel_spec(payload: dict) -> NovelSpec:
    schema_payload = {
        key: value
        for key, value in payload.items()
        if key
        not in {
            "revision_id",
            "parent_revision",
            "revision_history",
            "updated_by",
            "updated_at",
        }
    }
    try:
        return NovelSpec.model_validate(schema_payload)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid NovelSpec payload: {exc}") from exc


def _structured_validation_errors(payload: dict) -> list[dict]:
    """Return structured validation errors instead of raising."""
    schema_payload = {
        key: value
        for key, value in payload.items()
        if key
        not in {
            "revision_id",
            "parent_revision",
            "revision_history",
            "updated_by",
            "updated_at",
        }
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
        return {
            "ok": True,
            "timestamp": datetime.now(tz=UTC).isoformat(),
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
    def artifacts(query: str | None = None, artifact_type: str | None = None) -> dict:
        inspector = RunInspector(CHECKPOINT_DIR)
        artifacts: list[dict] = []

        for row in inspector.list_checkpoints():
            cp = inspector.load_checkpoint(row["checkpoint_id"])
            if cp is None:
                continue
            for step in cp.step_records:
                for out_id in step.output_artifact_ids:
                    guessed_type = step.step_type
                    item = {
                        "artifact_id": out_id,
                        "type": guessed_type,
                        "producer_step": step.step_id,
                        "checkpoint_id": row["checkpoint_id"],
                        "project_id": cp.project_id,
                    }
                    if artifact_type and artifact_type != guessed_type:
                        continue
                    if query and query.lower() not in json.dumps(item).lower():
                        continue
                    artifacts.append(item)

        artifacts.sort(key=lambda a: (a["checkpoint_id"], a["artifact_id"]), reverse=True)
        return {"artifacts": artifacts[:300]}

    @app.get("/api/artifacts/{artifact_id}")
    def artifact_detail(artifact_id: str) -> dict:
        artifact = _seed_artifact_if_missing(artifact_id)
        return {"artifact": artifact}

    @app.post("/api/artifacts/{artifact_id}/validate")
    def artifact_validate(artifact_id: str, request: ArtifactSaveRequest) -> dict:
        if artifact_id.startswith("SPEC-"):
            errors = _structured_validation_errors(request.payload)
            if errors:
                return {"ok": False, "errors": errors}
            validated = _validate_novel_spec(request.payload)
            return {"ok": True, "artifact": validated.model_dump(mode="json"), "errors": []}
        return {"ok": True, "errors": []}

    @app.post("/api/artifacts/{artifact_id}/lock")
    def artifact_lock(artifact_id: str) -> dict:
        artifact = _seed_artifact_if_missing(artifact_id)
        artifact["lock_status"] = "locked"
        artifact["updated_by"] = "control-plane"
        artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
        _write_json(_artifact_path(artifact_id), artifact)
        return {"artifact": artifact}

    @app.post("/api/artifacts/{artifact_id}/unlock")
    def artifact_unlock(artifact_id: str) -> dict:
        artifact = _seed_artifact_if_missing(artifact_id)
        artifact["lock_status"] = "unlocked"
        artifact["updated_by"] = "control-plane"
        artifact["updated_at"] = datetime.now(tz=UTC).isoformat()
        _write_json(_artifact_path(artifact_id), artifact)
        return {"artifact": artifact}

    @app.get("/api/artifacts/{artifact_id}/history")
    def artifact_history(artifact_id: str) -> dict:
        artifact = _seed_artifact_if_missing(artifact_id)
        history = artifact.get("revision_history", [artifact_id])
        return {"artifact_id": artifact_id, "revisions": history}

    @app.get("/api/artifacts/{artifact_id}/lineage")
    def artifact_lineage(artifact_id: str) -> dict:
        artifact = _seed_artifact_if_missing(artifact_id)
        return {
            "artifact_id": artifact_id,
            "parent_revision": artifact.get("parent_revision"),
            "children": [],
            "revision_history": artifact.get("revision_history", [artifact_id]),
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
        return {"diff": diff}

    @app.post("/api/artifacts/{artifact_id}")
    def artifact_save(artifact_id: str, request: ArtifactSaveRequest) -> dict:
        existing = _seed_artifact_if_missing(artifact_id)

        if existing.get("lock_status") == "locked" and not request.create_revision:
            raise HTTPException(
                status_code=409,
                detail="Artifact is locked. Create a revision or unlock before editing.",
            )
        validated = _validate_novel_spec(request.payload)

        target_id = artifact_id
        parent_revision = request.parent_revision or artifact_id
        revision_history = list(existing.get("revision_history", [artifact_id]))

        if request.create_revision:
            target_id = _new_id("SPEC")
            revision_history.append(target_id)

        payload = validated.model_dump(mode="json")
        payload["metadata"]["id"] = target_id
        payload["revision_id"] = target_id
        payload["parent_revision"] = parent_revision
        payload["revision_history"] = revision_history
        payload["updated_by"] = request.editor
        payload["updated_at"] = datetime.now(tz=UTC).isoformat()

        _write_json(_artifact_path(target_id), payload)
        if request.create_revision:
            existing["revision_history"] = revision_history
            _write_json(_artifact_path(artifact_id), existing)

        return {"artifact_id": target_id, "artifact": payload}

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

    @app.get("/api/export-center")
    def export_center() -> dict:
        paths = [
            REPO_ROOT / "06_EXPORTS",
            REPO_ROOT / "06_EXPORTS" / "editorial",
            REPO_ROOT / "06_EXPORTS" / "benchmarks",
            REPO_ROOT / "06_EXPORTS" / "research",
        ]
        files = []
        for base in paths:
            if not base.exists():
                continue
            for p in sorted(base.glob("**/*")):
                if p.is_file() and p.suffix in {".json", ".md", ".html"}:
                    files.append({
                        "name": p.name,
                        "path": str(p.relative_to(REPO_ROOT)),
                        "size": p.stat().st_size,
                        "format": p.suffix.lstrip("."),
                    })
        return {"exports": files[:500]}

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
