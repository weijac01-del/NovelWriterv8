from __future__ import annotations

import json
import os
import sys
import threading
import time
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
from novelwriter.providers import MockProvider, ProviderRegistry
from novelwriter.composition.contracts import BATCH_REFRESH_OPERATION_FAMILY
from novelwriter.web import app as web_app_module
from novelwriter.web.archive_siege_seed import ARCHIVE_SIEGE_DEMO_PROJECT_ID

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE" / "schemas" / "examples"
MAX_GOLDEN_PATH_POLL_ITERATIONS = 40
GOLDEN_PATH_POLL_INTERVAL_SECONDS = 0.05


class _ImmediateJob:
    def __init__(self, job_id: str):
        self.id = job_id


class _ImmediateQueue:
    def enqueue(self, func, **kwargs):
        exec_kwargs = {
            key: value
            for key, value in kwargs.items()
            if key not in {"result_ttl", "job_timeout", "ttl", "depends_on"}
        }
        func(**exec_kwargs)
        return _ImmediateJob("job-immediate")


class _InlineExecutor:
    def submit(self, func, *args, **kwargs):
        func(*args, **kwargs)

    def shutdown(self, wait: bool = False, cancel_futures: bool = True) -> None:
        return None


def _build_client(tmp_path: Path) -> TestClient:
    os.environ["NOVELWRITER_QUEUE_MODE"] = "degraded_threadpool"
    web_app_module.CHECKPOINT_DIR = tmp_path / "checkpoints"
    web_app_module.EDITORIAL_DIR = tmp_path / "editorial"
    web_app_module.BENCHMARK_DIR = tmp_path / "benchmarks"
    web_app_module.ARTIFACT_DIR = tmp_path / "artifacts"
    web_app_module.REPO_ROOT = tmp_path
    web_app_module.EXAMPLE_DIR = EXAMPLE_DIR

    web_app_module.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.BENCHMARK_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    app = web_app_module.create_app()
    return TestClient(app)


def _seed_checkpoint(checkpoint_dir: Path, project_id: str = "TEST-PROJ") -> None:
    reg = ProviderRegistry()
    mock = MockProvider()
    reg.register(mock.get_config().provider_id, mock)
    engine = ExecutionEngine(provider_registry=reg, checkpoint_dir=checkpoint_dir)
    graph = PipelineFactory.benchmark_pipeline()
    engine.execute(graph=graph, project_id=project_id, initial_context={})


def test_dashboard_and_runs_endpoints(tmp_path: Path):
    client = _build_client(tmp_path)
    _seed_checkpoint(web_app_module.CHECKPOINT_DIR)

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["ok"] is True
    assert health.json()["queue_mode"] == "degraded_threadpool"

    dashboard = client.get("/api/dashboard")
    assert dashboard.status_code == 200
    assert "recent_runs" in dashboard.json()

    runs = client.get("/api/runs")
    assert runs.status_code == 200
    run_rows = runs.json()["runs"]
    assert run_rows

    checkpoint_row = next(row for row in run_rows if row["run_type"] == "checkpoint")
    detail = client.get(f"/api/runs/{checkpoint_row['checkpoint_id']}")
    assert detail.status_code == 200
    assert "timeline" in detail.json()
    assert "graph" in detail.json()

    projects = client.get("/api/projects")
    assert projects.status_code == 200


def test_create_project_persists_setup_context(tmp_path: Path):
    client = _build_client(tmp_path)

    response = client.post(
        "/api/projects",
        json={
            "title": "Signal Fire",
            "workflow_mode": "hybrid",
            "context": {
                "genre": "Fantasy",
                "premise": "A hidden city wakes.",
                "target_chapters": "24",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["setup_context"] == {
        "genre": "Fantasy",
        "premise": "A hidden city wakes.",
        "target_chapters": "24",
    }

    saved = web_app_module._load_project_record(payload["project_id"])
    assert saved.setup_context == payload["setup_context"]
    assert isinstance(saved.spec_id, str) and saved.spec_id.startswith("SPEC-")
    spec_payload = web_app_module._load_artifact_for_read(saved.spec_id)
    assert spec_payload["metadata"]["type"] == "novel_spec"
    assert spec_payload["lock_status"] == "unlocked"
    assert spec_payload["metadata"]["tags"] == []
    assert "Archive Siege" not in json.dumps(spec_payload)
    assert spec_payload["chapter_plan"]["chapter_count"] == 24
    assert spec_payload["chapter_plan"]["chapter_targets"] == [
        f"Chapter {index}: Extend Blueprint chapter intent." for index in range(1, 25)
    ]
    assert spec_payload["commercial_positioning"]["genre"] == "Fantasy"
    assert spec_payload["commercial_positioning"]["promise_statement"] == "A hidden city wakes."
    assert spec_payload["characters"] == []
    assert spec_payload["story_architecture"]["framework_id"] is None


def test_blueprint_provision_endpoint_creates_shell_for_legacy_project(tmp_path: Path):
    client = _build_client(tmp_path)
    created = client.post(
        "/api/projects",
        json={"title": "Legacy Project", "workflow_mode": "hybrid", "context": {}},
    )
    project_id = created.json()["project_id"]
    record = web_app_module._load_project_record(project_id)

    # Simulate a legacy pre-fix project with no spec_id/artifact.
    original_spec_id = record.spec_id
    record = record.model_copy(update={"spec_id": None})
    web_app_module._save_project_record(record)
    if original_spec_id:
        artifact_path = web_app_module._artifact_path(original_spec_id)
        if artifact_path.exists():
            artifact_path.unlink()

    legacy_handoff = client.get(f"/api/projects/{project_id}/handoff-state")
    assert legacy_handoff.status_code == 200
    legacy_body = legacy_handoff.json()
    assert legacy_body["project_lifecycle"] == "setup"
    assert legacy_body["recommended_surfaces"][0]["surface"] == "blueprint"
    assert legacy_body["recommended_surfaces"][0]["label"] == "Create Blueprint"

    first = client.post(f"/api/projects/{project_id}/blueprint/provision")
    assert first.status_code == 200
    body = first.json()
    assert body["created"] is True
    assert isinstance(body["spec_id"], str) and body["spec_id"].startswith("SPEC-")
    assert body["artifact"]["metadata"]["id"] == body["spec_id"]
    assert body["artifact"]["lock_status"] == "unlocked"

    second = client.post(f"/api/projects/{project_id}/blueprint/provision")
    assert second.status_code == 200
    assert second.json()["created"] is False
    assert second.json()["spec_id"] == body["spec_id"]


def test_project_handoff_uses_project_evidence_without_active_session(tmp_path: Path):
    client = _build_client(tmp_path)
    create_response = client.post(
        "/api/projects",
        json={"title": "Signal Fire", "workflow_mode": "hybrid", "context": {}},
    )
    assert create_response.status_code == 200
    project_id = create_response.json()["project_id"]

    record = web_app_module._load_project_record(project_id)
    record.spec_id = "SPEC-TEST-001"
    web_app_module._save_project_record(record)

    spec_payload = {
        "metadata": {
            "id": "SPEC-TEST-001",
            "type": "novel_spec",
            "status": "active",
            "version": "v1.0",
            "created": "2026-04-11",
            "updated": "2026-04-11",
            "depends_on": [],
            "tags": ["blueprint"],
            "provenance": {"source": "generated", "rights": "owned"},
            "summary": "Blueprint for Signal Fire.",
        },
        "lock_status": "locked",
        "revision_id": "SPEC-TEST-001",
        "revision_history": ["SPEC-TEST-001"],
    }
    web_app_module._write_json(web_app_module._artifact_path("SPEC-TEST-001"), spec_payload)
    planning_artifact_id = web_app_module._planning_artifact_id("SPEC-TEST-001")
    web_app_module._write_json(
        web_app_module._artifact_path(planning_artifact_id),
        {
            "metadata": {"id": planning_artifact_id, "type": "interim_planning_board"},
            "spec_id": "SPEC-TEST-001",
            "rows": [{"id": "ROW-001", "chapter_number": 1, "title": "Opening"}],
            "canonical_order": ["ROW-001"],
        },
    )

    response = client.get(f"/api/projects/{project_id}/handoff-state")

    assert response.status_code == 200
    payload = response.json()
    assert payload["workflow_status"] == "running"
    assert payload["workflow_phase"] == "planning_exists_drafting_not_started"
    assert payload["spec_locked"] is True
    assert payload["recommended_surfaces"][0]["surface"] == "planning-studio"


def test_project_handoff_after_project_creation_starts_on_blueprint_shell(tmp_path: Path):
    client = _build_client(tmp_path)
    created = client.post(
        "/api/projects",
        json={"title": "Auto Blueprint", "workflow_mode": "hybrid", "context": {}},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]

    handoff = client.get(f"/api/projects/{project_id}/handoff-state")
    assert handoff.status_code == 200
    body = handoff.json()
    assert body["workflow_status"] == "running"
    assert body["workflow_phase"] == "blueprint_exists_not_locked"
    assert body["project_lifecycle"] == "blueprint_in_progress"
    assert body["spec_locked"] is False
    assert body["progress"]["current_stage"] == "Blueprint"
    assert body["recommended_surfaces"][0]["surface"] == "blueprint"
    assert body["recommended_surfaces"][0]["label"] == "Finish Blueprint"
    assert body["draft_ready"] is False
    assert "Blueprint must be locked before drafting." in body["draft_blockers"]


def test_runs_endpoint_does_not_auto_include_seeded_archive_siege(tmp_path: Path):
    """GET /api/runs must NOT auto-include Archive Siege without explicit seeding.

    The demo run should only appear after a deliberate POST /api/demo/seed call.
    This is the anti-leak guardrail: no seeded flagship runtime appears without
    an explicit bootstrap action.
    """
    client = _build_client(tmp_path)

    runs = client.get("/api/runs")
    assert runs.status_code == 200
    run_ids = [row["checkpoint_id"] for row in runs.json()["runs"]]
    assert (
        "GPRUN-ARCHIVE-SIEGE" not in run_ids
    ), "Archive Siege demo run must not appear in /api/runs without explicit seeding"

    detail = client.get("/api/runs/GPRUN-ARCHIVE-SIEGE")
    assert (
        detail.status_code == 404
    ), "Archive Siege run detail must return 404 before explicit seeding"

    workflow_state = client.get("/api/golden-path/runs/GPRUN-ARCHIVE-SIEGE/workflow-state")
    assert (
        workflow_state.status_code == 404
    ), "Archive Siege workflow-state must return 404 before explicit seeding"


def test_demo_run_appears_with_seeded_markers_after_explicit_seed(tmp_path: Path):
    """After explicit POST /api/demo/seed the Archive Siege run appears in
    /api/runs with the correct demo markers — seeded, seeded_flagship, etc.

    This is a demo-contract-only test.  It requires an explicit seed action
    and must not be used to prove ordinary product truth.
    """
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    runs = client.get("/api/runs")
    assert runs.status_code == 200
    seeded = next(
        (row for row in runs.json()["runs"] if row["checkpoint_id"] == "GPRUN-ARCHIVE-SIEGE"),
        None,
    )
    assert seeded is not None, "Archive Siege run must appear after explicit seed"
    assert seeded["run_type"] == "golden_path"
    assert seeded["seeded"] is True
    assert seeded["runtime_origin"] == "seeded_flagship"
    assert seeded["queue_mode"] == "degraded_threadpool"
    assert seeded["execution_mode"] == "seeded_snapshot"

    detail = client.get("/api/runs/GPRUN-ARCHIVE-SIEGE")
    assert detail.status_code == 200
    assert detail.json()["run_type"] == "golden_path"
    assert detail.json()["workflow_state"]["seeded"] is True
    assert detail.json()["workflow_state"]["queue_mode"] == "degraded_threadpool"

    events = client.get("/api/runs/GPRUN-ARCHIVE-SIEGE/events")
    assert events.status_code == 200
    assert "workflow_completed" in events.text


def test_create_run_and_artifacts_endpoint(tmp_path: Path):
    client = _build_client(tmp_path)

    created = client.post(
        "/api/runs",
        json={"pipeline": "chapter", "project_id": "TEST-PROJ"},
    )
    assert created.status_code == 200
    assert created.json()["status"] == "queued"
    # execution_mode must reflect the actual provider — mock in this environment
    assert "mock" in created.json()["execution_mode"]
    # execution_notice must be explicit that this is mock-only, not framed as
    # working production runtime
    notice = created.json()["execution_notice"]
    assert "mock" in notice.lower()
    assert "real" in notice.lower() or "not configured" in notice.lower()
    run_id = created.json()["run_id"]
    assert run_id.startswith("RUN-")

    artifacts = client.get("/api/artifacts")
    assert artifacts.status_code == 200
    assert isinstance(artifacts.json()["artifacts"], list)

    events = ""
    for _ in range(20):
        response = client.get(f"/api/runs/{run_id}/events")
        assert response.status_code == 200
        events = response.text
        if "run_completed" in events:
            break
        time.sleep(0.05)
    assert "run_completed" in events


def test_runs_filtered_by_project_id(tmp_path: Path):
    client = _build_client(tmp_path)
    _seed_checkpoint(web_app_module.CHECKPOINT_DIR, project_id="PROJ-ALPHA")
    _seed_checkpoint(web_app_module.CHECKPOINT_DIR, project_id="PROJ-BETA")

    alpha_runs = client.get("/api/runs", params={"project_id": "PROJ-ALPHA"})
    assert alpha_runs.status_code == 200
    alpha_run_rows = alpha_runs.json()["runs"]
    assert alpha_run_rows
    assert all(row["project_id"] == "PROJ-ALPHA" for row in alpha_run_rows)

    beta_runs = client.get("/api/runs", params={"project_id": "PROJ-BETA"})
    assert beta_runs.status_code == 200
    beta_run_rows = beta_runs.json()["runs"]
    assert beta_run_rows
    assert all(row["project_id"] == "PROJ-BETA" for row in beta_run_rows)
    alpha_detail = client.get(f"/api/runs/{alpha_run_rows[0]['checkpoint_id']}")
    assert alpha_detail.status_code == 200
    assert alpha_detail.json()["project_id"] == "PROJ-ALPHA"
    assert alpha_detail.json()["project_title"] == "PROJ-ALPHA"


def test_workstation_endpoints_require_project_id(tmp_path: Path):
    client = _build_client(tmp_path)

    graph = client.get("/api/workstation/project-graph")
    assert graph.status_code == 400
    assert (
        graph.json()["detail"]
        == "Project selection is required before loading this project-scoped surface."
    )

    runtime_controls = client.get("/api/workstation/runtime-controls/catalog")
    assert runtime_controls.status_code == 400
    assert (
        runtime_controls.json()["detail"]
        == "Project selection is required before loading this project-scoped surface."
    )


def test_context_inspector_and_examples(tmp_path: Path):
    client = _build_client(tmp_path)

    spec = client.get("/api/examples/novel-spec")
    assert spec.status_code == 409
    assert "requires explicit demo/test opt-in" in spec.json()["detail"]

    spec = client.get("/api/examples/novel-spec", params={"allow_non_live": "true"})
    assert spec.status_code == 200
    assert spec.json()["metadata"]["type"] == "novel_spec"
    assert spec.json()["story_architecture"]["framework_id"] == "save-the-cat"
    assert spec.json()["runtime_controls"]["genre_bundle_id"] == "GB-THRILLER-PSYCHOLOGICAL-V1"
    assert spec.json()["relationships"]
    assert spec.json()["world_rules"]
    assert spec.json()["mode_metadata"]["workflow_mode"] == "hybrid"
    assert spec.json()["governance"]["governing_state"] == "locked"
    assert spec.json()["compiled_governing_snapshot"]["snapshot_id"] == "GSNAP-SPEC-000001"
    assert spec.json()["schema_authority"]["authoritative_layer"] == "src/novelwriter/models.py"
    assert spec.json()["revision_posture"]["non_regression_constraints"]
    assert spec.json()["export_posture"]["release_bundle"]["required_artifacts"]

    bundle = client.get("/api/examples/context-bundle")
    assert bundle.status_code == 200
    assert bundle.json()["metadata"]["type"] == "context_bundle"

    inspect = client.post(
        "/api/context/inspect",
        json={"bundle_json": json.dumps(bundle.json())},
    )
    assert inspect.status_code == 200
    assert "summary" in inspect.json()

    bad = client.post("/api/context/inspect", json={"bundle_json": "{}"})
    assert bad.status_code == 400


def test_golden_path_run_requires_greenlight_then_completes(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "_rq_queue", lambda: _ImmediateQueue())
    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": (
                "A small-town archivist discovers the town's"
                " history is being rewritten in real time."
            ),
            "title": "Archive Siege",
            "genre": "Speculative Thriller",
            "chapter_count": 6,
            "target_word_count": 30000,
        },
    )
    assert created.status_code == 200
    body = created.json()
    assert body["status"] == "awaiting_concept_greenlight"
    assert len(body["concept_candidates"]) == 3
    assert body["input"]["use_ai_drafting"] is True
    project_id = body["project_id"]

    workflow_state = client.get(f"/api/golden-path/runs/{body['run_id']}/workflow-state")
    assert workflow_state.status_code == 200
    workflow_payload = workflow_state.json()
    assert workflow_payload["status"] == "pending"
    assert workflow_payload["semantic_stages"][0]["id"] == "concepting"
    assert workflow_payload["semantic_stages"][0]["status"] == "completed"
    assert workflow_payload["stage_completion"] == {"completed": 1, "total": 5}
    assert workflow_payload["next_required_action"] == "Select a concept and greenlight it to continue."

    project = client.get(f"/api/projects/{project_id}")
    assert project.status_code == 200
    assert project.json()["project_id"] == project_id
    assert project.json()["title"] == "Archive Siege"
    assert project.json()["run_id"] == body["run_id"]

    run_id = body["run_id"]
    choice = body["concept_candidates"][1]["concept"]["metadata"]["id"]
    greenlit = client.post(
        f"/api/golden-path/runs/{run_id}/greenlight",
        json={"concept_id": choice},
    )
    assert greenlit.status_code == 200
    completed = greenlit.json()
    assert completed["status"] == "awaiting_spec_review"
    assert completed["selected_concept_id"] == choice
    assert completed["spec_summary"] is not None
    assert completed["spec_summary"]["valid"] is True
    assert completed["spec_summary"]["workflow_mode"] == "hybrid"
    assert completed["spec_summary"]["governing_state"] in {"locked", "unlocked"}
    spec_detail = client.get(f"/api/artifacts/{completed['spec_id']}")
    assert spec_detail.status_code == 200
    assert spec_detail.json()["artifact_id"] == completed["spec_id"]

    # Lock the spec and continue the pipeline
    locked = client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")
    assert locked.status_code == 200
    initial = locked.json()
    assert initial["status"] == "running"
    assert initial["planning_summary"] is None

    final = client.get(f"/api/golden-path/runs/{run_id}").json()
    assert final["status"] == "completed"
    assert final["spec_locked"] is True
    assert final["planning_summary"] is not None
    assert final["planning_summary"]["chapter_count"] == 6


def test_demo_and_normal_project_records_remain_distinct(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "_rq_queue", lambda: _ImmediateQueue())

    # Explicitly seed the demo project via the dedicated demo endpoint
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": (
                "A meticulous conservator discovers the museum"
                " labels are rewriting themselves overnight."
            ),
            "title": "Glass Index",
            "genre": "Mystery",
            "chapter_count": 4,
            "target_word_count": 22000,
        },
    )
    assert created.status_code == 200
    created_body = created.json()

    projects = client.get("/api/projects")
    assert projects.status_code == 200
    project_rows = {row["project_id"]: row for row in projects.json()["projects"]}

    assert ARCHIVE_SIEGE_DEMO_PROJECT_ID in project_rows
    assert project_rows[ARCHIVE_SIEGE_DEMO_PROJECT_ID]["is_demo"] is True
    assert project_rows[ARCHIVE_SIEGE_DEMO_PROJECT_ID]["title"] == "Archive Siege"

    created_project_id = created_body["project_id"]
    assert created_project_id != ARCHIVE_SIEGE_DEMO_PROJECT_ID
    assert project_rows[created_project_id]["is_demo"] is False
    assert project_rows[created_project_id]["title"] == "Glass Index"


def test_demo_seed_route_still_wires_runtime_controls(tmp_path: Path):
    client = _build_client(tmp_path)

    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    assert seeded.json()["project_id"] == ARCHIVE_SIEGE_DEMO_PROJECT_ID

    runtime = client.get(
        "/api/workstation/runtime-controls/catalog",
        params={"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
    )
    assert runtime.status_code == 200
    payload = runtime.json()
    assert payload["project_id"] == ARCHIVE_SIEGE_DEMO_PROJECT_ID
    assert payload["surfaces"]


def test_non_demo_project_routes_do_not_require_demo_assumptions(tmp_path: Path):
    client = _build_client(tmp_path)

    created = client.post(
        "/api/projects",
        json={"title": "Plain Project", "workflow_mode": "hybrid"},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]
    assert project_id != ARCHIVE_SIEGE_DEMO_PROJECT_ID

    graph = client.get("/api/workstation/project-graph", params={"project_id": project_id})
    assert graph.status_code == 200
    body = graph.json()
    assert body["project_id"] == project_id
    assert body["root_id"] == f"project::{project_id}"
    assert body["surfaced_runtime_controls"] == []
    assert body["chapter_packets"] == []
    assert body["runtime_control_catalog"]["spec_id"] is None
    assert body["runtime_control_catalog"]["selected_framework_id"] is None
    assert body["runtime_control_catalog"]["framework_registry"] == []
    assert body["runtime_control_catalog"]["controls"] == []
    assert body["release_state"]["blockers"] == ["Project Blueprint is not available yet."]

    catalog = client.get(
        "/api/workstation/runtime-controls/catalog", params={"project_id": project_id}
    )
    assert catalog.status_code == 200
    catalog_body = catalog.json()
    assert catalog_body["spec_id"] is None
    assert catalog_body["selected_framework_id"] is None
    assert catalog_body["framework_registry"] == []
    assert catalog_body["controls"] == []

    detail = client.get(
        "/api/workstation/runtime-controls/detail",
        params={
            "project_id": project_id,
            "control_path": "story_architecture.framework_id",
        },
    )
    assert detail.status_code == 404
    assert (
        detail.json()["detail"]
        == "Runtime controls are not available until the project Blueprint exists."
    )

    spec_id = "SPEC-PLAIN-001"
    session_id = f"{project_id}-session"
    web_app_module._write_json(
        web_app_module._golden_path_session_path(session_id),
        {
            "run_id": session_id,
            "project_id": project_id,
            "project_title": "Plain Project",
            "status": "completed",
            "created_at": "2026-04-02T00:00:00Z",
            "updated_at": "2026-04-02T00:00:00Z",
            "prepared": {
                "input": {
                    "title": "Plain Project",
                }
            },
            "spec_review": {},
            "result": {
                "spec_id": spec_id,
                "spec_locked": False,
                "qa_passed": False,
                "revision_applied": False,
                "stages": [],
            },
        },
    )
    web_app_module._write_json(
        web_app_module._artifact_path(spec_id),
        {
            "metadata": {
                "id": spec_id,
                "type": "novel_spec",
                "status": "active",
                "version": "v1.0",
                "created": "2026-04-02",
                "updated": "2026-04-02",
            },
            "story_architecture": {
                "theme_statement": "Truth remains governed by the project itself.",
            },
            "runtime_controls": {},
            "style_controls": {},
        },
    )

    seeded_catalog = client.get(
        "/api/workstation/runtime-controls/catalog", params={"project_id": project_id}
    )
    assert seeded_catalog.status_code == 200
    seeded_body = seeded_catalog.json()
    assert seeded_body["selected_framework_id"] is None
    framework_surface = next(
        item
        for item in seeded_body["controls"]
        if item["control_path"] == "story_architecture.framework_id"
    )
    assert framework_surface["selected_id"] == ""
    assert framework_surface["label"] == "Unselected framework"
    assert "Archive Siege" not in framework_surface["default_behavior"]
    assert "flagship" not in framework_surface["default_behavior"].lower()
    assert "Archive Siege" not in seeded_body["governance_note"]

    seeded_detail = client.get(
        "/api/workstation/runtime-controls/detail",
        params={
            "project_id": project_id,
            "control_path": "story_architecture.framework_id",
        },
    )
    assert seeded_detail.status_code == 200
    seeded_detail_body = seeded_detail.json()
    assert seeded_detail_body["selected_id"] == ""
    assert seeded_detail_body["label"] == "Unselected framework"
    assert "Archive Siege" not in seeded_detail_body["default_behavior"]
    assert all(
        "Archive Siege" not in str(effect) for effect in seeded_detail_body["downstream_effects"]
    )


def test_golden_path_session_load_accepts_modeled_session_state_health(tmp_path: Path):
    _build_client(tmp_path)
    run_id = "GPRUN-HEALTH-VALID"
    web_app_module._write_json(
        web_app_module._golden_path_session_path(run_id),
        {
            "run_id": run_id,
            "project_id": "PROJ-HEALTH-1",
            "project_title": "Health Contract",
            "status": "completed",
            "created_at": "2026-04-22T00:00:00Z",
            "updated_at": "2026-04-22T00:00:00Z",
            "prepared": {"input": {"title": "Health Contract"}},
            "spec_review": {},
            "result": {"stages": []},
            "session_state_health": "loaded",
        },
    )

    session = web_app_module._load_golden_path_session(run_id)
    assert session.session_state_health == "loaded"


def test_golden_path_session_load_rejects_invalid_session_state_health(tmp_path: Path):
    _build_client(tmp_path)
    run_id = "GPRUN-HEALTH-INVALID"
    web_app_module._write_json(
        web_app_module._golden_path_session_path(run_id),
        {
            "run_id": run_id,
            "project_id": "PROJ-HEALTH-2",
            "project_title": "Health Contract",
            "status": "completed",
            "created_at": "2026-04-22T00:00:00Z",
            "updated_at": "2026-04-22T00:00:00Z",
            "prepared": {"input": {"title": "Health Contract"}},
            "spec_review": {},
            "result": {"stages": []},
            "session_state_health": "healthy",
        },
    )

    with pytest.raises(web_app_module.ValidationError):
        web_app_module._load_golden_path_session(run_id)


def test_workstation_route_cluster_matches_frontend_contracts(tmp_path: Path):
    client = _build_client(tmp_path)

    created = client.post(
        "/api/projects",
        json={"title": "Route Contract Project", "workflow_mode": "hybrid"},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]
    ws_params = {"project_id": project_id}

    graph = client.get("/api/workstation/project-graph", params=ws_params)
    assert graph.status_code == 200
    graph_body = graph.json()
    assert {
        "project_id",
        "project_title",
        "nodes",
        "root_id",
        "chapter_packets",
        "runtime_control_catalog",
        "release_state",
    }.issubset(graph_body.keys())

    packets = client.get("/api/workstation/chapter-packets", params=ws_params)
    assert packets.status_code == 404
    packets_body = packets.json()
    assert packets_body["error_code"] == "feature_unavailable"
    assert packets_body["detail"] == "Project spec is not available yet."

    planning = client.get("/api/workstation/planning-grid", params=ws_params)
    assert planning.status_code == 404
    assert planning.json()["error_code"] == "feature_unavailable"
    assert planning.json()["detail"] == "Project spec is not available yet."


def test_non_demo_project_packets_keep_framework_unselected_in_governing_trace(
    tmp_path: Path,
):
    client = _build_client(tmp_path)

    created = client.post(
        "/api/projects",
        json={"title": "Plain Project", "workflow_mode": "hybrid"},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]

    spec_id = "SPEC-PLAIN-TRACE-001"
    session_id = f"{project_id}-session"
    web_app_module._write_json(
        web_app_module._golden_path_session_path(session_id),
        {
            "run_id": session_id,
            "project_id": project_id,
            "project_title": "Plain Project",
            "status": "completed",
            "created_at": "2026-04-02T00:00:00Z",
            "updated_at": "2026-04-02T00:00:00Z",
            "prepared": {"input": {"title": "Plain Project"}},
            "spec_review": {},
            "result": {
                "spec_id": spec_id,
                "spec_locked": False,
                "qa_passed": False,
                "revision_applied": False,
                "stages": [],
            },
        },
    )
    web_app_module._write_json(
        web_app_module._artifact_path(spec_id),
        {
            "metadata": {
                "id": spec_id,
                "type": "novel_spec",
                "status": "active",
                "version": "v1.0",
                "created": "2026-04-02",
                "updated": "2026-04-02",
            },
            "story_architecture": {
                "theme_statement": "Truth remains governed by explicit project state.",
                "framework_notes": "",
            },
            "runtime_controls": {},
            "style_controls": {},
            "chapter_plan": {
                "chapter_count": 2,
                "target_word_count": 4000,
                "chapter_targets": ["Opening turn", "Complication"],
                "pov_plan": "Lead",
            },
        },
    )

    context = web_app_module._project_governing_context(project_id)
    assert context["framework_id"] == ""
    framework_audit = next(
        item
        for item in context["runtime_control_audit"]
        if item["ref_id"] == "runtime:story_architecture.framework_id"
    )
    assert framework_audit["artifact_id"] is None

    bootstrapped = client.post(
        "/api/workstation/chapter-packets/bootstrap",
        params={"project_id": project_id},
    )
    assert bootstrapped.status_code == 200
    packets = client.get(
        "/api/workstation/chapter-packets",
        params={"project_id": project_id},
    )
    assert packets.status_code == 200
    packet = packets.json()["packets"][0]

    assert packet["governing_matrix"]["framework_id"] == ""
    assert packet["trace_metadata"]["framework_id"] == ""
    assert "save-the-cat" not in packet["trace_metadata"]["framework_notes"].lower()

    generated_html = web_app_module._generated_packet_draft_html(packet)
    assert "save-the-cat" not in generated_html.lower()
    assert "no story framework has been selected yet" in generated_html.lower()


def test_create_app_routes_avoid_scattered_demo_constant_branching():
    import inspect

    source = inspect.getsource(web_app_module.create_app)
    assert "ARCHIVE_SIEGE_DEMO_PROJECT_ID" not in source


def test_planning_board_reorder_persists_canonical_order(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "_rq_queue", lambda: _ImmediateQueue())
    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": (
                "A failing theater troupe discovers its scripts"
                " predict disasters before they happen."
            ),
            "title": "Curtain Signals",
            "genre": "Drama",
            "chapter_count": 4,
            "target_word_count": 24000,
        },
    ).json()
    run_id = created["run_id"]
    concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
    client.post(f"/api/golden-path/runs/{run_id}/greenlight", json={"concept_id": concept_id})
    client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")

    board = client.get(f"/api/golden-path/runs/{run_id}/planning-board")
    assert board.status_code == 200
    original = board.json()["chapter_order"]
    reordered = list(reversed(original))
    updated = client.post(
        f"/api/golden-path/runs/{run_id}/planning-board/reorder",
        json={"chapter_ids": reordered, "selected_chapter_id": reordered[0]},
    )
    assert updated.status_code == 200
    assert updated.json()["chapter_order"] == reordered
    artifact_id = updated.json()["artifact_id"]

    reloaded = client.get(f"/api/golden-path/runs/{run_id}/planning-board")
    assert reloaded.status_code == 200
    assert reloaded.json()["chapter_order"] == reordered
    artifact = client.get(f"/api/artifacts/{artifact_id}")
    assert artifact.status_code == 200
    assert artifact.json()["artifact"]["metadata"]["type"] == "planning_board"
    assert artifact.json()["artifact"]["chapter_order"] == reordered

    board_index = client.get("/api/planning-boards")
    assert board_index.status_code == 200
    assert any(
        entry["artifact_id"] == artifact_id for entry in board_index.json()["planning_boards"]
    )

    variant = client.post(
        "/api/planning-boards",
        json={
            "run_id": run_id,
            "variant_key": "alt-structure",
            "branch_label": "Alt Structure",
        },
    )
    assert variant.status_code == 200
    variant_id = variant.json()["artifact_id"]
    assert variant_id != artifact_id

    board_index = client.get("/api/planning-boards").json()["planning_boards"]
    assert any(
        entry["artifact_id"] == variant_id and entry["variant_key"] == "alt-structure"
        for entry in board_index
    )


def test_workflow_state_and_sse_events(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "_rq_queue", lambda: _ImmediateQueue())
    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": (
                "A retired smuggler must decode weather"
                " patterns hiding a map to a vanished city."
            ),
            "title": "Storm Cipher",
            "genre": "Adventure",
            "chapter_count": 3,
            "target_word_count": 20000,
        },
    ).json()
    run_id = created["run_id"]
    concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
    client.post(f"/api/golden-path/runs/{run_id}/greenlight", json={"concept_id": concept_id})
    client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")

    state = client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert state.status_code == 200
    assert state.json()["semantic_stages"]
    assert state.json()["status"] in {"completed", "running"}

    events = client.get(f"/api/golden-path/runs/{run_id}/workflow-events")
    assert events.status_code == 200
    assert "workflow_completed" in events.text

    runs = client.get("/api/runs")
    assert runs.status_code == 200
    row = next(item for item in runs.json()["runs"] if item["checkpoint_id"] == run_id)
    assert row["run_type"] == "golden_path"
    assert row["seeded"] is False
    assert row["queue_mode"] == "degraded_threadpool"
    assert row["execution_mode"] == "rq"

    detail = client.get(f"/api/runs/{run_id}")
    assert detail.status_code == 200
    assert detail.json()["workflow_state"]["queue_mode"] == "degraded_threadpool"
    assert detail.json()["workflow_state"]["execution_mode"] == "rq"

    alias_events = client.get(f"/api/runs/{run_id}/events")
    assert alias_events.status_code == 200
    assert "workflow_completed" in alias_events.text


def test_golden_path_workflow_state_reports_threadpool_fallback(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "RUN_EXECUTOR", _InlineExecutor())

    def _broken_queue():
        raise RuntimeError("redis offline")

    monkeypatch.setattr(web_app_module, "_rq_queue", _broken_queue)
    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": "A cartographer finds tomorrow's roads sketched in yesterday's ash.",
            "title": "Ash Atlas",
            "genre": "Fantasy",
            "chapter_count": 3,
            "target_word_count": 18000,
        },
    ).json()
    run_id = created["run_id"]
    concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
    client.post(f"/api/golden-path/runs/{run_id}/greenlight", json={"concept_id": concept_id})
    locked = client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")
    assert locked.status_code == 200

    state = client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert state.status_code == 200
    body = state.json()
    assert body["queue_mode"] == "degraded_threadpool"
    assert body["execution_mode"] == "threadpool"
    assert body["degraded_fallback_active"] is True
    assert "redis offline" in (body["queue_error"] or "")

    runs = client.get("/api/runs").json()["runs"]
    row = next(item for item in runs if item["checkpoint_id"] == run_id)
    assert row["execution_mode"] == "threadpool"
    assert row["degraded_fallback_active"] is True


def test_lock_and_continue_blocks_when_governance_lock_readiness_fails(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "_rq_queue", lambda: _ImmediateQueue())

    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": "A lighthouse keeper decodes warnings hidden in foghorn patterns.",
            "title": "Fog Signal",
            "genre": "Thriller",
            "chapter_count": 4,
            "target_word_count": 22000,
        },
    ).json()
    run_id = created["run_id"]
    concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
    client.post(f"/api/golden-path/runs/{run_id}/greenlight", json={"concept_id": concept_id})

    def _blocked_lock_gate(
        check_type: str, project_id: str, document_id: str | None = None
    ) -> None:
        raise web_app_module.HTTPException(
            status_code=409,
            detail=f"Governance blocks {check_type}: synthetic lock block for {document_id}",
        )

    monkeypatch.setattr(web_app_module, "_enforce_governance_gate", _blocked_lock_gate)
    locked = client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")
    assert locked.status_code == 409
    assert "Governance blocks lock" in locked.json()["detail"]

    detail = client.get(f"/api/golden-path/runs/{run_id}")
    assert detail.status_code == 200
    assert detail.json()["status"] == "awaiting_spec_review"


def test_lock_and_continue_preserves_mode_specific_lock_posture(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "_rq_queue", lambda: _ImmediateQueue())
    observed_calls: list[tuple[str, str, str | None]] = []

    def _record_gate(check_type: str, project_id: str, document_id: str | None = None) -> None:
        observed_calls.append((check_type, project_id, document_id))

    monkeypatch.setattr(web_app_module, "_enforce_governance_gate", _record_gate)

    def _make_awaiting_spec_run() -> tuple[str, str]:
        created = client.post(
            "/api/golden-path/runs",
            json={
                "seed_idea": "A radio host hears tomorrow's broadcasts one day early.",
                "title": "Tomorrow FM",
                "genre": "Speculative",
                "chapter_count": 4,
                "target_word_count": 18000,
            },
        ).json()
        run_id = created["run_id"]
        concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
        greenlit = client.post(
            f"/api/golden-path/runs/{run_id}/greenlight",
            json={"concept_id": concept_id},
        ).json()
        return run_id, greenlit["spec_id"]

    hybrid_run_id, hybrid_spec_id = _make_awaiting_spec_run()
    hybrid_session = web_app_module._load_golden_path_session(hybrid_run_id)
    assert hybrid_session.spec_review["spec"]["mode_metadata"]["workflow_mode"] == "hybrid"
    client.post(f"/api/golden-path/runs/{hybrid_run_id}/lock-and-continue")

    hybrid_lock_docs = [call[2] for call in observed_calls if call[0] == "lock"]
    assert hybrid_lock_docs == [hybrid_spec_id]

    observed_calls.clear()
    quick_run_id, quick_spec_id = _make_awaiting_spec_run()
    quick_session = web_app_module._load_golden_path_session(quick_run_id)
    quick_session.spec_review["spec"]["mode_metadata"]["workflow_mode"] = "quick_draft"
    web_app_module._save_golden_path_session(quick_session)

    client.post(f"/api/golden-path/runs/{quick_run_id}/lock-and-continue")

    quick_lock_docs = [call[2] for call in observed_calls if call[0] == "lock"]
    assert quick_lock_docs[0] == quick_spec_id
    assert len(quick_lock_docs) == 2
    assert quick_lock_docs[1].startswith("GSNAP-")


def test_lock_and_continue_ready_state_still_succeeds(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "_rq_queue", lambda: _ImmediateQueue())
    gate_calls: list[tuple[str, str, str | None]] = []

    def _ready_gate(check_type: str, project_id: str, document_id: str | None = None) -> None:
        gate_calls.append((check_type, project_id, document_id))

    monkeypatch.setattr(web_app_module, "_enforce_governance_gate", _ready_gate)

    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": "An heir receives letters from a future they caused.",
            "title": "Postmarked Tomorrow",
            "genre": "Drama",
            "chapter_count": 3,
            "target_word_count": 16000,
        },
    ).json()
    run_id = created["run_id"]
    concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
    client.post(f"/api/golden-path/runs/{run_id}/greenlight", json={"concept_id": concept_id})

    locked = client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")
    assert locked.status_code == 200
    assert locked.json()["status"] == "running"
    assert any(call[0] == "lock" for call in gate_calls)


def test_archive_siege_workflow_state_exposes_checkpoint_visibility(tmp_path: Path):
    client = _build_client(tmp_path)

    # Without explicit seeding, workflow-state must return 404 — not in-memory demo payload.
    unseeded = client.get("/api/golden-path/runs/GPRUN-ARCHIVE-SIEGE/workflow-state")
    assert unseeded.status_code == 404, "Workflow state must return 404 before POST /api/demo/seed"

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    state = client.get("/api/golden-path/runs/GPRUN-ARCHIVE-SIEGE/workflow-state")
    assert state.status_code == 200
    body = state.json()
    assert body["run_id"] == "GPRUN-ARCHIVE-SIEGE"
    assert body["active_checkpoint_id"] == "spec"
    assert body["checkpoints"]
    assert any(item["checkpoint_id"] == "revision" for item in body["checkpoints"])


def test_search_and_export_center(tmp_path: Path):
    client = _build_client(tmp_path)
    _seed_checkpoint(web_app_module.CHECKPOINT_DIR)

    stamp = datetime.now(tz=UTC).isoformat()
    (web_app_module.BENCHMARK_DIR / "benchmark_test.json").write_text(
        json.dumps(
            {
                "metadata": {"id": "BENCH-TEST", "created_at": stamp},
                "aggregate_score": 0.77,
                "passed_count": 2,
                "failed_count": 1,
                "provider_id": "mock-provider",
            }
        ),
        encoding="utf-8",
    )

    search = client.get("/api/search", params={"q": "test-proj"})
    assert search.status_code == 200
    assert isinstance(search.json()["results"], list)

    bench = client.get("/api/benchmarks")
    assert bench.status_code == 200
    assert bench.json()["runs"]

    export_center = client.get("/api/export-center")
    assert export_center.status_code == 200
    exports = export_center.json()["exports"]
    assert isinstance(exports, list)

    export_root = web_app_module.REPO_ROOT / "pipeline" / "06_EXPORTS"
    export_root.mkdir(parents=True, exist_ok=True)
    export_path = export_root / "novel.epub"
    export_path.write_text("fake epub bytes", encoding="utf-8")

    export_center = client.get("/api/export-center")
    exports = export_center.json()["exports"]
    match = next((file for file in exports if file["name"] == "novel.epub"), None)
    assert match is not None
    assert match["download_url"].startswith("/api/export-center/download?path=")

    download = client.get(match["download_url"])
    assert download.status_code == 200
    assert download.content == b"fake epub bytes"
    assert "attachment" in download.headers["content-disposition"]

    blocked = client.get("/api/export-center/download", params={"path": "../secrets.txt"})
    assert blocked.status_code == 404


def test_workstation_binder_rename_and_reorder_persist(tmp_path: Path):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    graph = client.get("/api/workstation/project-graph", params=_ws_params)
    assert graph.status_code == 200
    body = graph.json()
    assert body["nodes"]
    assert body["ambiguities"]
    artifact_nodes = [node for node in body["nodes"] if node["id"].startswith("artifact::")]
    assert artifact_nodes
    node_id = artifact_nodes[0]["id"]
    assert any(node["kind"] == "spec" for node in artifact_nodes)

    renamed = client.patch(
        "/api/workstation/project-graph/rename",
        params=_ws_params,
        json={"node_id": node_id, "title": "Renamed Node"},
    )
    assert renamed.status_code == 200
    reread = client.get("/api/workstation/project-graph", params=_ws_params)
    renamed_node = next(node for node in reread.json()["nodes"] if node["id"] == node_id)
    assert renamed_node["title"] == "Renamed Node"

    ordered_ids = [node["id"] for node in artifact_nodes][::-1]
    reordered = client.patch(
        "/api/workstation/project-graph/reorder",
        params=_ws_params,
        json={
            "parent_id": "project::PROJ-001",
            "ordered_ids": ordered_ids,
            "sorted_mode": False,
            "filtered_mode": False,
        },
    )
    assert reordered.status_code == 200
    reread = client.get("/api/workstation/project-graph", params=_ws_params)
    expected_prefix = [node_id.replace("artifact::", "", 1) for node_id in ordered_ids]
    assert reread.json()["canonical_order"][: len(expected_prefix)] == expected_prefix


def test_archive_siege_workstation_graph_surfaces_flagship_metadata(tmp_path: Path):
    client = _build_client(tmp_path)

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=_ws_params)
    assert bootstrap.status_code == 200
    assert bootstrap.json()["packet_count"] >= 3

    graph = client.get("/api/workstation/project-graph", params=_ws_params)
    assert graph.status_code == 200
    body = graph.json()
    assert body["project_title"] == "Archive Siege"
    assert body["flagship_run_id"] == "GPRUN-ARCHIVE-SIEGE"
    assert body["default_artifact_id"] == "SPEC-000001"
    assert body["active_checkpoint_id"] == "spec"
    assert body["checkpoint_states"]
    assert any(item["checkpoint_id"] == "planning" for item in body["checkpoint_states"])
    assert body["surfaced_runtime_controls"]
    assert body["runtime_control_catalog"]
    assert body["chapter_packets"]
    assert body["release_state"]
    control_paths = {item["control_path"] for item in body["surfaced_runtime_controls"]}
    assert "story_architecture.framework_id" in control_paths
    assert "runtime_controls.genre_bundle_id" in control_paths
    export_scopes = {item["scope"] for item in body["export_actions"]}
    assert export_scopes == {"artifact", "checkpoint", "project", "release"}
    release_action = next(item for item in body["export_actions"] if item["scope"] == "release")
    assert release_action["available"] is False
    assert release_action["blocked_reason"]
    planning_checkpoint = next(
        item for item in body["checkpoint_states"] if item["checkpoint_id"] == "planning"
    )
    assert planning_checkpoint["required_artifact_ids"]
    assert planning_checkpoint["validation_state"]["required_count"] >= 5
    artifact_ids = {node["artifact_id"] for node in body["nodes"] if node.get("artifact_id")}
    assert {
        "STRUCT-000001",
        "SCENES-000001",
        "CHARMAP-000001",
        "RELMAP-000001",
        "WORLD-000001",
        "NOTES-000001",
        "PLAN-ARCHIVE-SIEGE-DEFAULT",
    }.issubset(artifact_ids)
    assert any(node["id"].startswith("predraft::") for node in body["nodes"])
    assert any(node["id"].startswith("plan::PLAN-SPEC-000001-") for node in body["nodes"])
    assert any(node["id"].startswith("chapter-packet::") for node in body["nodes"])
    assert "MANU-000002" in artifact_ids


def test_archive_siege_workstation_graph_read_is_read_only_until_explicit_bootstrap(
    tmp_path: Path,
):
    """After explicit seeding, project-graph reads must be truly read-only.

    The graph endpoint must not create new artifact files or modify the
    workstation state file.  This test seeds the demo project (so artifacts
    are on disk), then manually writes a workstation state that has no
    chapter_packet_current_ids, and verifies the graph read does not produce
    any new artifact files and leaves the state file exactly as written.
    """
    client = _build_client(tmp_path)

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    state_file = (
        web_app_module.CHECKPOINT_DIR / f"workstation-state-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}.json"
    )
    state = web_app_module._default_workstation_state(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
    state["revision"] = 7
    state.pop("binder_order", None)
    state.pop("binder_titles", None)
    state.pop("checkpoint_reviews", None)
    state.pop("chapter_packet_current_ids", None)
    state_file.write_text(json.dumps(state), encoding="utf-8")
    before_state = state_file.read_text(encoding="utf-8")

    # Record all artifact files before the graph read.
    artifacts_before = set(web_app_module.ARTIFACT_DIR.glob("*.json"))

    graph = client.get("/api/workstation/project-graph", params=_ws_params)
    assert graph.status_code == 200
    body = graph.json()

    # The workstation state file must be unchanged by a read-only endpoint.
    assert (
        state_file.read_text(encoding="utf-8") == before_state
    ), "project-graph must not modify the workstation state file"
    # The graph read must not create any new artifact files as a side-effect.
    assert (
        set(web_app_module.ARTIFACT_DIR.glob("*.json")) == artifacts_before
    ), "project-graph must not create new artifact files"
    # The response must be well-formed regardless of state contents.
    assert body["project_id"] == ARCHIVE_SIEGE_DEMO_PROJECT_ID
    assert body["nodes"]


def test_archive_siege_chapter_packet_reads_require_explicit_bootstrap(tmp_path: Path):
    client = _build_client(tmp_path)

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    state_file = (
        web_app_module.CHECKPOINT_DIR / f"workstation-state-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}.json"
    )

    packets = client.get("/api/workstation/chapter-packets", params=_ws_params)
    assert packets.status_code == 404
    assert not state_file.exists()
    assert not any(web_app_module.ARTIFACT_DIR.glob("CHPK-ARCHIVE-*.json"))


def test_archive_siege_checkpoint_review_and_export_packages(tmp_path: Path):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    reviewed = client.patch(
        "/api/workstation/checkpoints/planning",
        params=_ws_params,
        json={"status": "approved", "note": "Planning accepted for draft handoff."},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["ok"] is True
    assert reviewed.json()["checkpoint"]["checkpoint_id"] == "planning"
    assert reviewed.json()["checkpoint"]["review_status"] == "approved"
    assert reviewed.json()["checkpoint"]["review_note"] == "Planning accepted for draft handoff."

    artifact_export = client.post(
        "/api/workstation/export-package",
        params=_ws_params,
        json={"scope": "artifact", "artifact_id": "SPEC-000001", "checkpoint_id": "spec"},
    )
    assert artifact_export.status_code == 200
    assert artifact_export.json()["scope"] == "artifact"
    assert artifact_export.json()["label"] == "Artifact export: SPEC-000001"
    artifact_path = web_app_module.REPO_ROOT / artifact_export.json()["path"]
    assert artifact_path.exists()
    artifact_bundle = json.loads(artifact_path.read_text(encoding="utf-8"))
    assert artifact_bundle["artifact_id"] == "SPEC-000001"

    checkpoint_export = client.post(
        "/api/workstation/export-package",
        params=_ws_params,
        json={
            "scope": "checkpoint",
            "artifact_id": "PLAN-ARCHIVE-SIEGE-DEFAULT",
            "checkpoint_id": "planning",
        },
    )
    assert checkpoint_export.status_code == 200
    assert checkpoint_export.json()["scope"] == "checkpoint"
    assert checkpoint_export.json()["label"] == "Checkpoint export: Planning"
    checkpoint_path = web_app_module.REPO_ROOT / checkpoint_export.json()["path"]
    assert checkpoint_path.exists()
    checkpoint_bundle = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    assert checkpoint_bundle["checkpoint"]["checkpoint_id"] == "planning"
    assert {
        "STRUCT-000001",
        "SCENES-000001",
        "CHARMAP-000001",
        "RELMAP-000001",
        "WORLD-000001",
        "NOTES-000001",
        "PLAN-ARCHIVE-SIEGE-DEFAULT",
    }.issubset(set(checkpoint_bundle["artifacts"]))

    project_export = client.post(
        "/api/workstation/export-package", params=_ws_params, json={"scope": "project"}
    )
    assert project_export.status_code == 200
    assert project_export.json()["scope"] == "project"
    assert project_export.json()["label"] == "Project export: Archive Siege working bundle"
    project_path = web_app_module.REPO_ROOT / project_export.json()["path"]
    assert project_path.exists()
    project_bundle = json.loads(project_path.read_text(encoding="utf-8"))
    assert project_bundle["project_title"] == "Archive Siege"
    assert project_bundle["checkpoint_states"]
    assert project_bundle["runtime_controls"]
    assert project_bundle["predraft_artifacts"]
    assert project_bundle["chapter_packets"]
    assert project_bundle["release_state"]

    release_export = client.post(
        "/api/workstation/export-package", params=_ws_params, json={"scope": "release"}
    )
    assert release_export.status_code == 409


def test_archive_siege_runtime_controls_require_lock_discipline_and_surface_catalog(tmp_path: Path):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    catalog = client.get("/api/workstation/runtime-controls/catalog", params=_ws_params)
    assert catalog.status_code == 200
    catalog_body = catalog.json()
    assert catalog_body["selected_framework_id"] == "save-the-cat"
    assert catalog_body["controls"]
    assert any(
        item["control_path"] == "runtime_controls.style_preset_id"
        for item in catalog_body["controls"]
    )
    assert any(
        item["control_path"] == "runtime_controls.selected_packs.scene_lexicon_pack_id"
        for item in catalog_body["controls"]
    )
    assert all(
        item["control_path"] != "runtime_controls.selected_packs.voice_pack_id"
        for item in catalog_body["controls"]
    )
    assert all(
        item["control_path"] != "runtime_controls.selected_packs.diction_pack_id"
        for item in catalog_body["controls"]
    )
    assert all(
        item["control_path"] != "runtime_controls.selected_packs.phrase_pattern_pack_id"
        for item in catalog_body["controls"]
    )
    editorial_controls = [
        item
        for item in catalog_body["controls"]
        if item["control_path"].startswith("runtime_controls.selected_packs.")
    ]
    assert editorial_controls
    promoted_control_paths = {
        "runtime_controls.selected_packs.scene_lexicon_pack_id",
    }
    assert all(
        str(item.get("source_path", "")).startswith("libraries/editorial_packs/promoted_runtime/")
        for item in editorial_controls
        if item["control_path"] in promoted_control_paths
    )
    assert all(
        str(item.get("source_path", "")).startswith("libraries/editorial_packs/")
        for item in editorial_controls
    )

    detail = client.get(
        "/api/workstation/runtime-controls/detail",
        params={
            "control_path": "runtime_controls.style_preset_id",
            "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID,
        },
    )
    assert detail.status_code == 200
    detail_body = detail.json()
    assert detail_body["selected_id"] == "SP-SUSPENSE-CLIPPED-V1"
    assert len(detail_body["options"]) >= 2
    assert detail_body["payload_preview"] is not None
    assert detail_body["downstream_effects"]

    locked_update = client.patch(
        "/api/workstation/runtime-controls/story_architecture.framework_id",
        params=_ws_params,
        json={"selected_id": "4-act"},
    )
    assert locked_update.status_code == 409

    change_request = client.post(
        "/api/workstation/spec-change-requests",
        params=_ws_params,
        json={
            "rationale": "Archive Siege should test a four-act escalation pass.",
            "requested_changes": [
                {
                    "field_path": "story_architecture.framework_id",
                    "current_value": "save-the-cat",
                    "requested_value": "4-act",
                    "rationale": "Trial a four-act commercial escalation model.",
                }
            ],
        },
    )
    assert change_request.status_code == 200
    assert change_request.json()["request_id"].startswith("SCR-")
    assert change_request.json()["artifact"]["approval_status"] == "pending"

    client.post("/api/artifacts/SPEC-000001/unlock")
    planning_before = client.get("/api/workstation/planning-grid", params=_ws_params).json()
    update = client.patch(
        "/api/workstation/runtime-controls/story_architecture.framework_id",
        params=_ws_params,
        json={"selected_id": "4-act"},
    )
    assert update.status_code == 200
    assert update.json()["selected_id"] == "4-act"
    assert update.json()["planning_updated"] is True

    spec_detail = client.get("/api/artifacts/SPEC-000001")
    assert spec_detail.status_code == 200
    # Legacy ID "4-act" resolves to governed ID "chapter_24" when persisted
    assert spec_detail.json()["artifact"]["story_architecture"]["framework_id"] == "chapter_24"

    planning_after = client.get("/api/workstation/planning-grid", params=_ws_params).json()
    before_roles = [row["structure_role"] for row in planning_before["rows"]]
    after_roles = [row["structure_role"] for row in planning_after["rows"]]
    assert before_roles != after_roles


def test_archive_siege_chapter_packet_flow_respects_ordering_and_visible_gates(tmp_path: Path):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=_ws_params)
    assert bootstrap.status_code == 200
    assert bootstrap.json()["packet_count"] >= 3

    packets = client.get("/api/workstation/chapter-packets", params=_ws_params)
    assert packets.status_code == 200
    packet_body = packets.json()
    assert packet_body["packets"]
    assert packet_body["release_state"]["ready"] is False
    assert all(packet["queue_state"] == "planned" for packet in packet_body["packets"])
    assert all(packet["approval_status"] == "pending" for packet in packet_body["packets"])
    chapter_two = next(
        packet for packet in packet_body["packets"] if packet["packet_id"] == "CHPK-ARCHIVE-002"
    )
    assert not chapter_two["revision_tasks"]
    assert any(
        "drafting has not started" in reason.lower() for reason in chapter_two["blocking_reasons"]
    )

    blocked = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/draft", params=_ws_params
    )
    assert blocked.status_code == 409

    reviewed = client.patch(
        "/api/workstation/checkpoints/planning",
        params=_ws_params,
        json={"status": "approved", "note": "Planning is approved for chapter production."},
    )
    assert reviewed.status_code == 200

    drafted = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/draft", params=_ws_params
    )
    assert drafted.status_code == 200
    drafted_packet = drafted.json()["packet"]
    assert drafted_packet["queue_state"] == "continuity_review"
    assert drafted_packet["governed_by_spec_revision_id"] == "SPEC-000001"
    assert drafted_packet["structure_artifact_id"] == "STRUCT-000001"
    assert drafted_packet["scene_plan_artifact_id"] == "SCENES-000001"
    assert drafted_packet["governing_matrix"]["spec_revision_id"] == "SPEC-000001"
    assert drafted_packet["governing_matrix"]["framework_id"] == "save-the-cat"
    assert (
        drafted_packet["governing_matrix"]["predraft_refs"]["structure_model"]["artifact_id"]
        == "STRUCT-000001"
    )
    assert drafted_packet["governing_matrix"]["runtime_control_obligations"]
    # Archive Siege is a hybrid project; mode derives from project record, not hardcoded.
    assert drafted_packet["mode_metadata"]["workflow_mode"] in ("hybrid", "quick_draft")
    assert drafted_packet["governance"]["reconcile_state"] == "required"
    assert drafted_packet["compiled_governing_snapshot"]["snapshot_id"] == "GSNAP-SPEC-000001"
    assert drafted_packet["chapter_brief"]["document_type"] == "chapter_brief"
    assert drafted_packet["chapter_draft"]["document_type"] == "chapter_draft"
    assert any(item["relation"] == "governs" for item in drafted_packet["dependencies"])
    assert drafted_packet["trace_metadata"]["draft_execution"]["mode"] == "chapter-packet"
    assert (
        drafted_packet["trace_metadata"]["draft_execution"]["active_controls"]["genre_bundle_id"]
        == "GB-THRILLER-PSYCHOLOGICAL-V1"
    )
    assert drafted_packet["trace_metadata"]["draft_execution"]["scene_lexicon_pack_id"]
    assert "Scene lexicon:" in (drafted_packet.get("manuscript_html") or "")
    assert (
        drafted_packet["trace_metadata"]["predraft_refs"]["structure_artifact_id"]
        == "STRUCT-000001"
    )
    assert drafted_packet["trace_metadata"]["workflow_mode"] in ("hybrid", "quick_draft")
    assert drafted_packet["continuity_proposals"]
    assert drafted_packet["continuity_proposals"][0]["source_refs"]
    assert drafted_packet["continuity_proposals"][0]["impacted_refs"]
    assert drafted_packet["continuity_proposals"][0]["upstream_rationale"]
    assert drafted_packet["continuity_proposals"][0]["ledger_effect_preview"]

    continuity = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/continuity/review",
        params=_ws_params,
        json={
            "decisions": [
                {
                    "proposal_id": proposal["proposal_id"],
                    "decision": "reject",
                }
                for proposal in drafted_packet["continuity_proposals"]
            ]
        },
    )
    assert continuity.status_code == 200
    continuity_packet = continuity.json()["packet"]
    assert continuity_packet["queue_state"] == "qa_blocked"
    assert all(
        proposal["status"] == "rejected" for proposal in continuity_packet["continuity_proposals"]
    )

    qa = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/qa-rerun", params=_ws_params
    )
    assert qa.status_code == 200
    qa_packet = qa.json()["packet"]
    assert qa_packet["queue_state"] == "qa_blocked"
    assert not qa_packet["revision_tasks"]
    assert all(gate["status"] == "pass" for gate in qa_packet["qa_gate_results"])
    assert qa_packet["qa_gate_results"][0]["source_refs"]
    assert qa_packet["qa_gate_results"][0]["expected_signals"]
    assert qa_packet["qa_gate_results"][0]["observed_signals"]
    assert qa_packet["qa_gate_results"][0]["decision_basis"]

    approved = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/approval",
        params=_ws_params,
        json={"status": "approved"},
    )
    assert approved.status_code == 200
    approved_packet = approved.json()["packet"]
    assert approved_packet["queue_state"] == "approved"
    assert approved_packet["approval_status"] == "approved"

    drafted_two = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-002/draft", params=_ws_params
    )
    assert drafted_two.status_code == 200
    chapter_two_drafted = drafted_two.json()["packet"]
    assert chapter_two_drafted["queue_state"] == "continuity_review"

    if chapter_two_drafted["continuity_proposals"]:
        continuity_two = client.post(
            "/api/workstation/chapter-packets/CHPK-ARCHIVE-002/continuity/review",
            params=_ws_params,
            json={
                "decisions": [
                    {
                        "proposal_id": proposal["proposal_id"],
                        "decision": "reject",
                    }
                    for proposal in chapter_two_drafted["continuity_proposals"]
                ]
            },
        )
        assert continuity_two.status_code == 200

    chapter_two_qa = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-002/qa-rerun", params=_ws_params
    )
    assert chapter_two_qa.status_code == 200
    chapter_two_for_revision = chapter_two_qa.json()["packet"]
    if chapter_two_for_revision["queue_state"] != "revision_required":
        rejected_two = client.post(
            "/api/workstation/chapter-packets/CHPK-ARCHIVE-002/approval",
            params=_ws_params,
            json={"status": "rejected", "note": "Writer requested another pass."},
        )
        assert rejected_two.status_code == 200
        chapter_two_for_revision = rejected_two.json()["packet"]
    assert chapter_two_for_revision["queue_state"] == "revision_required"

    revision = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-002/revision",
        params=_ws_params,
        json={
            "lane": "developmental",
            "task_ids": [task["task_id"] for task in chapter_two_for_revision["revision_tasks"]],
        },
    )
    assert revision.status_code == 200
    revision_packet = revision.json()["packet"]
    assert revision_packet["queue_state"] == "qa_blocked"
    if revision_packet["revision_tasks"]:
        assert revision_packet["revision_tasks"][0]["failed_gate_ids"]
        assert revision_packet["revision_tasks"][0]["closure_requirements"]
        assert revision_packet["revision_tasks"][0]["closure_evidence"]
        assert revision_packet["revision_tasks"][0]["resolved_obligation_ids"]


def test_archive_siege_release_export_requires_provenance_even_when_packets_are_approved(
    tmp_path: Path,
):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=_ws_params)
    assert bootstrap.status_code == 200

    seeded = client.get("/api/workstation/chapter-packets", params=_ws_params)
    assert seeded.status_code == 200
    for index, packet in enumerate(seeded.json()["packets"]):
        artifact_path = web_app_module.ARTIFACT_DIR / f"{packet['artifact_id']}.json"
        payload = json.loads(artifact_path.read_text(encoding="utf-8"))
        payload["queue_state"] = "approved"
        payload["approval_status"] = "approved"
        payload["blocking_reasons"] = []
        payload["continuity_proposals"] = [
            {**proposal, "status": "committed", "validation_notes": "OK"}
            for proposal in payload.get("continuity_proposals", [])
        ]
        payload["qa_gate_results"] = [
            {**gate, "status": "pass", "notes": gate.get("notes") or "Approved for release."}
            for gate in payload.get("qa_gate_results", [])
        ]
        payload["revision_tasks"] = [
            {
                **task,
                "status": "completed",
                "closure_evidence": task.get("closure_evidence") or ["Manual closure accepted."],
            }
            for task in payload.get("revision_tasks", [])
        ]
        if index == 0:
            payload["governing_matrix"]["predraft_refs"]["structure_model"]["revision_id"] = None
        artifact_path.write_text(json.dumps(payload), encoding="utf-8")

    release_export = client.post(
        "/api/workstation/export-package", params=_ws_params, json={"scope": "release"}
    )
    assert release_export.status_code == 409
    assert "provenance" in release_export.json()["detail"].lower()


def test_archive_siege_release_export_succeeds_once_all_packets_are_approved(tmp_path: Path):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=_ws_params)
    assert bootstrap.status_code == 200

    seeded = client.get("/api/workstation/chapter-packets", params=_ws_params)
    assert seeded.status_code == 200
    for packet in seeded.json()["packets"]:
        artifact_path = web_app_module.ARTIFACT_DIR / f"{packet['artifact_id']}.json"
        payload = json.loads(artifact_path.read_text(encoding="utf-8"))
        payload["queue_state"] = "approved"
        payload["approval_status"] = "approved"
        payload["blocking_reasons"] = []
        payload["continuity_proposals"] = [
            {**proposal, "status": "committed", "validation_notes": "OK"}
            for proposal in payload.get("continuity_proposals", [])
        ]
        payload["qa_gate_results"] = [
            {**gate, "status": "pass", "notes": gate.get("notes") or "Approved for release."}
            for gate in payload.get("qa_gate_results", [])
        ]
        payload["revision_tasks"] = [
            {
                **task,
                "status": "completed",
                "closure_evidence": task.get("closure_evidence") or ["Manual closure accepted."],
            }
            for task in payload.get("revision_tasks", [])
        ]
        artifact_path.write_text(json.dumps(payload), encoding="utf-8")

    release_export = client.post(
        "/api/workstation/export-package", params=_ws_params, json={"scope": "release"}
    )
    assert release_export.status_code == 200
    assert release_export.json()["scope"] == "release"
    assert release_export.json()["label"] == "Release export: Archive Siege"
    release_path = web_app_module.REPO_ROOT / release_export.json()["path"]
    assert release_path.exists()
    release_bundle = json.loads(release_path.read_text(encoding="utf-8"))
    assert release_bundle["release_manifest"]["release_ready"] is True
    assert release_bundle["release_manifest"]["governing_spec_revision_id"] == "SPEC-000001"
    assert release_bundle["release_manifest"]["predraft_revision_ids"]["structure_model"]
    assert release_bundle["release_manifest"]["runtime_control_audit"]
    assert release_bundle["release_manifest"]["export_posture"]["release_bundle"][
        "required_artifacts"
    ]
    assert release_bundle["approved_manuscript"]
    assert release_bundle["chapter_packets"]
    assert release_bundle["chapter_release_records"]
    assert release_bundle["qa_results"]
    assert release_bundle["revision_log"]
    assert release_bundle["release_state"]["provenance_complete"] is True
    assert release_bundle["provenance_manifest"]["predraft_artifacts"]
    assert release_bundle["provenance_manifest"]["runtime_controls"]
    assert release_bundle["provenance_manifest"]["chapter_packet_revisions"]
    assert release_bundle["provenance_manifest"]["release_blockers"] == []


def test_workstation_planning_edit_and_reorder_rules(tmp_path: Path):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    planning = client.get("/api/workstation/planning-grid", params=_ws_params)
    assert planning.status_code == 200
    assert planning.json()["planning_artifact_id"] == "SCENES-000001"
    assert planning.json()["planning_model"] == "scene_plan"
    assert planning.json()["planning_source"] == "Archive Siege scene_plan artifact"
    assert planning.json()["framework_id"] == "save-the-cat"
    assert planning.json()["governed_by_spec_revision_id"] == "SPEC-000001"
    assert planning.json()["validation_state"]["required_count"] >= 5
    assert planning.json()["ambiguities"]
    rows = planning.json()["rows"]
    assert rows
    row_id = rows[0]["id"]

    edited = client.patch(
        f"/api/workstation/planning-grid/{row_id}",
        params={"spec_id": "SPEC-000001", "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
        json={"status": "drafting", "target_words": 1200},
    )
    assert edited.status_code == 200
    refreshed = client.get("/api/workstation/planning-grid", params=_ws_params)
    updated_row = next(row for row in refreshed.json()["rows"] if row["id"] == row_id)
    assert updated_row["status"] == "drafting"
    assert updated_row["target_words"] == 1200
    scene_notes_update = client.patch(
        f"/api/workstation/planning-grid/{row_id}",
        params={"spec_id": "SPEC-000001", "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
        json={
            "title": "Inventory of the Dead Revised",
            "notes": "<p>Keep the <strong>breach</strong> visible on the page.</p>",
        },
    )
    assert scene_notes_update.status_code == 200
    refreshed = client.get("/api/workstation/planning-grid", params=_ws_params)
    updated_row = next(row for row in refreshed.json()["rows"] if row["id"] == row_id)
    assert updated_row["title"] == "Inventory of the Dead Revised"
    assert updated_row["notes"] == "<p>Keep the <strong>breach</strong> visible on the page.</p>"
    assert refreshed.json()["sequence_notes"] == ""
    assert refreshed.json()["planning_notes"] == ""

    sequence_notes_update = client.patch(
        "/api/workstation/planning-documents/sequence_notes",
        params={"spec_id": "SPEC-000001", "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
        json={"notes": "Shift the reveal later to protect pacing."},
    )
    assert sequence_notes_update.status_code == 200

    planning_notes_update = client.patch(
        "/api/workstation/planning-documents/planning_notes",
        params={"spec_id": "SPEC-000001", "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
        json={"notes": "Draft chapter packets only after Blueprint dependencies are clear."},
    )
    assert planning_notes_update.status_code == 200

    notes_refreshed = client.get("/api/workstation/planning-grid", params=_ws_params)
    assert notes_refreshed.status_code == 200
    assert notes_refreshed.json()["sequence_notes"] == "Shift the reveal later to protect pacing."
    assert (
        notes_refreshed.json()["planning_notes"]
        == "Draft chapter packets only after Blueprint dependencies are clear."
    )

    blocked = client.post(
        "/api/workstation/planning-grid/reorder",
        params={"spec_id": "SPEC-000001", "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
        json={
            "ordered_ids": [row["id"] for row in rows],
            "sorted_mode": True,
            "filtered_mode": False,
        },
    )
    assert blocked.status_code == 409

    state_file = web_app_module.CHECKPOINT_DIR / "workstation-state-PROJ-001.json"
    # Read-only planning request should not mutate persistent state.
    if state_file.exists():
        prior = state_file.read_text(encoding="utf-8")
        readonly = client.get(
            "/api/workstation/planning-grid",
            params={"sort_by": "target_words", "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
        )
        assert readonly.status_code == 200
        assert state_file.read_text(encoding="utf-8") == prior

    planning_artifact_path = web_app_module.ARTIFACT_DIR / "SCENES-000001.json"
    assert planning_artifact_path.exists()

    bootstrap = client.post(
        "/api/workstation/chapter-packets/bootstrap",
        params={"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
    )
    assert bootstrap.status_code == 200
    packets = client.get(
        "/api/workstation/chapter-packets",
        params={"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
    )
    assert packets.status_code == 200
    packet_id = packets.json()["packets"][0]["packet_id"]

    packet_update = client.patch(
        f"/api/workstation/chapter-packets/{packet_id}/planning",
        params={"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
        json={"title": "Planning Studio Chapter", "planning_notes": "Packet planning note"},
    )
    assert packet_update.status_code == 200
    refreshed_packets = client.get(
        "/api/workstation/chapter-packets",
        params={"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
    )
    updated_packet = next(
        packet for packet in refreshed_packets.json()["packets"] if packet["packet_id"] == packet_id
    )
    assert updated_packet["title"] == "Planning Studio Chapter"
    assert updated_packet["planning_snapshot"]["planning_notes"] == "Packet planning note"

    rich_packet_update = client.patch(
        f"/api/workstation/chapter-packets/{packet_id}/planning",
        params={"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
        json={
            "title": "Planning Studio Chapter",
            "planning_notes": "<p>Packet <strong>planning</strong> note</p>",
        },
    )
    assert rich_packet_update.status_code == 200
    refreshed_packets = client.get(
        "/api/workstation/chapter-packets",
        params={"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID},
    )
    updated_packet = next(
        packet for packet in refreshed_packets.json()["packets"] if packet["packet_id"] == packet_id
    )
    assert (
        updated_packet["planning_snapshot"]["planning_notes"]
        == "<p>Packet <strong>planning</strong> note</p>"
    )


def test_rich_text_notes_strip_markup_for_backend_context_helpers(tmp_path: Path):
    rich_text_notes = (
        "<p>Keep the <strong>breach</strong> visible.</p><ul><li>Land the reveal</li></ul>"
    )
    rich_packet_summary = (
        "<p>Packet <strong>summary</strong>.</p><ul><li>Track the breach</li></ul>"
    )

    assert (
        web_app_module._rich_text_to_plain_text(rich_text_notes)
        == "Keep the breach visible.\n- Land the reveal"
    )
    assert web_app_module._chapter_context_text(
        row={"title": "Opening Move", "notes": rich_text_notes}
    ) == ("opening move keep the breach visible.\n- land the reveal")

    packet = {
        "chapter_id": "CH-TEST-001",
        "chapter_number": 1,
        "title": "Opening Move",
        "planning_snapshot": {
            "summary": rich_packet_summary,
            "structure_role": "Opening image",
            "pov": "Mara Vale",
            "target_words": 1800,
            "key_events": ["Breach evidence surfaces"],
        },
    }
    matrix = web_app_module._archive_siege_governing_matrix(
        packet=packet,
        spec_payload=web_app_module._archive_siege_spec_payload(),
        row={
            "chapter_number": 1,
            "title": "Opening Move",
            "notes": "",
            "structure_role": "Opening image",
            "pov": "Mara Vale",
            "target_words": 1800,
            "key_events": ["Breach evidence surfaces"],
        },
    )
    assert matrix["scene_obligations"][0]["summary"] == "Packet summary.\n- Track the breach"
    assert matrix["scene_obligations"][0]["expected_signals"] == [
        "Packet summary.\n- Track the breach"
    ]
    assert "<" not in json.dumps(matrix)

    continuity_entries = web_app_module._draft_continuity_entries(packet)
    assert continuity_entries[0]["value"] == "Packet summary.\n- Track the breach"
    assert "<" not in continuity_entries[0]["value"]

    assert web_app_module._chapter_context_text(packet=packet, row={"title": "Opening Move"}) == (
        "opening move opening move packet summary.\n- track the breach breach evidence surfaces"
    )


def test_artifact_lock_conflict_and_revision_safe_save(tmp_path: Path):
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    detail = client.get("/api/artifacts/SPEC-000001")
    artifact = detail.json()["artifact"]

    lock = client.post("/api/artifacts/SPEC-000001/lock", json={"editor": "editor-a"})
    assert lock.status_code == 200

    blocked = client.post(
        "/api/artifacts/SPEC-000001",
        json={"payload": artifact, "editor": "editor-b", "create_revision": False},
    )
    assert blocked.status_code == 409

    revision = client.post(
        "/api/artifacts/SPEC-000001",
        json={
            "payload": artifact,
            "editor": "editor-b",
            "create_revision": True,
            "parent_revision": "SPEC-000001",
        },
    )
    assert revision.status_code == 200
    assert revision.json()["save"]["created_revision"] is True


def test_index_html_contains_major_surfaces(tmp_path: Path):
    client = _build_client(tmp_path)
    page = client.get("/")
    assert page.status_code == 200
    html = page.text
    assert "Dashboard" in html
    assert "Projects & Runs" in html
    assert "Run Workstation" in html
    assert "Artifact Explorer" in html
    assert "Command palette" in html or "⌘K" in html


def test_artifact_edit_lock_revision_and_diff(tmp_path: Path):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    base = client.get("/api/artifacts/SPEC-000001")
    assert base.status_code == 200
    artifact = base.json()["artifact"]
    assert artifact["lock_status"] == "locked"

    blocked = client.post(
        "/api/artifacts/SPEC-000001",
        json={"payload": artifact, "editor": "tester"},
    )
    assert blocked.status_code == 409

    saved = client.post(
        "/api/artifacts/SPEC-000001",
        json={"payload": artifact, "editor": "tester", "create_revision": True},
    )
    assert saved.status_code == 200
    revision_id = saved.json()["artifact_id"]
    assert revision_id.startswith("SPEC-")
    assert revision_id != "SPEC-000001"

    history = client.get("/api/artifacts/SPEC-000001/history")
    assert history.status_code == 200
    assert revision_id in [entry["revision_id"] for entry in history.json()["revisions"]]
    assert history.json()["current_revision"] == "SPEC-000001"

    lineage = client.get("/api/artifacts/SPEC-000001/lineage")
    assert lineage.status_code == 200
    assert lineage.json()["revision_history"]
    assert any(
        edge["from"] == "SPEC-000001" and edge["to"] == revision_id
        for edge in lineage.json()["lineage"]["edges"]
    )

    diff = client.get(f"/api/artifacts/{revision_id}/diff/SPEC-000001")
    assert diff.status_code == 200
    diff_body = diff.json()
    assert isinstance(diff_body["diff"], str)
    assert "changed_fields" in diff_body
    assert diff_body["metadata"]["changed_field_count"] > 0
    assert any(item["field"] == "revision_id" for item in diff_body["changed_fields"])


def test_artifact_validate_and_lock_unlock(tmp_path: Path):
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    base = client.get("/api/artifacts/SPEC-000001")
    artifact = base.json()["artifact"]

    valid = client.post("/api/artifacts/SPEC-000001/validate", json={"payload": artifact})
    assert valid.status_code == 200
    assert valid.json()["ok"] is True
    assert valid.json()["status"] == "passed"
    assert valid.json()["summary"]["error_count"] == 0

    unlocked = client.post("/api/artifacts/SPEC-000001/unlock")
    assert unlocked.status_code == 200
    assert unlocked.json()["artifact"]["lock_status"] == "unlocked"
    assert unlocked.json()["lock"]["status"] == "unlocked"

    locked = client.post("/api/artifacts/SPEC-000001/lock", json={"editor": "tester-a"})
    assert locked.status_code == 200
    assert locked.json()["artifact"]["lock_status"] == "locked"
    assert locked.json()["lock"]["locked_by"] == "tester-a"


def test_artifact_validate_lock_blocks_invalid_specs(tmp_path: Path):
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    artifact_path = web_app_module.ARTIFACT_DIR / "SPEC-000001.json"
    client.post("/api/artifacts/SPEC-000001/unlock")
    seeded = client.get("/api/artifacts/SPEC-000001")
    artifact = seeded.json()["artifact"]
    valid_artifact = json.loads(json.dumps(artifact))
    # Make the spec invalid by setting story_architecture to a partial object that
    # is missing required StoryArchitecture fields (beat_model, act_summaries, etc.).
    # Removing story_architecture entirely would still be valid (it is an optional
    # field on NovelSpec); providing it with only optional sub-fields is what
    # triggers a validation failure.
    artifact["story_architecture"] = {"framework_id": "save-the-cat"}
    artifact_path.write_text(json.dumps(artifact), encoding="utf-8")

    blocked = client.post("/api/artifacts/SPEC-000001/validate-lock", json={"editor": "tester-a"})
    assert blocked.status_code == 200
    assert blocked.json()["ok"] is False
    assert blocked.json()["lock"]["status"] == "unlocked"
    assert blocked.json()["lock"]["locked_by"] is None
    assert blocked.json()["summary"]["error_count"] > 0

    artifact_path.write_text(json.dumps(valid_artifact), encoding="utf-8")

    locked = client.post("/api/artifacts/SPEC-000001/validate-lock", json={"editor": "tester-a"})
    assert locked.status_code == 200
    assert locked.json()["ok"] is True
    assert locked.json()["artifact"]["lock_status"] == "locked"
    assert locked.json()["lock"]["locked_by"] == "tester-a"


def test_artifact_validate_lock_blocks_when_governance_readiness_fails(tmp_path: Path):
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    calls: list[tuple[str, str, str | None]] = []
    original_gate = web_app_module._enforce_governance_gate

    def _blocked_gate(check_type: str, project_id: str, document_id: str | None = None) -> None:
        calls.append((check_type, project_id, document_id))
        raise HTTPException(status_code=409, detail="Governance blocks lock: missing approvals")

    web_app_module._enforce_governance_gate = _blocked_gate
    try:
        response = client.post(
            "/api/artifacts/SPEC-000001/validate-lock",
            params={"project_id": "PROJ-GOV-LOCKED"},
            json={"editor": "tester-a"},
        )
        assert response.status_code == 409
        assert calls == [("lock", "PROJ-GOV-LOCKED", "SPEC-000001")]
    finally:
        web_app_module._enforce_governance_gate = original_gate


def test_artifact_validate_lock_succeeds_when_governance_readiness_passes(tmp_path: Path):
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    calls: list[tuple[str, str, str | None]] = []
    original_gate = web_app_module._enforce_governance_gate

    def _passing_gate(check_type: str, project_id: str, document_id: str | None = None) -> None:
        calls.append((check_type, project_id, document_id))

    web_app_module._enforce_governance_gate = _passing_gate
    try:
        response = client.post(
            "/api/artifacts/SPEC-000001/validate-lock",
            params={"project_id": "PROJ-GOV-READY"},
            json={"editor": "tester-a"},
        )
        assert response.status_code == 200
        assert response.json()["ok"] is True
        assert response.json()["artifact"]["lock_status"] == "locked"
        assert response.json()["lock"]["locked_by"] == "tester-a"
        assert calls == [("lock", "PROJ-GOV-READY", "SPEC-000001")]
    finally:
        web_app_module._enforce_governance_gate = original_gate


def test_artifact_validate_lock_matches_lock_governance_inputs(tmp_path: Path):
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    calls: list[tuple[str, str, str | None]] = []
    original_gate = web_app_module._enforce_governance_gate

    def _capturing_gate(check_type: str, project_id: str, document_id: str | None = None) -> None:
        calls.append((check_type, project_id, document_id))

    web_app_module._enforce_governance_gate = _capturing_gate
    try:
        lock_response = client.post(
            "/api/artifacts/SPEC-000001/lock",
            params={"project_id": "PROJ-SHARED"},
            json={"editor": "tester-a"},
        )
        assert lock_response.status_code == 200
        client.post("/api/artifacts/SPEC-000001/unlock", json={"editor": "tester-a"})

        validate_lock_response = client.post(
            "/api/artifacts/SPEC-000001/validate-lock",
            params={"project_id": "PROJ-SHARED"},
            json={"editor": "tester-a"},
        )
        assert validate_lock_response.status_code == 200
        assert calls == [
            ("lock", "PROJ-SHARED", "SPEC-000001"),
            ("lock", "PROJ-SHARED", "SPEC-000001"),
        ]
    finally:
        web_app_module._enforce_governance_gate = original_gate


def test_artifact_detail_search_filters_and_lock_conflict(tmp_path: Path):
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    artifact_id = "SPEC-000001"

    detail = client.get(f"/api/artifacts/{artifact_id}")
    assert detail.status_code == 200
    body = detail.json()
    assert body["artifact_id"] == artifact_id
    assert "lock" in body
    assert "revision" in body
    assert "validation" in body

    detail_without_raw = client.get(f"/api/artifacts/{artifact_id}", params={"include_raw": False})
    assert detail_without_raw.status_code == 200
    assert "artifact" not in detail_without_raw.json()

    lock = client.post(f"/api/artifacts/{artifact_id}/lock", json={"editor": "alpha"})
    assert lock.status_code == 200
    conflict = client.post(f"/api/artifacts/{artifact_id}/unlock", json={"editor": "beta"})
    assert conflict.status_code == 409

    results = client.get(
        "/api/artifacts/search", params={"artifact_id": artifact_id, "lock_status": "locked"}
    )
    assert results.status_code == 200
    assert results.json()["count"] >= 1
    assert any(row["artifact_id"] == artifact_id for row in results.json()["results"])

    invalid = client.post(
        f"/api/artifacts/{artifact_id}/validate",
        json={"payload": {"metadata": {"id": artifact_id}}},
    )
    assert invalid.status_code == 200
    assert invalid.json()["ok"] is False
    assert invalid.json()["summary"]["error_count"] > 0


def test_editor_profile_and_manuscript_revision_flow(tmp_path: Path):
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    spec_profile = client.get("/api/artifacts/SPEC-000001/editor-profile")
    assert spec_profile.status_code == 200
    profile = spec_profile.json()
    assert profile["canonical_mode"] == "structured"
    assert "json_schema" in profile
    assert profile["supported_modes"] == ["structured", "raw"]
    assert profile["guided_surface"] == "blueprint"
    assert profile["guided_label"] == "Blueprint Editor"
    assert profile["source_mode_label"] == "Advanced Source"
    assert {section["id"] for section in profile["writer_sections"]} >= {
        "premise-positioning",
        "story-structure",
        "cast",
        "world-continuity",
        "chapter-outline",
        "story-controls",
    }
    assert profile["field_labels"]["style_controls.palette_id"] == "Style Direction"
    style_palette_enum = profile["json_schema"]["properties"]["style_controls"]["properties"][
        "palette_id"
    ]["enum"]
    assert isinstance(style_palette_enum, list)
    assert len(style_palette_enum) > 0
    framework_enum = profile["json_schema"]["properties"]["story_architecture"]["properties"][
        "framework_id"
    ]["enum"]
    # Framework enum includes both governed IDs and legacy aliases
    assert "save_the_cat" in framework_enum
    assert "save-the-cat" in framework_enum
    runtime_props = profile["json_schema"]["properties"]["runtime_controls"]["properties"]
    assert "GB-THRILLER-PSYCHOLOGICAL-V1" in runtime_props["genre_bundle_id"]["enum"]
    assert "SP-SUSPENSE-CLIPPED-V1" in runtime_props["style_preset_id"]["enum"]
    selected_pack_props = runtime_props["selected_packs"]["properties"]
    assert "voice_pack_id" not in selected_pack_props
    assert "diction_pack_id" not in selected_pack_props
    assert "phrase_pattern_pack_id" not in selected_pack_props
    assert "SLX-INDH-URGENT-INSTRUCTION-V1" in selected_pack_props["scene_lexicon_pack_id"]["enum"]
    assert "ERP-SEMANTIC-GATING-V1" in selected_pack_props["editorial_rule_pack_id"]["enum"]
    assert "relationships" in profile["json_schema"]["properties"]
    assert "world_rules" in profile["json_schema"]["properties"]
    assert "revision_posture" in profile["json_schema"]["properties"]
    assert "export_posture" in profile["json_schema"]["properties"]
    assert any(option["label"] for option in profile["field_options"]["style_controls.palette_id"])

    structure_profile = client.get("/api/artifacts/STRUCT-000001/editor-profile")
    assert structure_profile.status_code == 200
    assert structure_profile.json()["canonical_mode"] == "structured"
    assert "json_schema" in structure_profile.json()
    assert structure_profile.json()["guided_surface"] == "jsonforms"

    manuscript = client.get("/api/artifacts/MANU-000001")
    assert manuscript.status_code == 200
    body = manuscript.json()["artifact"]
    assert body["metadata"]["type"] == "manuscript"

    manuscript_profile = client.get("/api/artifacts/MANU-000001/editor-profile")
    assert manuscript_profile.status_code == 200
    assert manuscript_profile.json()["canonical_mode"] == "manuscript"
    assert manuscript_profile.json()["manuscript_field"] == "manuscript_html"
    assert manuscript_profile.json()["guided_surface"] == "manuscript"

    invalid_payload = json.loads(json.dumps(body))
    invalid_payload["manuscript_html"] = "   "
    invalid = client.post("/api/artifacts/MANU-000001/validate", json={"payload": invalid_payload})
    assert invalid.status_code == 200
    assert invalid.json()["ok"] is False

    saved = client.post(
        "/api/artifacts/MANU-000001",
        json={"payload": body, "editor": "tester", "create_revision": True},
    )
    assert saved.status_code == 200
    assert saved.json()["artifact_id"].startswith("MANU-")

    # Non-canonical manuscript payload shape (using 'manuscript.html' instead of
    # 'manuscript_html') must now be REJECTED — save-time coercion was removed.
    rewrite_payload = json.loads(json.dumps(body))
    rewrite_payload.pop("manuscript_html", None)
    rewrite_payload["manuscript"] = {"html": "<p>Rewritten chapter prose.</p>"}
    rejected = client.post(
        "/api/artifacts/MANU-000001",
        json={"payload": rewrite_payload, "editor": "tester", "create_revision": False},
    )
    assert (
        rejected.status_code == 400
    ), "Non-canonical manuscript_html shape must be rejected, not coerced"
    detail = rejected.json().get("detail", {})
    assert "manuscript_html" in str(detail)


# --- Fix-1: SSE workflow-state robustness ---


def test_workflow_state_survives_malformed_json(tmp_path: Path, monkeypatch):
    """Malformed workflow-state JSON must not crash the endpoint."""
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "RUN_EXECUTOR", _InlineExecutor())
    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": "A broken clock that predicts disasters.",
            "title": "Bad JSON Test",
            "genre": "Thriller",
            "chapter_count": 3,
            "target_word_count": 18000,
        },
    ).json()
    run_id = created["run_id"]
    concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
    client.post(f"/api/golden-path/runs/{run_id}/greenlight", json={"concept_id": concept_id})
    client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")

    # Corrupt the workflow-state file with invalid JSON.
    state_path = web_app_module.CHECKPOINT_DIR / f"workflow-state-{run_id}.json"
    state_path.write_text("{bad json", encoding="utf-8")

    resp = client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert resp.status_code == 409
    body = resp.json()["detail"]
    assert body["run_id"] == run_id
    assert body["workflow_state_health"] == "unreadable"


def test_workflow_state_survives_empty_file(tmp_path: Path, monkeypatch):
    """Empty workflow-state file must not crash the endpoint."""
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "RUN_EXECUTOR", _InlineExecutor())
    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": "A lighthouse that moves islands.",
            "title": "Empty JSON Test",
            "genre": "Fantasy",
            "chapter_count": 3,
            "target_word_count": 18000,
        },
    ).json()
    run_id = created["run_id"]
    concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
    client.post(f"/api/golden-path/runs/{run_id}/greenlight", json={"concept_id": concept_id})
    client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")

    # Write an empty file.
    state_path = web_app_module.CHECKPOINT_DIR / f"workflow-state-{run_id}.json"
    state_path.write_text("", encoding="utf-8")

    resp = client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert resp.status_code == 409
    assert resp.json()["detail"]["workflow_state_health"] == "unreadable"


def test_project_handoff_state_exposes_semantic_phase_fields(tmp_path: Path):
    """Handoff-state reflects the default post-create Blueprint-shell lifecycle."""
    client = _build_client(tmp_path)
    created = client.post(
        "/api/projects",
        json={
            "title": "Semantic Handoff",
            "workflow_mode": "hybrid",
            "context": {},
        },
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]

    handoff = client.get(f"/api/projects/{project_id}/handoff-state")
    assert handoff.status_code == 200
    body = handoff.json()
    assert body["workflow_status"] == "running"
    assert body["workflow_phase"] == "blueprint_exists_not_locked"
    assert isinstance(body["workflow_substatus"], str)
    assert body["workflow_substatus"]


def test_project_handoff_state_distinguishes_blueprint_and_planning_phases(
    tmp_path: Path, monkeypatch
):
    """Handoff phase distinguishes unlocked Blueprint from planning-started posture."""
    client = _build_client(tmp_path)
    created = client.post(
        "/api/projects",
        json={
            "title": "Semantic Handoff 2",
            "workflow_mode": "hybrid",
            "context": {},
        },
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]

    monkeypatch.setattr(
        web_app_module,
        "_project_artifact_evidence",
        lambda _project_id: [
            {"project_id": project_id, "type": "novel_spec", "lock_status": "unlocked"},
        ],
    )
    unlocked = client.get(f"/api/projects/{project_id}/handoff-state").json()
    assert unlocked["workflow_status"] == "running"
    assert unlocked["workflow_phase"] == "blueprint_exists_not_locked"

    monkeypatch.setattr(
        web_app_module,
        "_project_artifact_evidence",
        lambda _project_id: [
            {"project_id": project_id, "type": "novel_spec", "lock_status": "locked"},
            {"project_id": project_id, "type": "chapter_outline"},
        ],
    )
    planning = client.get(f"/api/projects/{project_id}/handoff-state").json()
    assert planning["workflow_status"] == "running"
    assert planning["workflow_phase"] == "planning_exists_drafting_not_started"


def test_project_handoff_state_surfaces_artifact_evidence_failure(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    created = client.post(
        "/api/projects",
        json={"title": "Evidence Failure", "workflow_mode": "hybrid", "context": {}},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]

    monkeypatch.setattr(
        web_app_module,
        "_project_artifact_evidence",
        lambda _project_id: (_ for _ in ()).throw(json.JSONDecodeError("bad", "{}", 0)),
    )
    handoff = client.get(f"/api/projects/{project_id}/handoff-state")
    assert handoff.status_code == 200
    body = handoff.json()
    assert body["workflow_status"] == "not_started"
    assert body["workflow_phase"] == "artifact_evidence_unavailable"
    assert any(blocker.get("type") == "artifact-evidence" for blocker in body.get("blockers", []))


def test_project_handoff_state_fail_closes_when_governance_unavailable(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    created = client.post(
        "/api/projects",
        json={"title": "Governance Down", "workflow_mode": "hybrid", "context": {}},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]

    import novelwriter.governance.api as governance_api

    monkeypatch.setattr(
        governance_api,
        "_get_or_create_engine",
        lambda _project_id: (_ for _ in ()).throw(RuntimeError("governance offline")),
    )
    response = client.get(f"/api/projects/{project_id}/handoff-state")
    assert response.status_code == 200
    body = response.json()
    assert body["governance_state"] == "unavailable"
    assert body["draft_ready"] is False
    assert body["export_ready"] is False
    assert any("unavailable" in reason.lower() for reason in body["export_blockers"])


def test_project_handoff_state_requires_locked_blueprint_before_drafting(
    tmp_path: Path, monkeypatch
):
    client = _build_client(tmp_path)
    created = client.post(
        "/api/projects",
        json={"title": "Draft Guard", "workflow_mode": "hybrid", "context": {}},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]

    monkeypatch.setattr(
        web_app_module,
        "_project_artifact_evidence",
        lambda _project_id: [
            {"project_id": project_id, "type": "novel_spec", "lock_status": "unlocked"},
        ],
    )
    body = client.get(f"/api/projects/{project_id}/handoff-state").json()
    assert body["draft_ready"] is False
    assert "Blueprint must be locked before drafting." in body["draft_blockers"]
    assert body["actions"]["draft"]["allowed"] is False
    assert body["actions"]["edit_blueprint"]["allowed"] is True
    assert body["persistence"]["blueprint"] == "explicit_save"


def test_project_handoff_state_merges_release_blockers_into_export_truth(
    tmp_path: Path, monkeypatch
):
    client = _build_client(tmp_path)
    created = client.post(
        "/api/projects",
        json={"title": "Export Guard", "workflow_mode": "hybrid", "context": {}},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]

    monkeypatch.setattr(
        web_app_module,
        "_project_artifact_evidence",
        lambda _project_id: [
            {"project_id": project_id, "type": "novel_spec", "lock_status": "locked"},
        ],
    )
    body = client.get(f"/api/projects/{project_id}/handoff-state").json()
    assert body["export_ready"] is False
    assert body["is_export_ready"] is False
    assert body["release_ready"] is False
    assert "Chapter packets have not been bootstrapped yet." in body["release_blockers"]
    assert "Chapter packets have not been bootstrapped yet." in body["export_blockers"]
    assert body["actions"]["export"]["allowed"] is False
    assert body["progress"]["chapters"] == {"approved": 0, "total": 0}


def test_workflow_events_stream_survives_corrupt_state(tmp_path: Path, monkeypatch):
    """SSE event stream must not crash when workflow-state is corrupted."""
    client = _build_client(tmp_path)
    monkeypatch.setattr(web_app_module, "RUN_EXECUTOR", _InlineExecutor())
    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": "Cursed cartography of failing networks.",
            "title": "Stream Corrupt Test",
            "genre": "Sci-Fi",
            "chapter_count": 3,
            "target_word_count": 18000,
        },
    ).json()
    run_id = created["run_id"]
    concept_id = created["concept_candidates"][0]["concept"]["metadata"]["id"]
    client.post(f"/api/golden-path/runs/{run_id}/greenlight", json={"concept_id": concept_id})
    client.post(f"/api/golden-path/runs/{run_id}/lock-and-continue")

    # Corrupt the workflow-state file.
    state_path = web_app_module.CHECKPOINT_DIR / f"workflow-state-{run_id}.json"
    state_path.write_text("NOT JSON AT ALL", encoding="utf-8")

    resp = client.get(f"/api/golden-path/runs/{run_id}/workflow-events")
    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "workflow_state_unavailable"


def test_runs_listing_surfaces_corrupt_session_without_failing_listing(tmp_path: Path):
    client = _build_client(tmp_path)

    good_run_id = "GPRUN-GOOD"
    bad_run_id = "GPRUN-BAD"
    (web_app_module.CHECKPOINT_DIR / f"golden-path-session-{good_run_id}.json").write_text(
        json.dumps(
            {
                "run_id": good_run_id,
                "project_id": "PROJ-GOOD",
                "project_title": "Good",
                "status": "running",
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
                "prepared": {"input": {"title": "Good", "genre": "Drama"}},
            }
        ),
        encoding="utf-8",
    )
    (web_app_module.CHECKPOINT_DIR / f"golden-path-session-{bad_run_id}.json").write_text(
        "{bad-json",
        encoding="utf-8",
    )

    runs_resp = client.get("/api/runs")
    assert runs_resp.status_code == 200
    runs = runs_resp.json()["runs"]

    good_row = next((row for row in runs if row["run_id"] == good_run_id), None)
    assert good_row is not None
    assert good_row["run_type"] == "golden_path"

    bad_row = next((row for row in runs if row["run_id"] == bad_run_id), None)
    assert bad_row is not None
    assert bad_row["run_type"] == "golden_path_unavailable"
    assert bad_row["authoritative"] is False
    assert bad_row["session_state_health"] == "unreadable"


def test_workflow_state_rejects_mismatched_run_id_authority(tmp_path: Path):
    client = _build_client(tmp_path)
    run_id = "GPRUN-RUNID-MISMATCH"
    (web_app_module.CHECKPOINT_DIR / f"golden-path-session-{run_id}.json").write_text(
        json.dumps(
            {
                "run_id": run_id,
                "project_id": "PROJ-A",
                "project_title": "A",
                "status": "running",
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
                "prepared": {"input": {"title": "A", "genre": "Thriller"}},
            }
        ),
        encoding="utf-8",
    )
    (web_app_module.CHECKPOINT_DIR / f"workflow-state-{run_id}.json").write_text(
        json.dumps(
            {
                "run_id": "OTHER-RUN",
                "status": "running",
                "semantic_stages": [],
                "stage_completion": {"completed": 0, "total": 0},
                "artifact_links": [],
                "warnings": [],
                "next_required_action": "wait",
                "updated_at": "2026-01-01T00:00:00Z",
            }
        ),
        encoding="utf-8",
    )

    resp = client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert resp.status_code == 409
    assert resp.json()["detail"]["workflow_state_health"] == "invalid_shape"


def test_workflow_state_rejects_malformed_stage_completion_authority(tmp_path: Path):
    client = _build_client(tmp_path)
    run_id = "GPRUN-BAD-STAGE-COMPLETION"
    (web_app_module.CHECKPOINT_DIR / f"golden-path-session-{run_id}.json").write_text(
        json.dumps(
            {
                "run_id": run_id,
                "project_id": "PROJ-B",
                "project_title": "B",
                "status": "running",
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
                "prepared": {"input": {"title": "B", "genre": "Mystery"}},
            }
        ),
        encoding="utf-8",
    )
    (web_app_module.CHECKPOINT_DIR / f"workflow-state-{run_id}.json").write_text(
        json.dumps(
            {
                "run_id": run_id,
                "status": "running",
                "semantic_stages": [],
                "stage_completion": {"completed": 3, "total": 1},
                "artifact_links": [],
                "warnings": [],
                "next_required_action": "wait",
                "updated_at": "2026-01-01T00:00:00Z",
            }
        ),
        encoding="utf-8",
    )

    resp = client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert resp.status_code == 409
    assert resp.json()["detail"]["workflow_state_health"] == "invalid_shape"


# --- Fix-2: Editor schema $ref completeness ---


def test_editor_schema_has_no_unresolved_refs(tmp_path: Path):
    """Editor profile JSON schema must not contain unresolved $ref pointers."""
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    resp = client.get("/api/artifacts/SPEC-000001/editor-profile")
    assert resp.status_code == 200
    schema = resp.json()["json_schema"]
    schema_str = json.dumps(schema)
    assert "$ref" not in schema_str, f"Unresolved $ref in editor schema: {schema_str[:500]}"


def test_editor_schema_commercial_positioning_resolved(tmp_path: Path):
    """CommercialPositioning must be fully inlined with its nested TropeBundle.

    Phase 5 made commercial_positioning Optional (nullable) on the Blueprint
    aggregate-shell, so the schema may use ``anyOf`` with a null variant.
    The test resolves through the anyOf to verify the object schema.
    """
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200
    resp = client.get("/api/artifacts/SPEC-000001/editor-profile")
    assert resp.status_code == 200
    schema = resp.json()["json_schema"]
    cp = schema["properties"]["commercial_positioning"]
    # Resolve through anyOf (Optional wrapping) if present
    if "anyOf" in cp:
        object_variants = [v for v in cp["anyOf"] if v.get("type") != "null" and "properties" in v]
        assert object_variants, "commercial_positioning anyOf has no object variant"
        cp = object_variants[0]
    assert "properties" in cp, "commercial_positioning not resolved to inline schema"
    assert "trope_bundle" in cp["properties"]
    tb = cp["properties"]["trope_bundle"]
    assert "properties" in tb, "trope_bundle not resolved to inline schema"
    assert "must" in tb["properties"]
    assert "prefer" in tb["properties"]
    assert "avoid" in tb["properties"]


def test_governance_import_failure_blocks_operations(monkeypatch):
    real_import = __import__

    def _raising_import(name, *args, **kwargs):
        if name == "novelwriter.governance.api":
            raise ImportError("governance module missing")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr("builtins.__import__", _raising_import)

    try:
        web_app_module._enforce_governance_gate("export", "TEST-PROJ")
        pytest.fail("Expected governance import failure to block operation")
    except web_app_module.HTTPException as exc:
        assert exc.status_code == 503
        assert isinstance(exc.detail, dict)
        assert exc.detail["operation"] == "export"
        assert exc.detail["project_id"] == "TEST-PROJ"
        assert exc.detail["document_id"] is None
        assert exc.detail["blockers"]
        blocker = exc.detail["blockers"][0]
        assert blocker["reason"]
        assert blocker["source_doc_state"] == "governance.engine"
        assert blocker["required_action"]
        assert exc.detail["warnings"] == []
        assert exc.detail["mode_context"]["active_mode"] in {"hybrid", "quick_draft"}
        assert exc.detail["mode_context"]["posture"] in {"balanced", "stronger_lock"}


def test_governance_blocker_payload_shape_is_actionable(monkeypatch):
    class _BlockingEngine:
        def check_draft_readiness(self, document_id, project_id):
            assert document_id == "DOC-1"
            assert project_id == "TEST-PROJ"
            return False, ["Planning approval is required before drafting."]

    module_name = "novelwriter.governance.api"
    original = sys.modules.get(module_name)
    fake_module = type(
        "FakeGovernanceApi",
        (),
        {"_get_or_create_engine": lambda _project: _BlockingEngine()},
    )
    monkeypatch.setitem(sys.modules, module_name, fake_module)

    try:
        web_app_module._enforce_governance_gate("draft", "TEST-PROJ", document_id="DOC-1")
        pytest.fail("Expected governance blockers to raise HTTPException")
    except web_app_module.HTTPException as exc:
        assert exc.status_code == 409
        detail = exc.detail
        assert detail["operation"] == "draft"
        assert detail["project_id"] == "TEST-PROJ"
        assert detail["document_id"] == "DOC-1"
        assert isinstance(detail["blockers"], list)
        assert detail["blockers"][0] == {
            "reason": "Planning approval is required before drafting.",
            "source_doc_state": "governance.readiness",
            "required_action": "Resolve governance blocker before retrying.",
        }
    finally:
        if original is not None:
            monkeypatch.setitem(sys.modules, module_name, original)
        else:
            sys.modules.pop(module_name, None)


def test_governance_warning_only_posture_does_not_block(monkeypatch):
    class _WarningEngine:
        def check_export_readiness(self, project_id):
            assert project_id == "TEST-PROJ"
            return True, ["Advisory: reconcile stale planning rows."]

    module_name = "novelwriter.governance.api"
    original = sys.modules.get(module_name)
    fake_module = type(
        "FakeGovernanceApi",
        (),
        {"_get_or_create_engine": lambda _project: _WarningEngine()},
    )
    monkeypatch.setitem(sys.modules, module_name, fake_module)

    try:
        web_app_module._enforce_governance_gate("export", "TEST-PROJ")
    finally:
        if original is not None:
            monkeypatch.setitem(sys.modules, module_name, original)
        else:
            sys.modules.pop(module_name, None)


def test_selected_scene_lexicon_id_drives_draft_content() -> None:
    """Two distinct scene-lexicon records must produce distinct draft HTML.

    This proves that the selected scene_lexicon_pack_id is not ignored:
    swapping the selected record must change the visible draft content.
    """
    from novelwriter.scene_engine import load_scene_lexicon

    id_a = "SLX-INDH-URGENT-INSTRUCTION-V1"
    id_b = "SLX-CERM-BAD-NEWS-WAIT-V1"

    lexicon_a = load_scene_lexicon(id_a)
    lexicon_b = load_scene_lexicon(id_b)

    # Both records must load as non-empty substantive dicts.
    assert lexicon_a.get("record_id") == id_a
    assert lexicon_b.get("record_id") == id_b
    assert lexicon_a.get("label") != lexicon_b.get("label")

    # A minimal packet stub is sufficient — only planning_snapshot/trace_metadata
    # affect the non-lexicon parts of the HTML.
    stub_packet: dict = {
        "planning_snapshot": {
            "pov": "Mara",
            "structure_role": "crisis point",
            "summary": "Mara confronts the altered record.",
            "key_events": ["record altered", "witness silenced"],
        },
        "trace_metadata": {"framework_id": "save-the-cat", "project_title": "Archive Siege"},
    }

    html_a = web_app_module._generated_packet_draft_html(stub_packet, scene_lexicon=lexicon_a)
    html_b = web_app_module._generated_packet_draft_html(stub_packet, scene_lexicon=lexicon_b)

    # The outputs must differ — two distinct records must produce distinct drafts.
    assert html_a != html_b, (
        "Two different scene-lexicon records must produce different draft HTML; "
        "the selector is still not wired if outputs are identical."
    )

    # Each output must contain the record's own label so the content is traceable.
    label_a = lexicon_a.get("label", "")
    label_b = lexicon_b.get("label", "")
    assert label_a in html_a, f"Expected label '{label_a}' in HTML-A"
    assert label_b in html_b, f"Expected label '{label_b}' in HTML-B"

    # Neither output should contain the other record's label.
    assert label_b not in html_a, f"HTML-A must not contain label from record B: '{label_b}'"
    assert label_a not in html_b, f"HTML-B must not contain label from record A: '{label_a}'"


def test_scene_drafter_accepts_selected_lexicon_id() -> None:
    """SceneDrafter must accept a scene_lexicon_pack_id and load the correct record."""
    from novelwriter.providers import MockProvider, ProviderRegistry
    from novelwriter.scene_engine import SceneDrafter

    registry = ProviderRegistry()
    registry.register("mock", MockProvider("mock"))

    id_a = "SLX-INDH-URGENT-INSTRUCTION-V1"
    id_b = "SLX-CERM-BAD-NEWS-WAIT-V1"

    drafter_a = SceneDrafter(registry, scene_lexicon_pack_id=id_a)
    drafter_b = SceneDrafter(registry, scene_lexicon_pack_id=id_b)

    assert drafter_a._scene_lexicon.get("record_id") == id_a
    assert drafter_b._scene_lexicon.get("record_id") == id_b
    # Confirm the two loaded lexicons carry different labels.
    assert drafter_a._scene_lexicon.get("label") != drafter_b._scene_lexicon.get("label")


def test_writing_studio_manual_save_creates_manual_authoring_version_source(tmp_path: Path):
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    assert bootstrap.status_code == 200

    chapters_before = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters_before.status_code == 200
    chapter_id = chapters_before.json()["chapters"][0]["chapter_id"]

    save = client.patch(
        f"/api/writing-studio/chapters/{chapter_id}",
        params=ws_params,
        json={
            "prose": "<p>Manual authoring revision.</p>",
            "note": "Manual save for provenance test.",
        },
    )
    assert save.status_code == 200

    chapters_after = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters_after.status_code == 200
    chapter_after = next(
        chapter
        for chapter in chapters_after.json()["chapters"]
        if chapter["chapter_id"] == chapter_id
    )
    assert chapter_after["versions"]
    assert chapter_after["versions"][-1]["source"] == "manual_authoring"
    assert chapter_after["active_version_id"] == chapter_after["versions"][-1]["version_id"]


def test_revert_routes_share_equivalent_revert_provenance_semantics(tmp_path: Path):
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    assert bootstrap.status_code == 200

    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters.status_code == 200
    chapter_rows = chapters.json()["chapters"]
    assert len(chapter_rows) >= 2

    first = chapter_rows[0]
    second = chapter_rows[1]

    save_first_a = client.patch(
        f"/api/writing-studio/chapters/{first['chapter_id']}",
        params=ws_params,
        json={"prose": "<p>First chapter version A.</p>", "note": "A"},
    )
    assert save_first_a.status_code == 200
    save_first_b = client.patch(
        f"/api/writing-studio/chapters/{first['chapter_id']}",
        params=ws_params,
        json={"prose": "<p>First chapter version B.</p>", "note": "B"},
    )
    assert save_first_b.status_code == 200

    chapters_first_saved = client.get("/api/writing-studio/chapters", params=ws_params)
    first_saved = next(
        chapter
        for chapter in chapters_first_saved.json()["chapters"]
        if chapter["chapter_id"] == first["chapter_id"]
    )
    first_target = first_saved["versions"][0]["version_id"]
    first_parent_before_revert = first_saved["active_version_id"]

    revert_first = client.post(
        f"/api/writing-studio/chapters/{first['chapter_id']}/revert",
        params=ws_params,
        json={"version_id": first_target, "note": "Revert via chapter route."},
    )
    assert revert_first.status_code == 200

    save_second_a = client.patch(
        f"/api/writing-studio/chapters/{second['chapter_id']}",
        params=ws_params,
        json={"prose": "<p>Second chapter version A.</p>", "note": "A"},
    )
    assert save_second_a.status_code == 200
    save_second_b = client.patch(
        f"/api/writing-studio/chapters/{second['chapter_id']}",
        params=ws_params,
        json={"prose": "<p>Second chapter version B.</p>", "note": "B"},
    )
    assert save_second_b.status_code == 200

    chapters_second_saved = client.get("/api/writing-studio/chapters", params=ws_params)
    second_saved = next(
        chapter
        for chapter in chapters_second_saved.json()["chapters"]
        if chapter["chapter_id"] == second["chapter_id"]
    )
    second_target = second_saved["versions"][0]["version_id"]
    second_parent_before_revert = second_saved["active_version_id"]

    revert_second = client.post(
        f"/api/workstation/chapter-packets/{second['packet_id']}/revert",
        params=ws_params,
        json={"version_id": second_target, "note": "Revert via packet route."},
    )
    assert revert_second.status_code == 200

    chapters_after = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters_after.status_code == 200
    first_after = next(
        chapter
        for chapter in chapters_after.json()["chapters"]
        if chapter["chapter_id"] == first["chapter_id"]
    )
    second_after = next(
        chapter
        for chapter in chapters_after.json()["chapters"]
        if chapter["chapter_id"] == second["chapter_id"]
    )

    first_revert_version = first_after["versions"][-1]
    second_revert_version = second_after["versions"][-1]

    assert first_revert_version["source"] == "revert"
    assert second_revert_version["source"] == "revert"
    assert first_revert_version["parent_version_id"] == first_parent_before_revert
    assert second_revert_version["parent_version_id"] == second_parent_before_revert
    assert first_after["active_version_id"] == first_revert_version["version_id"]
    assert second_after["active_version_id"] == second_revert_version["version_id"]


def test_ai_draft_and_regenerate_write_truthful_version_sources(tmp_path: Path):
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    assert bootstrap.status_code == 200
    reviewed = client.patch(
        "/api/workstation/checkpoints/planning",
        params=ws_params,
        json={"status": "approved", "note": "Planning is approved for chapter production."},
    )
    assert reviewed.status_code == 200

    drafted = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/draft",
        params=ws_params,
    )
    assert drafted.status_code == 200
    drafted_packet = drafted.json()["packet"]
    assert drafted_packet["chapter_draft_versions"]
    assert drafted_packet["chapter_draft_versions"][-1]["source"] == "ai_composition"

    regenerated = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/regenerate",
        params=ws_params,
    )
    assert regenerated.status_code == 200
    regenerated_packet = regenerated.json()["packet"]
    assert regenerated_packet["chapter_draft_versions"]
    assert regenerated_packet["chapter_draft_versions"][-1]["source"] == "ai_refresh"


def test_revert_updated_by_reflects_route_origin(tmp_path: Path):
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    assert bootstrap.status_code == 200

    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters.status_code == 200
    rows = chapters.json()["chapters"]
    first = rows[0]
    second = rows[1]

    for chapter in (first, second):
        first_save = client.patch(
            f"/api/writing-studio/chapters/{chapter['chapter_id']}",
            params=ws_params,
            json={"prose": f"<p>{chapter['chapter_id']} version A.</p>", "note": "A"},
        )
        assert first_save.status_code == 200
        second_save = client.patch(
            f"/api/writing-studio/chapters/{chapter['chapter_id']}",
            params=ws_params,
            json={"prose": f"<p>{chapter['chapter_id']} version B.</p>", "note": "B"},
        )
        assert second_save.status_code == 200

    refreshed = client.get("/api/writing-studio/chapters", params=ws_params)
    assert refreshed.status_code == 200
    first_row = next(
        ch for ch in refreshed.json()["chapters"] if ch["chapter_id"] == first["chapter_id"]
    )
    second_row = next(
        ch for ch in refreshed.json()["chapters"] if ch["chapter_id"] == second["chapter_id"]
    )

    first_target = first_row["versions"][0]["version_id"]
    second_target = second_row["versions"][0]["version_id"]

    revert_first = client.post(
        f"/api/writing-studio/chapters/{first['chapter_id']}/revert",
        params=ws_params,
        json={"version_id": first_target, "note": "Revert via chapter route."},
    )
    assert revert_first.status_code == 200

    revert_second = client.post(
        f"/api/workstation/chapter-packets/{second['packet_id']}/revert",
        params=ws_params,
        json={"version_id": second_target, "note": "Revert via packet route."},
    )
    assert revert_second.status_code == 200

    first_packet = client.get(
        f"/api/workstation/chapter-packets/{first['packet_id']}",
        params=ws_params,
    )
    assert first_packet.status_code == 200
    second_packet = client.get(
        f"/api/workstation/chapter-packets/{second['packet_id']}",
        params=ws_params,
    )
    assert second_packet.status_code == 200

    assert first_packet.json()["packet"]["updated_by"] == "writing-studio-revert"
    assert second_packet.json()["packet"]["updated_by"] == "workstation-revert"
    assert first_packet.json()["packet"]["chapter_draft_versions"][-1]["source"] == "revert"
    assert second_packet.json()["packet"]["chapter_draft_versions"][-1]["source"] == "revert"


# ---------------------------------------------------------------------------
# Composition infrastructure — serial backbone tests
# POST /api/planning-studio/compose-chapter
# GET  /api/planning-studio/compose-runs/{run_id}
# ---------------------------------------------------------------------------


def test_compose_chapter_creates_run_snapshot_receipt_and_provenance(tmp_path: Path, monkeypatch):
    """Successful compose-chapter call produces all four first-class records.

    Gate checks are monkeypatched to pass so this test exercises the full
    composition infrastructure: snapshot, run record, operation receipt,
    provenance block, and resulting ChapterDraftVersionRecord with
    source=ai_composition and composition linkage fields populated in
    canonical chapter-draft truth.
    """
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    assert bootstrap.status_code == 200

    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters.status_code == 200
    chapter_id = chapters.json()["chapters"][0]["chapter_id"]

    # Bypass upstream gate so infrastructure is testable without full project setup.
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    resp = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "Test composition run."},
    )
    assert resp.status_code == 200
    body = resp.json()

    # --- Canonical response contract ---
    assert body["status"] == "succeeded"
    assert body["error"] is None
    assert body["chapter_id"] == chapter_id
    assert body["project_id"] == ARCHIVE_SIEGE_DEMO_PROJECT_ID
    assert body["packet_id"] is not None
    assert body["run_id"].startswith("CRUN-")
    assert body["snapshot_id"].startswith("CSNAP-")
    assert body["operation_receipt_id"].startswith("OREC-")
    # Canonical stable version identifier
    assert body["version_id"] is not None
    # Writing Studio deep-link must be present on success
    assert body["writing_studio_path"] is not None
    assert chapter_id in body["writing_studio_path"]
    assert body["run_id"] in body["writing_studio_path"]

    # --- Chapter draft version in Writing Studio canonical path ---
    chapters_after = client.get("/api/writing-studio/chapters", params=ws_params)
    chapter_after = next(
        ch for ch in chapters_after.json()["chapters"] if ch["chapter_id"] == chapter_id
    )
    assert chapter_after["versions"]
    composed_version = chapter_after["versions"][-1]
    assert composed_version["source"] == "ai_composition"
    assert chapter_after["active_version_id"] == body["version_id"]

    # --- Composition linkage is attached to the chapter-draft version record ---
    # This is the key integration requirement: provenance must live in canonical
    # chapter-draft truth, not only in sidecar records.
    assert composed_version["composition_run_id"] == body["run_id"]
    assert composed_version["composition_snapshot_id"] == body["snapshot_id"]
    assert composed_version["operation_receipt_id"] == body["operation_receipt_id"]
    assert composed_version["provenance_block_id"] is not None

    # --- Composition run is retrievable via the GET endpoint ---
    run_resp = client.get(
        f"/api/planning-studio/compose-runs/{body['run_id']}",
        params=ws_params,
    )
    assert run_resp.status_code == 200
    run_body = run_resp.json()
    assert run_body["run_id"] == body["run_id"]
    assert run_body["status"] == "succeeded"
    assert run_body["version_id"] == body["version_id"]
    assert run_body["packet_id"] == body["packet_id"]
    assert run_body["operation_family"] == "chapter_composition"
    assert run_body["writing_studio_path"] == body["writing_studio_path"]
    assert run_body["snapshot"] is not None
    assert run_body["snapshot"]["snapshot_id"] == body["snapshot_id"]
    assert run_body["snapshot"]["chapter_id"] == chapter_id


def test_compose_chapter_via_packet_id(tmp_path: Path, monkeypatch):
    """compose-chapter accepts packet_id as an alternative to chapter_id.

    During migration, Planning Studio may send packet_id instead of chapter_id.
    The endpoint must resolve the chapter from the packet and return the canonical
    chapter_id in the response.
    """
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    packet_id = chapters.json()["chapters"][0]["packet_id"]
    expected_chapter_id = chapters.json()["chapters"][0]["chapter_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    resp = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"packet_id": packet_id},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "succeeded"
    assert body["chapter_id"] == expected_chapter_id
    assert body["packet_id"] == packet_id
    assert body["version_id"] is not None


def test_compose_chapter_run_record_survives_across_requests(tmp_path: Path):
    """The composition run record (and its snapshot) are persisted and retrievable.

    The run record produced by compose-chapter (even when gates block and status is
    "failed") is written to disk and retrievable by a fresh client that has no
    in-memory state.  The snapshot embedded in the run response is the same record
    created at initiation time.
    """
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    chapter_id = chapters.json()["chapters"][0]["chapter_id"]

    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    run_id = compose.json()["run_id"]
    snapshot_id = compose.json()["snapshot_id"]

    # Build a fresh client against the same tmp_path so there is no in-memory state
    fresh_client = _build_client(tmp_path)
    run_resp = fresh_client.get(
        f"/api/planning-studio/compose-runs/{run_id}",
        params=ws_params,
    )
    assert run_resp.status_code == 200
    assert run_resp.json()["run_id"] == run_id
    assert run_resp.json()["project_id"] == ARCHIVE_SIEGE_DEMO_PROJECT_ID
    # Snapshot must also be persisted and embedded in the run response
    assert run_resp.json()["snapshot"] is not None
    assert run_resp.json()["snapshot"]["snapshot_id"] == snapshot_id


def test_compose_chapter_sequential_calls_get_distinct_run_ids(tmp_path: Path):
    """Two compose-chapter calls for the same chapter produce distinct run IDs."""
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    chapter_id = chapters.json()["chapters"][0]["chapter_id"]

    first = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    second = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["run_id"] != second.json()["run_id"]
    assert first.json()["snapshot_id"] != second.json()["snapshot_id"]


def test_compose_chapter_snapshot_captures_upstream_state(tmp_path: Path):
    """The composition snapshot captures Blueprint revision and planning packet revision."""
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    chapter_id = chapters.json()["chapters"][0]["chapter_id"]

    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    run_id = compose.json()["run_id"]

    run_resp = client.get(
        f"/api/planning-studio/compose-runs/{run_id}",
        params=ws_params,
    )
    snapshot = run_resp.json()["snapshot"]
    assert snapshot["document_type"] == "composition_snapshot"
    assert snapshot["chapter_id"] == chapter_id
    assert snapshot["project_id"] == ARCHIVE_SIEGE_DEMO_PROJECT_ID
    assert snapshot["initiated_by"] == "planning-studio"
    # Blueprint revision must be captured (demo spec is locked)
    assert snapshot["blueprint_revision_id"] is not None


def test_compose_chapter_requires_project_id(tmp_path: Path):
    """compose-chapter returns 400 when project_id is absent."""
    client = _build_client(tmp_path)
    resp = client.post(
        "/api/planning-studio/compose-chapter",
        json={"chapter_id": "CH-ARCHIVE-001"},
    )
    assert resp.status_code == 400


def test_compose_chapter_missing_chapter_returns_404(tmp_path: Path):
    """compose-chapter returns 404 when the chapter_id does not exist in the project."""
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)

    resp = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": "CH-DOES-NOT-EXIST"},
    )
    assert resp.status_code == 404


def test_compose_chapter_neither_chapter_id_nor_packet_id_returns_400(tmp_path: Path):
    """compose-chapter returns 400 when neither chapter_id nor packet_id is provided."""
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    resp = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={},
    )
    assert resp.status_code == 400


def test_get_compose_run_missing_run_returns_404(tmp_path: Path):
    """get-compose-run returns 404 for a run_id that does not exist."""
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    resp = client.get(
        "/api/planning-studio/compose-runs/CRUN-DOES-NOT-EXIST-001",
        params=ws_params,
    )
    assert resp.status_code == 404


def test_get_compose_run_wrong_project_returns_403(tmp_path: Path):
    """get-compose-run returns 403 when the run belongs to a different project."""
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    chapter_id = chapters.json()["chapters"][0]["chapter_id"]

    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    run_id = compose.json()["run_id"]

    # Create a different project
    other_project = client.post(
        "/api/projects",
        json={"title": "Other Project", "workflow_mode": "hybrid", "context": {}},
    )
    assert other_project.status_code == 200
    other_id = other_project.json()["project_id"]

    resp = client.get(
        f"/api/planning-studio/compose-runs/{run_id}",
        params={"project_id": other_id},
    )
    assert resp.status_code == 403


def test_compose_chapter_fails_gracefully_when_gates_block(tmp_path: Path):
    """compose-chapter records a failed run when the upstream gates block composition.

    The demo project has planning review status = "pending" after seeding, which means
    _require_chapter_factory_upstream_gates will raise.  The compose-chapter endpoint
    must capture this as a failed run record — not propagate a hard HTTP error — and
    return a 200 response with status: "failed".

    On failure:
    - version_id must be None (no chapter draft was created)
    - writing_studio_path must be None
    - run record must be retrievable and reflect the failure
    - snapshot must be present (captured before gate check)
    """
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapters = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters.status_code == 200
    chapter_id = chapters.json()["chapters"][0]["chapter_id"]

    # compose-chapter with planning gate pending must record a failed run, not a hard error
    resp = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "failed"
    assert body["error"] is not None
    assert body["version_id"] is None
    assert body["writing_studio_path"] is None
    assert body["run_id"].startswith("CRUN-")

    # Run record must be retrievable and reflect the failure
    run_resp = client.get(
        f"/api/planning-studio/compose-runs/{body['run_id']}",
        params=ws_params,
    )
    assert run_resp.status_code == 200
    run_body = run_resp.json()
    assert run_body["status"] == "failed"
    assert run_body["version_id"] is None
    assert run_body["writing_studio_path"] is None
    assert run_body["snapshot"] is not None


def test_compose_run_lookup_discovers_running_run_without_run_id(tmp_path: Path, monkeypatch):
    """Chapter-scoped lookup exposes an in-flight running run before POST returns."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    original_compose = app_module._compose_chapter_from_planning_studio
    compose_started = threading.Event()
    allow_compose_finish = threading.Event()
    thread_result: dict[str, dict] = {}

    def blocking_compose(*args, **kwargs):
        compose_started.set()
        assert allow_compose_finish.wait(timeout=2.0)
        return original_compose(*args, **kwargs)

    monkeypatch.setattr(app_module, "_compose_chapter_from_planning_studio", blocking_compose)

    def run_compose():
        thread_result["response"] = client.post(
            "/api/planning-studio/compose-chapter",
            params=ws_params,
            json={"chapter_id": chapter_id},
        ).json()

    worker = threading.Thread(target=run_compose, daemon=True)
    worker.start()
    assert compose_started.wait(timeout=2.0)

    lookup_running = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/compose-run",
        params=ws_params,
    )
    assert lookup_running.status_code == 200
    running_body = lookup_running.json()
    assert running_body["status"] == "running"
    assert running_body["lookup_mode"] == "running"
    assert running_body["version_id"] is None
    assert running_body["completed_at"] is None
    assert running_body["run_id"].startswith("CRUN-")

    polled_running = client.get(
        f"/api/planning-studio/compose-runs/{running_body['run_id']}",
        params=ws_params,
    )
    assert polled_running.status_code == 200
    assert polled_running.json()["status"] == "running"

    allow_compose_finish.set()
    worker.join(timeout=4.0)
    assert not worker.is_alive()

    post_body = thread_result["response"]
    assert post_body["status"] == "succeeded"
    assert post_body["run_id"] == running_body["run_id"]

    lookup_done = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/compose-run",
        params=ws_params,
    )
    assert lookup_done.status_code == 200
    done_body = lookup_done.json()
    assert done_body["run_id"] == running_body["run_id"]
    assert done_body["status"] == "succeeded"
    assert done_body["lookup_mode"] == "latest_terminal"


def test_compose_run_lookup_recovers_latest_run_without_prior_run_id(tmp_path: Path, monkeypatch):
    """Lookup endpoint recovers the latest run identity by chapter/project scope."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    composed = compose.json()

    # Simulate lost initiating response: recover identity from chapter/project only.
    recovered = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/compose-run",
        params=ws_params,
    )
    assert recovered.status_code == 200
    recovered_body = recovered.json()
    assert recovered_body["lookup_mode"] == "latest_terminal"
    assert recovered_body["run_id"] == composed["run_id"]
    assert recovered_body["status"] == composed["status"]
    assert recovered_body["version_id"] == composed["version_id"]


def test_compose_chapter_retry_after_failure_creates_clean_success_state(
    tmp_path: Path, monkeypatch
):
    """A failed compose retry yields a fresh successful run without stale failure metadata."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]

    # First attempt fails with live gates.
    failed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert failed.status_code == 200
    failed_body = failed.json()
    assert failed_body["status"] == "failed"
    assert failed_body["error"] is not None

    # Retry succeeds after explicitly opening the gate.
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    succeeded = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert succeeded.status_code == 200
    success_body = succeeded.json()
    assert success_body["status"] == "succeeded"
    assert success_body["error"] is None
    assert success_body["version_id"] is not None
    assert success_body["run_id"] != failed_body["run_id"]

    failed_run = client.get(
        f"/api/planning-studio/compose-runs/{failed_body['run_id']}", params=ws_params
    ).json()
    success_run = client.get(
        f"/api/planning-studio/compose-runs/{success_body['run_id']}", params=ws_params
    ).json()
    assert failed_run["status"] == "failed"
    assert failed_run["error"] is not None
    assert success_run["status"] == "succeeded"
    assert success_run["error"] is None


def test_compose_chapter_repeat_success_creates_new_linked_version_even_when_prose_matches(
    tmp_path: Path, monkeypatch
):
    """Successful retries always create a new version linked to that run."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    monkeypatch.setattr(
        app_module,
        "_generated_packet_draft_html",
        lambda *a, **kw: "<p>Deterministic composition content.</p>",
    )

    first = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    second = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert first.status_code == 200
    assert second.status_code == 200
    first_body = first.json()
    second_body = second.json()
    assert first_body["status"] == "succeeded"
    assert second_body["status"] == "succeeded"
    assert first_body["version_id"] != second_body["version_id"]

    chapter = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    latest_version = chapter["versions"][-1]
    assert latest_version["version_id"] == second_body["version_id"]
    assert latest_version["composition_run_id"] == second_body["run_id"]
    assert latest_version["composition_snapshot_id"] == second_body["snapshot_id"]
    assert latest_version["operation_receipt_id"] == second_body["operation_receipt_id"]


def test_compose_chapter_failed_run_has_receipt_but_no_provenance_block(tmp_path: Path):
    """Failed compose runs persist run/receipt records but do not create provenance text blocks."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}

    client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]

    failed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert failed.status_code == 200
    body = failed.json()
    assert body["status"] == "failed"

    receipt_path = app_module._artifact_path(body["operation_receipt_id"])
    block_path = app_module._artifact_path(f"PBLK-{body['run_id']}-001")
    assert receipt_path.exists()
    assert not block_path.exists()

    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["status"] == "failed"
    assert receipt["version_id"] is None




def test_refresh_chapter_success_creates_snapshot_run_receipt_and_new_version(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    prior_version_id = chapter["active_version_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    refreshed = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "Flow Through refresh."},
    )
    assert refreshed.status_code == 200
    body = refreshed.json()
    assert body["status"] == "succeeded"
    assert body["run_id"].startswith("RRUN-")
    assert body["version_id"] is not None
    assert body["version_id"] != prior_version_id

    run = client.get(f"/api/planning-studio/refresh-runs/{body['run_id']}", params=ws_params).json()
    assert run["operation_family"] == "chapter_refresh"
    assert run["status"] == "succeeded"
    assert run["snapshot"]["description"].startswith("Snapshot for chapter_refresh")

    chapter_after = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    latest = chapter_after["versions"][-1]
    assert latest["source"] == "ai_refresh"
    assert latest["version_id"] == body["version_id"]
    assert chapter_after["active_version_id"] == body["version_id"]
    if prior_version_id:
        assert any(version["version_id"] == prior_version_id for version in chapter_after["versions"])


def test_refresh_chapter_failed_run_does_not_mutate_current_version(tmp_path: Path):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    prior_active = chapter["active_version_id"]

    failed = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert failed.status_code == 200
    failed_body = failed.json()
    assert failed_body["status"] == "failed"
    assert failed_body["version_id"] is None

    run = client.get(
        f"/api/planning-studio/refresh-runs/{failed_body['run_id']}",
        params=ws_params,
    ).json()
    assert run["status"] == "failed"
    assert run["operation_family"] == "chapter_refresh"

    receipt_path = app_module._artifact_path(failed_body["operation_receipt_id"])
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["status"] == "failed"
    assert receipt["version_id"] is None

    chapter_after = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    assert chapter_after["active_version_id"] == prior_active


def test_refresh_run_lookup_recovery_by_chapter(tmp_path: Path, monkeypatch):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    started = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()

    recovered = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/refresh-run",
        params=ws_params,
    )
    assert recovered.status_code == 200
    body = recovered.json()
    assert body["lookup_mode"] == "latest_terminal"
    assert body["run_id"] == started["run_id"]
    assert body["operation_family"] == "chapter_refresh"


def test_batch_refresh_parent_record_serialization(tmp_path: Path):
    import novelwriter.web.app as app_module

    _build_client(tmp_path)
    project_id = "PROJ-BATCH-001"
    run_id = app_module._batch_refresh_run_id(project_id, app_module._next_batch_refresh_seq(project_id))
    target_ids = [
        app_module._batch_refresh_target_id(run_id, 1),
        app_module._batch_refresh_target_id(run_id, 2),
        app_module._batch_refresh_target_id(run_id, 3),
    ]
    record = app_module.build_batch_refresh_run_record(
        run_id=run_id,
        project_id=project_id,
        status="queued",
        initiated_at="2026-04-22T00:00:00+00:00",
        requested_chapter_ids=["CH-001", "CH-002", "CH-003"],
        requested_packet_ids=["CPKT-001", "CPKT-002", "CPKT-003"],
        target_ids=target_ids,
    )
    app_module._save_batch_refresh_run(record)
    for index, target_id in enumerate(target_ids):
        app_module._save_batch_refresh_target(
            app_module.build_batch_refresh_target_record(
                target_id=target_id,
                run_id=run_id,
                project_id=project_id,
                requested_order_index=index,
                chapter_id=f"CH-00{index + 1}",
                packet_id=f"CPKT-00{index + 1}",
                status="queued",
            )
        )

    loaded = app_module._load_batch_refresh_run_with_targets(run_id, project_id)
    assert loaded["document_type"] == "batch_refresh_run"
    assert loaded["run_id"].startswith("BRRUN-")
    assert loaded["operation_family"] == BATCH_REFRESH_OPERATION_FAMILY
    assert loaded["requested_chapter_ids"] == ["CH-001", "CH-002", "CH-003"]
    assert loaded["requested_packet_ids"] == ["CPKT-001", "CPKT-002", "CPKT-003"]
    assert loaded["target_ids"] == target_ids
    assert loaded["target_count"] == 3
    assert [target["target_id"] for target in loaded["targets"]] == target_ids


def test_batch_refresh_target_record_serialization(tmp_path: Path):
    import novelwriter.web.app as app_module

    _build_client(tmp_path)
    project_id = "PROJ-BATCH-002"
    run_id = app_module._batch_refresh_run_id(project_id, app_module._next_batch_refresh_seq(project_id))
    target_1 = app_module._batch_refresh_target_id(run_id, 1)
    target_2 = app_module._batch_refresh_target_id(run_id, 2)
    run_record = app_module.build_batch_refresh_run_record(
        run_id=run_id,
        project_id=project_id,
        status="partially_succeeded",
        initiated_at="2026-04-22T00:00:00+00:00",
        completed_at="2026-04-22T00:01:00+00:00",
        requested_chapter_ids=["CH-010", "CH-011"],
        target_ids=[target_1, target_2],
        successful_targets=["CH-010"],
        failed_targets=["CH-011"],
    )
    app_module._save_batch_refresh_run(run_record)

    first_target = app_module.build_batch_refresh_target_record(
        target_id=target_1,
        run_id=run_id,
        project_id=project_id,
        requested_order_index=0,
        chapter_id="CH-010",
        packet_id="CPKT-010",
        status="succeeded",
        version_id="VER-010",
        operation_receipt_id="OREC-RRUN-CH-010",
        prior_version_id="VER-009",
        compare_version_id="VER-009",
        writing_studio_path="/workstation?chapter_id=CH-010&refresh_run_id=RRUN-CH-010",
    )
    second_target = app_module.build_batch_refresh_target_record(
        target_id=target_2,
        run_id=run_id,
        project_id=project_id,
        requested_order_index=1,
        chapter_id="CH-011",
        packet_id="CPKT-011",
        status="failed",
        prior_version_id="VER-110",
        compare_version_id="VER-110",
        error="Upstream gate blocked refresh.",
    )
    app_module._save_batch_refresh_target(first_target)
    app_module._save_batch_refresh_target(second_target)

    loaded = app_module._load_batch_refresh_run_with_targets(run_id, project_id)
    assert len(loaded["targets"]) == 2
    assert loaded["targets"][0]["target_id"] == target_1
    assert loaded["targets"][0]["chapter_id"] == "CH-010"
    assert loaded["targets"][0]["requested_order_index"] == 0
    assert loaded["targets"][0]["status"] == "succeeded"
    assert loaded["targets"][0]["version_id"] == "VER-010"
    assert loaded["targets"][0]["operation_receipt_id"] == "OREC-RRUN-CH-010"
    assert loaded["targets"][0]["compare_version_id"] == "VER-009"
    assert loaded["targets"][1]["target_id"] == target_2
    assert loaded["targets"][1]["chapter_id"] == "CH-011"
    assert loaded["targets"][1]["requested_order_index"] == 1
    assert loaded["targets"][1]["status"] == "failed"
    assert loaded["targets"][1]["error"] == "Upstream gate blocked refresh."


def test_batch_refresh_parent_preserves_requested_target_order(tmp_path: Path):
    import novelwriter.web.app as app_module

    _build_client(tmp_path)
    project_id = "PROJ-BATCH-003"
    run_id = app_module._batch_refresh_run_id(project_id, app_module._next_batch_refresh_seq(project_id))
    target_ids = [
        app_module._batch_refresh_target_id(run_id, 1),
        app_module._batch_refresh_target_id(run_id, 2),
        app_module._batch_refresh_target_id(run_id, 3),
    ]
    requested_chapters = ["CH-100", "CH-090", "CH-110"]
    requested_packets = ["CPKT-100", "CPKT-090", "CPKT-110"]
    app_module._save_batch_refresh_run(
        app_module.build_batch_refresh_run_record(
            run_id=run_id,
            project_id=project_id,
            status="running",
            initiated_at="2026-04-22T00:00:00+00:00",
            requested_chapter_ids=requested_chapters,
            requested_packet_ids=requested_packets,
            target_ids=target_ids,
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_ids[1],
            run_id=run_id,
            project_id=project_id,
            requested_order_index=1,
            chapter_id="CH-090",
            packet_id="CPKT-090",
            status="queued",
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_ids[0],
            run_id=run_id,
            project_id=project_id,
            requested_order_index=0,
            chapter_id="CH-100",
            packet_id="CPKT-100",
            status="queued",
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_ids[2],
            run_id=run_id,
            project_id=project_id,
            requested_order_index=2,
            chapter_id="CH-110",
            packet_id="CPKT-110",
            status="queued",
        )
    )
    loaded = app_module._load_batch_refresh_run_with_targets(run_id, project_id)
    assert loaded["requested_chapter_ids"] == requested_chapters
    assert loaded["requested_packet_ids"] == requested_packets
    assert loaded["target_ids"] == target_ids
    assert [target["target_id"] for target in loaded["targets"]] == target_ids


def test_batch_refresh_parent_partial_success_truth(tmp_path: Path):
    import novelwriter.web.app as app_module

    _build_client(tmp_path)
    project_id = "PROJ-BATCH-004"
    run_id = app_module._batch_refresh_run_id(project_id, app_module._next_batch_refresh_seq(project_id))
    target_ids = [
        app_module._batch_refresh_target_id(run_id, 1),
        app_module._batch_refresh_target_id(run_id, 2),
        app_module._batch_refresh_target_id(run_id, 3),
    ]
    app_module._save_batch_refresh_run(
        app_module.build_batch_refresh_run_record(
            run_id=run_id,
            project_id=project_id,
            status="partially_succeeded",
            initiated_at="2026-04-22T00:00:00+00:00",
            completed_at="2026-04-22T00:03:00+00:00",
            requested_chapter_ids=["CH-201", "CH-202", "CH-203"],
            target_ids=target_ids,
            successful_targets=["CH-201", "CH-203"],
            failed_targets=["CH-202"],
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_ids[0],
            run_id=run_id,
            project_id=project_id,
            requested_order_index=0,
            chapter_id="CH-201",
            packet_id="CPKT-201",
            status="succeeded",
            version_id="VER-201",
            operation_receipt_id="OREC-201",
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_ids[1],
            run_id=run_id,
            project_id=project_id,
            requested_order_index=1,
            chapter_id="CH-202",
            packet_id="CPKT-202",
            status="failed",
            error="failed target",
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_ids[2],
            run_id=run_id,
            project_id=project_id,
            requested_order_index=2,
            chapter_id="CH-203",
            packet_id="CPKT-203",
            status="succeeded",
            version_id="VER-203",
            operation_receipt_id="OREC-203",
        )
    )
    loaded = app_module._load_batch_refresh_run_with_targets(run_id, project_id)
    assert loaded["status"] == "partially_succeeded"
    assert loaded["target_count"] == 3
    assert loaded["succeeded_count"] == 2
    assert loaded["failed_count"] == 1
    assert loaded["successful_targets"] == ["CH-201", "CH-203"]
    assert loaded["failed_targets"] == ["CH-202"]


def _prepare_batch_refresh_stale_chapters(client: TestClient, monkeypatch):
    import novelwriter.web.app as app_module

    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/demo/seed").status_code == 200
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    chapters = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    selected = chapters[:2]
    for chapter in selected:
        response = client.post(
            "/api/planning-studio/compose-chapter",
            params=ws_params,
            json={"chapter_id": chapter["chapter_id"]},
        )
        assert response.status_code == 200
        assert response.json()["status"] == "succeeded"

    original_context = app_module._project_governing_context

    def changed_context(project_id: str):
        context = original_context(project_id)
        context["governed_revision"] = "SPEC-BATCH-STALE-001"
        context["predraft_refs"] = dict(context["predraft_refs"])
        structure = dict(context["predraft_refs"]["structure_model"])
        structure["revision_id"] = "STRUCT-BATCH-STALE-001"
        context["predraft_refs"]["structure_model"] = structure
        controls = dict(context["runtime_controls"])
        selected_packs = dict(controls.get("selected_packs") or {})
        selected_packs["voice_pack_id"] = "VP-BATCH-STALE-001"
        controls["selected_packs"] = selected_packs
        context["runtime_controls"] = controls
        return context

    monkeypatch.setattr(app_module, "_project_governing_context", changed_context)
    planning_grid = client.get("/api/workstation/planning-grid", params=ws_params).json()
    row_id = planning_grid["rows"][0]["id"]
    assert (
        client.patch(
            f"/api/workstation/planning-grid/{row_id}",
            params=ws_params,
            json={"notes": "Trigger batch stale-state sync"},
        ).status_code
        == 200
    )
    return ws_params, selected


def test_batch_refresh_preflight_route_preserves_order_and_unknown_truth(
    tmp_path: Path, monkeypatch
):
    client = _build_client(tmp_path)
    ws_params, selected = _prepare_batch_refresh_stale_chapters(client, monkeypatch)
    requested = [selected[1]["chapter_id"], "CH-DOES-NOT-EXIST", selected[0]["chapter_id"]]

    response = client.post(
        "/api/planning-studio/refresh-chapters/preflight",
        params=ws_params,
        json={"chapter_ids": requested},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["requested_chapter_ids"] == requested
    assert [item["chapter_id"] for item in body["chapter_preflights"]] == requested
    assert body["eligible_chapter_ids"] == [selected[1]["chapter_id"], selected[0]["chapter_id"]]
    assert body["eligible_count"] == 2
    assert body["ineligible_count"] == 1
    assert body["ineligible"][0]["chapter_id"] == "CH-DOES-NOT-EXIST"


def test_batch_refresh_rejects_duplicate_requested_chapters(tmp_path: Path, monkeypatch):
    client = _build_client(tmp_path)
    ws_params, selected = _prepare_batch_refresh_stale_chapters(client, monkeypatch)
    chapter_id = selected[0]["chapter_id"]

    response = client.post(
        "/api/planning-studio/refresh-chapters/preflight",
        params=ws_params,
        json={"chapter_ids": [chapter_id, chapter_id]},
    )

    assert response.status_code == 400
    assert "Duplicate chapter_ids" in response.json()["detail"]


def test_batch_refresh_launch_retrieval_recovery_and_mixed_truth(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    ws_params, selected = _prepare_batch_refresh_stale_chapters(client, monkeypatch)
    first_chapter = selected[0]
    second_chapter = selected[1]
    second_packet_id = second_chapter["packet_id"]
    before = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    second_before = next(
        chapter for chapter in before if chapter["chapter_id"] == second_chapter["chapter_id"]
    )
    second_active_before = second_before["active_version_id"]

    original_prepare = app_module._prepare_packet_for_refresh

    def fail_second_target(packet_ref: str, project_id: str, **kwargs):
        if packet_ref == second_packet_id:
            raise HTTPException(status_code=409, detail="Forced target failure.")
        return original_prepare(packet_ref, project_id, **kwargs)

    monkeypatch.setattr(app_module, "_prepare_packet_for_refresh", fail_second_target)

    launch = client.post(
        "/api/planning-studio/refresh-chapters",
        params=ws_params,
        json={"chapter_ids": [first_chapter["chapter_id"], second_chapter["chapter_id"]]},
    )

    assert launch.status_code == 200
    body = launch.json()["run"]
    assert body["run_id"].startswith("BRRUN-")
    assert body["snapshot"]["snapshot_scope"] == "project"
    assert body["status"] == "partially_succeeded"
    assert body["writing_studio_path"]
    assert f"batch_refresh_run_id={body['run_id']}" in body["writing_studio_path"]
    assert body["successful_targets"] == [first_chapter["chapter_id"]]
    assert body["failed_targets"] == [second_chapter["chapter_id"]]
    assert [target["chapter_id"] for target in body["targets"]] == [
        first_chapter["chapter_id"],
        second_chapter["chapter_id"],
    ]
    success_target, failed_target = body["targets"]
    assert success_target["status"] == "succeeded"
    assert success_target["prior_version_id"] == success_target["compare_version_id"]
    assert success_target["version_id"]
    assert success_target["operation_receipt_id"]
    assert failed_target["status"] == "failed"
    assert failed_target["version_id"] is None
    assert "Forced target failure" in failed_target["error"]

    retrieved = client.get(
        f"/api/planning-studio/batch-refresh-runs/{body['run_id']}",
        params=ws_params,
    )
    assert retrieved.status_code == 200
    assert retrieved.json()["status"] == "partially_succeeded"
    recovered = client.get("/api/planning-studio/batch-refresh-run", params=ws_params)
    assert recovered.status_code == 200
    assert recovered.json()["lookup_mode"] == "latest_terminal"
    assert recovered.json()["run_id"] == body["run_id"]

    other_project = client.post(
        "/api/projects",
        json={"title": "Wrong Project", "workflow_mode": "hybrid", "context": {}},
    )
    assert other_project.status_code == 200
    wrong_project = client.get(
        f"/api/planning-studio/batch-refresh-runs/{body['run_id']}",
        params={"project_id": other_project.json()["project_id"]},
    )
    assert wrong_project.status_code == 403

    after = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    second_after = next(
        chapter for chapter in after if chapter["chapter_id"] == second_chapter["chapter_id"]
    )
    assert second_after["active_version_id"] == second_active_before


def test_batch_refresh_snapshot_preserves_requested_ineligible_targets(
    tmp_path: Path, monkeypatch
):
    client = _build_client(tmp_path)
    ws_params, selected = _prepare_batch_refresh_stale_chapters(client, monkeypatch)
    requested = [selected[0]["chapter_id"], "CH-DOES-NOT-EXIST"]

    launch = client.post(
        "/api/planning-studio/refresh-chapters",
        params=ws_params,
        json={"chapter_ids": requested},
    )

    assert launch.status_code == 422
    detail = launch.json()["detail"]
    assert detail["error"] == "ineligible_chapters"
    assert detail["ineligible_chapter_ids"] == ["CH-DOES-NOT-EXIST"]
    assert detail["chapter_preflights"][1]["chapter_id"] == "CH-DOES-NOT-EXIST"
    assert detail["chapter_preflights"][1]["eligible"] is False

    recovered = client.get("/api/planning-studio/batch-refresh-run", params=ws_params)
    assert recovered.status_code == 404


def test_batch_refresh_committed_pending_finalization_truth(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    ws_params, selected = _prepare_batch_refresh_stale_chapters(client, monkeypatch)
    chapter_id = selected[0]["chapter_id"]
    original_write_json = app_module._write_json

    def fail_committed_batch_block(path: Path, data: dict):
        if (
            data.get("document_type") == "manuscript_provenance_block"
            and str(data.get("block_id") or "").startswith("PBLK-BRTGT-")
            and data.get("commit_state") == "committed"
        ):
            raise OSError("simulated persistent batch provenance finalization failure")
        return original_write_json(path, data)

    monkeypatch.setattr(app_module, "_write_json", fail_committed_batch_block)

    launch = client.post(
        "/api/planning-studio/refresh-chapters",
        params=ws_params,
        json={"chapter_ids": [chapter_id]},
    )

    assert launch.status_code == 200
    body = launch.json()["run"]
    assert body["status"] == "committed_pending_finalization"
    assert body["successful_targets"] == [chapter_id]
    assert body["failed_targets"] == []
    assert body["targets"][0]["status"] == "committed_pending_finalization"
    assert body["targets"][0]["version_id"]
    assert body["writing_studio_path"]

    receipt = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/operation-receipt",
        params=ws_params,
    )
    assert receipt.status_code == 200
    assert receipt.json()["operation_receipt"]["status"] == "committed_pending_finalization"

    records = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params=ws_params,
    )
    assert records.status_code == 200
    assert records.json()["provenance_records"][-1]["commit_state"] == (
        "committed_pending_finalization"
    )


def test_single_chapter_run_serialization_contract_unchanged(tmp_path: Path, monkeypatch):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    composed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()
    run = client.get(
        f"/api/planning-studio/compose-runs/{composed['run_id']}",
        params=ws_params,
    ).json()
    chapter_lookup = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/compose-run",
        params=ws_params,
    ).json()

    assert run["run_id"].startswith("CRUN-")
    assert run["operation_family"] == "chapter_composition"
    assert run["initiated_at"] is not None
    assert run["completed_at"] is not None
    assert "writing_studio_path" in run
    assert chapter_lookup["lookup_mode"] in {"running", "latest_terminal"}


def test_single_chapter_refresh_run_serialization_contract_unchanged(tmp_path: Path, monkeypatch):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    refreshed = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()
    run = client.get(
        f"/api/planning-studio/refresh-runs/{refreshed['run_id']}",
        params=ws_params,
    ).json()
    chapter_lookup = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/refresh-run",
        params=ws_params,
    ).json()
    assert run["run_id"].startswith("RRUN-")
    assert run["operation_family"] == "chapter_refresh"
    assert run["initiated_at"] is not None
    assert run["completed_at"] is not None
    assert "writing_studio_path" in run
    assert chapter_lookup["lookup_mode"] in {"running", "latest_terminal"}


def test_batch_refresh_target_loader_surfaces_malformed_target(tmp_path: Path):
    import novelwriter.web.app as app_module

    _build_client(tmp_path)
    project_id = "PROJ-BATCH-005"
    run_id = app_module._batch_refresh_run_id(project_id, app_module._next_batch_refresh_seq(project_id))
    target_id = app_module._batch_refresh_target_id(run_id, 1)
    app_module._save_batch_refresh_run(
        app_module.build_batch_refresh_run_record(
            run_id=run_id,
            project_id=project_id,
            status="running",
            initiated_at="2026-04-22T00:00:00+00:00",
            requested_chapter_ids=["CH-301"],
            target_ids=[target_id],
        )
    )
    app_module._write_json(app_module._artifact_path(target_id), {"document_type": "batch_refresh_target"})
    with pytest.raises(HTTPException) as exc:
        app_module._load_batch_refresh_run_with_targets(run_id, project_id)
    assert exc.value.status_code == 500
    assert "could not be loaded" in str(exc.value.detail) or "mismatched" in str(exc.value.detail)


def test_batch_refresh_target_loader_rejects_mismatched_run_id(tmp_path: Path):
    import novelwriter.web.app as app_module

    _build_client(tmp_path)
    project_id = "PROJ-BATCH-006"
    run_id = app_module._batch_refresh_run_id(project_id, app_module._next_batch_refresh_seq(project_id))
    target_id = app_module._batch_refresh_target_id(run_id, 1)
    app_module._save_batch_refresh_run(
        app_module.build_batch_refresh_run_record(
            run_id=run_id,
            project_id=project_id,
            status="running",
            initiated_at="2026-04-22T00:00:00+00:00",
            requested_chapter_ids=["CH-401"],
            target_ids=[target_id],
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_id,
            run_id="BRRUN-WRONG-001",
            project_id=project_id,
            requested_order_index=0,
            chapter_id="CH-401",
            packet_id="CPKT-401",
            status="queued",
        )
    )
    with pytest.raises(HTTPException) as exc:
        app_module._load_batch_refresh_run_with_targets(run_id, project_id)
    assert exc.value.status_code == 500
    assert "does not belong to run" in str(exc.value.detail)


def test_batch_refresh_target_loader_rejects_mismatched_project_id(tmp_path: Path):
    import novelwriter.web.app as app_module

    _build_client(tmp_path)
    project_id = "PROJ-BATCH-007"
    run_id = app_module._batch_refresh_run_id(project_id, app_module._next_batch_refresh_seq(project_id))
    target_id = app_module._batch_refresh_target_id(run_id, 1)
    app_module._save_batch_refresh_run(
        app_module.build_batch_refresh_run_record(
            run_id=run_id,
            project_id=project_id,
            status="running",
            initiated_at="2026-04-22T00:00:00+00:00",
            requested_chapter_ids=["CH-501"],
            target_ids=[target_id],
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_id,
            run_id=run_id,
            project_id="PROJ-WRONG-999",
            requested_order_index=0,
            chapter_id="CH-501",
            packet_id="CPKT-501",
            status="queued",
        )
    )
    with pytest.raises(HTTPException) as exc:
        app_module._load_batch_refresh_run_with_targets(run_id, project_id)
    assert exc.value.status_code == 500
    assert "does not belong to project" in str(exc.value.detail)


def test_batch_refresh_preflight_is_inspection_only_and_does_not_bootstrap(tmp_path: Path):
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    project_id = ARCHIVE_SIEGE_DEMO_PROJECT_ID
    artifact_dir = tmp_path / "artifacts"
    before_packets = list(artifact_dir.glob(f"CPKT-{project_id}-*.json"))

    response = client.post(
        "/api/planning-studio/refresh-chapters/preflight",
        params={"project_id": project_id},
        json={"chapter_ids": ["CH-1"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["eligible_chapter_ids"] == []
    assert body["ineligible"][0]["chapter_id"] == "CH-1"
    assert body["chapter_preflights"][0]["reason"]

    after_packets = list(artifact_dir.glob(f"CPKT-{project_id}-*.json"))
    assert len(after_packets) == len(before_packets)


def test_batch_refresh_launch_strictly_rejects_unknown_or_ineligible_chapters(tmp_path: Path):
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    project_id = ARCHIVE_SIEGE_DEMO_PROJECT_ID
    response = client.post(
        "/api/planning-studio/refresh-chapters",
        params={"project_id": project_id},
        json={"chapter_ids": ["CH-UNKNOWN"]},
    )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail["error"] == "ineligible_chapters"
    assert detail["ineligible_chapter_ids"] == ["CH-UNKNOWN"]
    assert detail["chapter_preflights"][0]["eligible"] is False


def test_batch_refresh_run_retrieval_and_project_lookup_contracts(tmp_path: Path):
    import novelwriter.web.app as app_module

    _build_client(tmp_path)
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    project_id = ARCHIVE_SIEGE_DEMO_PROJECT_ID
    run_id = app_module._batch_refresh_run_id(project_id, app_module._next_batch_refresh_seq(project_id))
    target_id = app_module._batch_refresh_target_id(run_id, 1)
    app_module._save_batch_refresh_run(
        app_module.build_batch_refresh_run_record(
            run_id=run_id,
            project_id=project_id,
            status="succeeded",
            initiated_at="2026-04-22T00:00:00+00:00",
            completed_at="2026-04-22T00:01:00+00:00",
            requested_chapter_ids=["CH-1"],
            requested_packet_ids=["CPKT-1"],
            target_ids=[target_id],
            successful_targets=["CH-1"],
            failed_targets=[],
        )
    )
    app_module._save_batch_refresh_target(
        app_module.build_batch_refresh_target_record(
            target_id=target_id,
            run_id=run_id,
            project_id=project_id,
            requested_order_index=0,
            chapter_id="CH-1",
            packet_id="CPKT-1",
            status="succeeded",
            version_id="VER-1",
            operation_receipt_id="OREC-1",
        )
    )
    by_id = client.get(f"/api/planning-studio/batch-refresh-runs/{run_id}", params={"project_id": project_id})
    assert by_id.status_code == 200
    assert by_id.json()["run_id"] == run_id

    lookup = client.get("/api/planning-studio/batch-refresh-run", params={"project_id": project_id})
    assert lookup.status_code == 200
    lookup_body = lookup.json()
    assert lookup_body["lookup_mode"] == "latest_terminal"
    assert lookup_body["run_id"] == run_id


def test_refresh_preflight_warns_for_manual_content_layered_on_ai(tmp_path: Path, monkeypatch):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200
    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    assert (
        client.post(
            "/api/planning-studio/compose-chapter",
            params=ws_params,
            json={"chapter_id": chapter_id},
        ).status_code
        == 200
    )
    manual_text = "<p>" + "word " * 70 + "</p>"
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": manual_text, "note": "manual rewrite"},
        ).status_code
        == 200
    )

    preflight = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/refresh-preflight",
        params=ws_params,
    )
    assert preflight.status_code == 200
    body = preflight.json()
    assert body["requires_manual_edit_loss_warning"] is True
    assert body["manual_word_count"] >= 50
    assert body["ai_base_version_id"] is not None


def test_refresh_snapshot_id_does_not_collide_with_existing_compose_snapshot(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    composed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()
    refreshed = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()

    assert composed["snapshot_id"] != refreshed["snapshot_id"]


def test_refresh_preflight_no_warning_without_ai_ancestor(tmp_path: Path):
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]

    manual_text = "<p>" + "manual " * 80 + "</p>"
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": manual_text, "note": "manual only"},
        ).status_code
        == 200
    )

    preflight = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/refresh-preflight",
        params=ws_params,
    )
    assert preflight.status_code == 200
    body = preflight.json()
    assert body["requires_manual_edit_loss_warning"] is False
    assert body["ai_base_version_id"] is None


def test_refresh_preflight_no_warning_for_trivial_manual_tweak_on_ai_base(
    tmp_path: Path, monkeypatch
):
    """A trivial manual tweak (few added words) on top of an AI base must NOT trigger a warning."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    assert bootstrap.status_code == 200
    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    assert (
        client.post(
            "/api/planning-studio/compose-chapter",
            params=ws_params,
            json={"chapter_id": chapter_id},
        ).status_code
        == 200
    )

    # Get the current AI-composed prose and append only 3 words — a trivial delta.
    chapter_after_compose = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    ai_prose = chapter_after_compose["prose"] or "<p>base text</p>"
    trivial_edit = ai_prose + " Minor note here."

    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": trivial_edit, "note": "trivial correction"},
        ).status_code
        == 200
    )

    preflight = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/refresh-preflight",
        params=ws_params,
    )
    assert preflight.status_code == 200
    body = preflight.json()
    # Trivial change (3 words added) is below the material delta threshold → no warning.
    assert body["requires_manual_edit_loss_warning"] is False
    assert body["ai_base_version_id"] is not None
    assert body["manual_added_words"] < 20


def test_refresh_preflight_warns_for_substantive_manual_rewrite_on_ai_base(
    tmp_path: Path, monkeypatch
):
    """A substantive manual rewrite (many changed words) on an AI base MUST trigger a warning."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    assert bootstrap.status_code == 200
    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    assert (
        client.post(
            "/api/planning-studio/compose-chapter",
            params=ws_params,
            json={"chapter_id": chapter_id},
        ).status_code
        == 200
    )

    # Replace the prose with 80 completely different words — clearly substantive.
    substantive_text = "<p>" + "rewritten " * 80 + "</p>"
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": substantive_text, "note": "full manual rewrite"},
        ).status_code
        == 200
    )

    preflight = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/refresh-preflight",
        params=ws_params,
    )
    assert preflight.status_code == 200
    body = preflight.json()
    # Substantive rewrite (80 fully different words) exceeds the material delta threshold → warning.
    assert body["requires_manual_edit_loss_warning"] is True
    assert body["manual_added_words"] >= 20
    assert body["ai_base_version_id"] is not None


def test_refresh_post_persist_failure_run_still_succeeds(tmp_path: Path, monkeypatch):
    """When a post-persist derivative (e.g. release projection) raises, the run must still
    succeed and the new ai_refresh version must remain committed — no false failure state."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    bootstrap = client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params)
    assert bootstrap.status_code == 200

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    prior_version_id = chapter["active_version_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    def _failing_projection(*args: object, **kwargs: object) -> None:
        raise RuntimeError("simulated post-persist failure")

    # Simulate _refresh_release_projection failing after version has been persisted.
    monkeypatch.setattr(app_module, "_refresh_release_projection", _failing_projection)

    result = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "post-persist failure test"},
    )
    assert result.status_code == 200
    body = result.json()

    # The refresh must be recorded as succeeded — the version was committed before the error.
    assert body["status"] == "succeeded", f"Expected succeeded, got: {body.get('status')}"
    assert body["version_id"] is not None
    assert body["version_id"] != prior_version_id

    # The run record must reflect the success.
    run = client.get(
        f"/api/planning-studio/refresh-runs/{body['run_id']}", params=ws_params
    ).json()
    assert run["status"] == "succeeded"
    assert run["operation_family"] == "chapter_refresh"

    # The chapter's active version must have changed to the new ai_refresh version.
    chapter_after = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    assert chapter_after["active_version_id"] == body["version_id"]
    latest = chapter_after["versions"][-1]
    assert latest["source"] == "ai_refresh"


def test_refresh_authoritative_lifecycle_write_failure_prevents_version_commit(
    tmp_path: Path, monkeypatch
):
    """Authoritative lifecycle write failure must prevent the chapter version from
    being committed.

    This is the regression test for the post-commit lifecycle hole: before the fix,
    receipt/provenance/terminal-run writes happened AFTER _persist_packet_revision,
    so a failure in any of those writes left a committed chapter version with an
    incomplete authoritative lifecycle chain.

    The refresh route now stages non-success authoritative records before commit and
    only finalizes success after `_persist_packet_revision(...)` succeeds. If any
    authoritative pre-commit staging write fails, the operation surfaces as HTTP 500
    and the chapter state must remain exactly as it was before the call.
    """
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    prior_version_id = chapter["active_version_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    original_write_json = app_module._write_json
    receipt_write_attempted = []

    def _fail_on_receipt_write(path: object, data: object) -> object:
        # Fail the first time the route tries to persist the operation receipt.
        if (
            isinstance(data, dict)
            and data.get("document_type") == "ai_operation_receipt"
            and not receipt_write_attempted
        ):
            receipt_write_attempted.append(str(path))
            raise OSError("simulated authoritative receipt write failure")
        return original_write_json(path, data)

    monkeypatch.setattr(app_module, "_write_json", _fail_on_receipt_write)

    result = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "authoritative write failure test"},
    )

    # The route must surface the infrastructure failure, not silently succeed.
    assert result.status_code == 500, (
        f"Expected 500 from authoritative write failure, got {result.status_code}: {result.text}"
    )
    assert receipt_write_attempted, "Receipt write must have been attempted"

    # CRITICAL: The chapter version must NOT have advanced.
    # `_persist_packet_revision(...)` is called after the non-success pre-commit
    # staging writes, so a staging write failure must leave chapter state unchanged.
    chapter_after = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    assert chapter_after["active_version_id"] == prior_version_id, (
        "Chapter version must not advance when an authoritative lifecycle write fails"
    )

    # Confirm the prior version is still the active one in the version list.
    if prior_version_id:
        version_ids = [v["version_id"] for v in chapter_after["versions"]]
        assert prior_version_id in version_ids
        # No new ai_refresh version must have been added.
        new_refresh_versions = [
            v for v in chapter_after["versions"]
            if v["source"] == "ai_refresh"
            and v["version_id"] != prior_version_id
        ]
        assert not new_refresh_versions, (
            "No new ai_refresh version should exist when authoritative write failed"
        )


def test_refresh_commit_failure_does_not_leave_durable_false_success(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    prior_version_id = chapter["active_version_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    def _failing_commit(*args: object, **kwargs: object) -> object:
        raise RuntimeError("simulated _persist_packet_revision failure")

    monkeypatch.setattr(app_module, "_persist_packet_revision", _failing_commit)

    result = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "commit failure regression"},
    )

    assert result.status_code == 500, (
        f"Expected 500 from commit failure, got {result.status_code}: {result.text}"
    )

    chapter_after = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    assert chapter_after["active_version_id"] == prior_version_id

    run_id = f"RRUN-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}-{chapter_id}-001"
    receipt_id = f"OREC-{run_id}"
    block_id = f"PBLK-{run_id}-001"

    receipt = json.loads(app_module._artifact_path(receipt_id).read_text(encoding="utf-8"))
    assert receipt["status"] == "failed"
    assert receipt["version_id"] is None
    assert "commit failed" in str(receipt["error"]).lower()

    run = client.get(f"/api/planning-studio/refresh-runs/{run_id}", params=ws_params).json()
    assert run["status"] == "failed"
    assert run["version_id"] is None
    assert run["writing_studio_path"] is None
    assert "commit failed" in str(run["error"]).lower()

    block = json.loads(app_module._artifact_path(block_id).read_text(encoding="utf-8"))
    assert block["commit_state"] == "commit_failed"
    assert block["version_id"] != prior_version_id


def test_refresh_committed_block_write_failure_is_retried_to_terminal_success(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    original_write_json = app_module._write_json
    committed_block_failures = []

    def _fail_first_committed_block_write(path: object, data: object) -> object:
        if (
            isinstance(data, dict)
            and data.get("document_type") == "manuscript_provenance_block"
            and data.get("commit_state") == "committed"
            and not committed_block_failures
        ):
            committed_block_failures.append(str(path))
            raise OSError("simulated committed block finalization failure")
        return original_write_json(path, data)

    monkeypatch.setattr(app_module, "_write_json", _fail_first_committed_block_write)

    result = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "retry committed block finalization"},
    )
    assert result.status_code == 200
    assert committed_block_failures
    body = result.json()
    assert body["status"] == "succeeded"

    run = client.get(f"/api/planning-studio/refresh-runs/{body['run_id']}", params=ws_params).json()
    assert run["status"] == "succeeded"

    block_id = f"PBLK-{body['run_id']}-001"
    block = json.loads(app_module._artifact_path(block_id).read_text(encoding="utf-8"))
    assert block["commit_state"] == "committed"

    receipt = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/operation-receipt",
        params={**ws_params, "version_id": body["version_id"]},
    )
    assert receipt.status_code == 200
    assert receipt.json()["operation_receipt"]["status"] == "succeeded"


def test_refresh_success_receipt_write_failure_is_retried_to_terminal_success(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    original_write_json = app_module._write_json
    success_receipt_failures = []

    def _fail_first_success_receipt_write(path: object, data: object) -> object:
        if (
            isinstance(data, dict)
            and data.get("document_type") == "ai_operation_receipt"
            and data.get("status") == "succeeded"
            and not success_receipt_failures
        ):
            success_receipt_failures.append(str(path))
            raise OSError("simulated success receipt finalization failure")
        return original_write_json(path, data)

    monkeypatch.setattr(app_module, "_write_json", _fail_first_success_receipt_write)

    result = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "retry success receipt finalization"},
    )
    assert result.status_code == 200
    assert success_receipt_failures
    body = result.json()

    receipt_path = app_module._artifact_path(body["operation_receipt_id"])
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["status"] == "succeeded"

    provenance = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params={**ws_params, "version_id": body["version_id"]},
    )
    assert provenance.status_code == 200
    assert provenance.json()["provenance_records"][-1]["commit_state"] == "committed"


def test_refresh_success_run_save_failure_is_retried_to_terminal_success(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    original_save_run = app_module._save_composition_run
    success_run_failures = []

    def _fail_once_on_success_run(run_record: dict[str, object]) -> None:
        if run_record.get("status") == "succeeded" and not success_run_failures:
            success_run_failures.append(str(run_record.get("run_id") or ""))
            raise OSError("simulated success run finalization failure")
        return original_save_run(run_record)

    monkeypatch.setattr(app_module, "_save_composition_run", _fail_once_on_success_run)

    result = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "retry success run finalization"},
    )
    assert result.status_code == 200
    assert success_run_failures
    body = result.json()

    run = client.get(f"/api/planning-studio/refresh-runs/{body['run_id']}", params=ws_params).json()
    assert run["status"] == "succeeded"
    assert run["writing_studio_path"] == body["writing_studio_path"]

    receipt = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/operation-receipt",
        params={**ws_params, "version_id": body["version_id"]},
    )
    assert receipt.status_code == 200
    assert receipt.json()["operation_receipt"]["status"] == "succeeded"


def test_refresh_commit_failure_rewrite_failure_is_retried_to_truthful_failed_state(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    prior_version_id = chapter["active_version_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    def _failing_commit(*args: object, **kwargs: object) -> object:
        raise RuntimeError("simulated _persist_packet_revision failure")

    monkeypatch.setattr(app_module, "_persist_packet_revision", _failing_commit)

    original_write_json = app_module._write_json
    failed_rewrite_failures = []

    def _fail_first_failed_receipt_write(path: object, data: object) -> object:
        if (
            isinstance(data, dict)
            and data.get("document_type") == "ai_operation_receipt"
            and data.get("status") == "failed"
            and not failed_rewrite_failures
        ):
            failed_rewrite_failures.append(str(path))
            raise OSError("simulated failure rewrite receipt write failure")
        return original_write_json(path, data)

    monkeypatch.setattr(app_module, "_write_json", _fail_first_failed_receipt_write)

    result = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "retry failed rewrite"},
    )
    assert result.status_code == 500
    assert failed_rewrite_failures

    chapter_after = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    assert chapter_after["active_version_id"] == prior_version_id

    run_id = f"RRUN-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}-{chapter_id}-001"
    receipt_id = f"OREC-{run_id}"
    block_id = f"PBLK-{run_id}-001"

    run = client.get(f"/api/planning-studio/refresh-runs/{run_id}", params=ws_params).json()
    assert run["status"] == "failed"

    receipt = json.loads(app_module._artifact_path(receipt_id).read_text(encoding="utf-8"))
    assert receipt["status"] == "failed"

    block = json.loads(app_module._artifact_path(block_id).read_text(encoding="utf-8"))
    assert block["commit_state"] == "commit_failed"

    assert all(
        version.get("provenance_block_id") != block_id
        for version in chapter_after["versions"]
        if version.get("version_id") == prior_version_id
    )


def test_refresh_finalization_retries_exhausted_surfaces_consistent_residual_truth(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    original_write_json = app_module._write_json
    committed_block_failures = []

    def _always_fail_committed_block_write(path: object, data: object) -> object:
        if (
            isinstance(data, dict)
            and data.get("document_type") == "manuscript_provenance_block"
            and data.get("commit_state") == "committed"
        ):
            committed_block_failures.append(str(path))
            raise OSError("simulated persistent committed block finalization failure")
        return original_write_json(path, data)

    monkeypatch.setattr(app_module, "_write_json", _always_fail_committed_block_write)

    result = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id, "note": "residual committed pending finalization"},
    )
    assert result.status_code == 500
    assert committed_block_failures

    chapter_after = next(
        ch
        for ch in client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
        if ch["chapter_id"] == chapter_id
    )
    latest = chapter_after["versions"][-1]
    assert latest["source"] == "ai_refresh"
    version_id = latest["version_id"]
    run_id = latest["composition_run_id"]

    refresh_run = client.get(f"/api/planning-studio/refresh-runs/{run_id}", params=ws_params)
    assert refresh_run.status_code == 200
    assert refresh_run.json()["status"] == "committed_pending_finalization"
    assert refresh_run.json()["status"] != "running"
    assert refresh_run.json()["status"] != "succeeded"

    chapter_refresh_run = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/refresh-run", params=ws_params
    )
    assert chapter_refresh_run.status_code == 200
    assert chapter_refresh_run.json()["status"] == "committed_pending_finalization"
    assert chapter_refresh_run.json()["run_id"] == run_id

    receipt = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/operation-receipt",
        params={**ws_params, "version_id": version_id},
    )
    assert receipt.status_code == 200
    assert receipt.json()["operation_receipt"]["status"] == "committed_pending_finalization"
    assert receipt.json()["operation_receipt"]["status"] != "running"
    assert receipt.json()["operation_receipt"]["status"] != "succeeded"

    summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params={**ws_params, "version_id": version_id},
    )
    assert summary.status_code == 200
    assert summary.json()["provenance_block_id"] == latest["provenance_block_id"]
    assert summary.json()["authorship_mix"]["ai_generated"] == 1.0

    records = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params={**ws_params, "version_id": version_id},
    )
    assert records.status_code == 200
    assert records.json()["provenance_records"]
    assert records.json()["provenance_records"][-1]["block_id"] == latest["provenance_block_id"]
    assert (
        records.json()["provenance_records"][-1]["commit_state"]
        == "committed_pending_finalization"
    )


def test_stale_state_persists_after_downstream_driving_upstream_change(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]
    chapter_id = chapter["chapter_id"]
    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    assert compose.json()["status"] == "succeeded"

    baseline_stale = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/stale-state",
        params=ws_params,
    ).json()
    assert baseline_stale["state"] == "fresh"
    assert baseline_stale["changes"] == []

    original_context = app_module._project_governing_context

    def changed_context(project_id: str):
        context = original_context(project_id)
        context["governed_revision"] = "SPEC-CHANGED-001"
        context["predraft_refs"] = dict(context["predraft_refs"])
        structure = dict(context["predraft_refs"]["structure_model"])
        structure["revision_id"] = "STRUCT-CHANGED-001"
        context["predraft_refs"]["structure_model"] = structure
        return context

    monkeypatch.setattr(app_module, "_project_governing_context", changed_context)
    planning = client.get("/api/workstation/planning-grid", params=ws_params).json()
    row_id = planning["rows"][0]["id"]
    sync_resp = client.patch(
        f"/api/workstation/planning-grid/{row_id}",
        params=ws_params,
        json={"notes": "Trigger upstream sync"},
    )
    assert sync_resp.status_code == 200

    stale_state = client.get(
        f"/api/planning-studio/chapters/{chapter_id}/stale-state",
        params=ws_params,
    )
    assert stale_state.status_code == 200
    stale_body = stale_state.json()
    assert stale_body["state"] in {"stale", "conflicting"}
    assert stale_body["changes"]

    packet = client.get(
        f"/api/workstation/chapter-packets/{chapter['packet_id']}",
        params=ws_params,
    ).json()["packet"]
    assert packet["chapter_freshness_state"] == stale_body["state"]
    active = next(
        v
        for v in packet["chapter_draft_versions"]
        if v["version_id"] == packet["active_chapter_draft_version_id"]
    )
    assert active["freshness_state"] == stale_body["state"]


def test_stale_queue_lists_only_impacted_ai_composed_chapters(tmp_path: Path, monkeypatch):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200

    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    chapters = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    composed_chapter = chapters[0]
    untouched_chapter = chapters[1]

    assert (
        client.post(
            "/api/planning-studio/compose-chapter",
            params=ws_params,
            json={"chapter_id": composed_chapter["chapter_id"]},
        ).status_code
        == 200
    )

    original_context = app_module._project_governing_context

    def advisory_context(project_id: str):
        context = original_context(project_id)
        controls = dict(context["runtime_controls"])
        selected = dict(controls.get("selected_packs") or {})
        selected["voice_pack_id"] = "VP-CHANGED-001"
        controls["selected_packs"] = selected
        context["runtime_controls"] = controls
        return context

    monkeypatch.setattr(app_module, "_project_governing_context", advisory_context)
    queue = client.get("/api/planning-studio/stale-queue", params=ws_params)
    assert queue.status_code == 200
    body = queue.json()
    assert body["count"] == 1
    assert body["chapters"][0]["chapter_id"] == composed_chapter["chapter_id"]
    assert body["chapters"][0]["state"] == "impacted"
    assert body["chapters"][0]["changes"]
    assert all(
        chapter["chapter_id"] != untouched_chapter["chapter_id"] for chapter in body["chapters"]
    )


def test_manual_chapter_edits_do_not_enter_system_stale_queue(tmp_path: Path):
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200
    chapter = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]

    save = client.patch(
        f"/api/writing-studio/chapters/{chapter['chapter_id']}",
        params=ws_params,
        json={"prose": "<p>Manual draft text.</p>", "note": "Manual write"},
    )
    assert save.status_code == 200
    queue = client.get("/api/planning-studio/stale-queue", params=ws_params)
    assert queue.status_code == 200
    assert queue.json()["count"] == 0

def test_writing_studio_provenance_summary_manual_version(tmp_path: Path):
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    chapters = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    chapter_id = chapters[0]["chapter_id"]
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": "<p>Manual provenance summary text.</p>"},
        ).status_code
        == 200
    )

    summary_resp = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params=ws_params,
    )
    assert summary_resp.status_code == 200
    summary = summary_resp.json()
    assert summary["version_source"] == "manual_authoring"
    assert summary["authorship_mix"] == {"ai_generated": 0, "human_authored": 1, "unknown": 0}
    assert summary["operation_receipt_id"] is None
    assert summary["provenance_granularity"] == "chapter"
    records_resp = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params=ws_params,
    )
    assert records_resp.status_code == 200
    records = records_resp.json()["provenance_records"]
    assert len(records) == 1
    assert records[0]["document_type"] == "manuscript_provenance_record_view"
    assert records[0]["authorship_type"] == "human_authored"


def test_writing_studio_provenance_summary_ai_composition_version(tmp_path: Path, monkeypatch):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200
    composed = compose.json()
    assert composed["status"] == "succeeded"

    summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params=ws_params,
        # active version is composition version
    ).json()
    assert summary["version_source"] == "ai_composition"
    assert summary["authorship_mix"] == {"ai_generated": 1, "human_authored": 0, "unknown": 0}
    assert summary["operation_family"] == "chapter_composition"
    assert summary["composition_run_id"] == composed["run_id"]
    assert summary["composition_snapshot_id"] == composed["snapshot_id"]
    assert summary["operation_receipt_id"] == composed["operation_receipt_id"]


def test_writing_studio_provenance_summary_ai_refresh_when_records_exist(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    original_persist = app_module._persist_packet_revision
    refresh_run_id = "CRUN-ARCHIVE-SIEGE-DEMO-CH-ARCHIVE-003-REFRESH-001"
    refresh_snapshot_id = "CSNAP-ARCHIVE-SIEGE-DEMO-CH-ARCHIVE-003-REFRESH-001"
    refresh_receipt_id = "OREC-CRUN-ARCHIVE-SIEGE-DEMO-CH-ARCHIVE-003-REFRESH-001"
    refresh_block_id = "PBLK-CRUN-ARCHIVE-SIEGE-DEMO-CH-ARCHIVE-003-REFRESH-001-001"

    def persist_with_refresh_linkage(*args, **kwargs):
        if kwargs.get("chapter_draft_version_source") == "ai_refresh":
            kwargs["composition_metadata"] = {
                "composition_run_id": refresh_run_id,
                "composition_snapshot_id": refresh_snapshot_id,
                "operation_receipt_id": refresh_receipt_id,
                "provenance_block_id": refresh_block_id,
            }
            kwargs["force_new_version"] = True
        return original_persist(*args, **kwargs)

    monkeypatch.setattr(app_module, "_persist_packet_revision", persist_with_refresh_linkage)
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    regenerated = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/regenerate",
        params=ws_params,
    )
    assert regenerated.status_code == 200
    refreshed_packet = regenerated.json()["packet"]
    refreshed_version = refreshed_packet["chapter_draft_versions"][-1]
    assert refreshed_version["source"] == "ai_refresh"

    app_module._write_json(
        app_module._artifact_path(refresh_receipt_id),
        {
            "document_type": "ai_operation_receipt",
            "receipt_id": refresh_receipt_id,
            "operation_family": "chapter_refresh",
            "run_id": refresh_run_id,
            "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID,
            "chapter_id": refreshed_packet["chapter_id"],
            "version_id": refreshed_version["version_id"],
            "initiating_writer": "planning-studio",
            "initiated_at": refreshed_version["created_at"],
            "completed_at": refreshed_version["created_at"],
            "status": "succeeded",
            "model_provider": "local",
            "model_name": "chapter-factory-refresh",
            "prompt_version_id": "v1.0",
            "pack_references": {},
            "error": None,
        },
    )
    app_module._write_json(
        app_module._artifact_path(refresh_block_id),
        {
            "document_type": "manuscript_provenance_block",
            "block_id": refresh_block_id,
            "version_id": refreshed_version["version_id"],
            "chapter_id": refreshed_packet["chapter_id"],
            "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID,
            "authorship_type": "ai_generated",
            "granularity": "chapter",
            "operation_receipt_id": refresh_receipt_id,
            "composition_run_id": refresh_run_id,
            "composition_snapshot_id": refresh_snapshot_id,
            "pack_references": {},
            "created_at": refreshed_version["created_at"],
        },
    )

    summary = client.get(
        f"/api/writing-studio/chapters/{refreshed_packet['chapter_id']}/provenance-summary",
        params=ws_params,
    ).json()
    assert summary["version_source"] == "ai_refresh"
    assert summary["operation_family"] == "chapter_refresh"
    assert summary["composition_run_id"] == refresh_run_id
    assert summary["operation_receipt_id"] == refresh_receipt_id


def test_writing_studio_provenance_records_return_all_stored_blocks_for_version(
    tmp_path: Path, monkeypatch
):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )
    composed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()
    assert composed["status"] == "succeeded"

    second_block_id = f"PBLK-{composed['run_id']}-B002"
    app_module._write_json(
        app_module._artifact_path(second_block_id),
        {
            "document_type": "manuscript_provenance_block",
            "block_id": second_block_id,
            "version_id": composed["version_id"],
            "chapter_id": chapter_id,
            "project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID,
            "authorship_type": "human_authored",
            "granularity": "block",
            "operation_receipt_id": composed["operation_receipt_id"],
            "composition_run_id": composed["run_id"],
            "composition_snapshot_id": composed["snapshot_id"],
            "pack_references": {},
            "created_at": datetime.now(tz=UTC).isoformat(),
        },
    )

    records_resp = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params={**ws_params, "version_id": composed["version_id"]},
    )
    assert records_resp.status_code == 200
    records = records_resp.json()["provenance_records"]
    assert len(records) == 2
    block_ids = {record["block_id"] for record in records}
    assert composed["operation_receipt_id"].replace("OREC-", "PBLK-") + "-001" in block_ids
    assert second_block_id in block_ids

    summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params={**ws_params, "version_id": composed["version_id"]},
    ).json()
    assert summary["provenance_granularity"] == "mixed"
    assert summary["authorship_mix"] == {"ai_generated": 1, "human_authored": 1, "unknown": 0}


def test_writing_studio_operation_receipt_detail_for_selected_version(tmp_path: Path, monkeypatch):
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    composed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()
    receipt_resp = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/operation-receipt",
        params={**ws_params, "version_id": composed["version_id"]},
    )
    assert receipt_resp.status_code == 200
    receipt_body = receipt_resp.json()
    assert receipt_body["selected_version_id"] == composed["version_id"]
    assert receipt_body["operation_receipt"] is not None
    assert receipt_body["operation_receipt"]["receipt_id"] == composed["operation_receipt_id"]


def test_writing_studio_provenance_endpoints_do_not_regress_chapter_reads(tmp_path: Path):
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    chapters_before = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters_before.status_code == 200
    first = chapters_before.json()["chapters"][0]
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{first['chapter_id']}",
            params=ws_params,
            json={"prose": "<p>Baseline manual chapter text for read non-regression.</p>"},
        ).status_code
        == 200
    )

    summary = client.get(
        f"/api/writing-studio/chapters/{first['chapter_id']}/provenance-summary",
        params=ws_params,
    )
    records = client.get(
        f"/api/writing-studio/chapters/{first['chapter_id']}/provenance-records",
        params=ws_params,
    )
    receipt = client.get(
        f"/api/writing-studio/chapters/{first['chapter_id']}/operation-receipt",
        params=ws_params,
    )
    assert summary.status_code == 200
    assert records.status_code == 200
    assert receipt.status_code == 200

    chapters_after = client.get("/api/writing-studio/chapters", params=ws_params)
    assert chapters_after.status_code == 200
    assert len(chapters_after.json()["chapters"]) == len(chapters_before.json()["chapters"])
    assert chapters_after.json()["chapters"][0]["chapter_id"] == first["chapter_id"]


# ---------------------------------------------------------------------------
# New tests required by PR feedback: truthful provenance derivation for
# ai_composition / ai_refresh / revert / manual_authoring when no stored
# provenance blocks exist, plus consistency between summary and records.
# ---------------------------------------------------------------------------


def test_writing_studio_provenance_records_ai_composition_no_stored_block_is_truthful(
    tmp_path: Path, monkeypatch
):
    """provenance-records and provenance-summary agree on ai_generated for an
    ai_composition version when no stored provenance block can be read."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    composed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()
    assert composed["status"] == "succeeded"
    version_id = composed["version_id"]

    # Delete / corrupt the stored provenance block so there are no readable blocks.
    block_path = app_module._artifact_path(
        app_module._provenance_block_id(composed["run_id"])
    )
    if block_path.exists():
        block_path.unlink()

    summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params={**ws_params, "version_id": version_id},
    ).json()
    records_resp = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params={**ws_params, "version_id": version_id},
    ).json()

    # Summary must report ai_generated, not human_authored.
    assert summary["version_source"] == "ai_composition"
    assert summary["authorship_mix"] == {"ai_generated": 1, "human_authored": 0, "unknown": 0}

    # Records endpoint must agree — derived record must be ai_generated.
    assert len(records_resp["provenance_records"]) == 1
    derived = records_resp["provenance_records"][0]
    assert derived["document_type"] == "manuscript_provenance_record_view"
    assert derived["authorship_type"] == "ai_generated"
    assert derived.get("derived") is True

    # Summary and records must agree on authorship.
    assert summary["authorship_mix"]["ai_generated"] == 1
    assert derived["authorship_type"] == "ai_generated"


def test_writing_studio_provenance_records_ai_refresh_no_stored_block_is_truthful(
    tmp_path: Path, monkeypatch
):
    """provenance-records and provenance-summary agree on ai_generated for an
    ai_refresh version when no stored provenance block can be read."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    original_persist = app_module._persist_packet_revision
    refresh_run_id = "CRUN-ARCHIVE-SIEGE-DEMO-CH-ARCHIVE-003-REFRESH-002"

    def persist_with_refresh_linkage_no_block(*args, **kwargs):
        if kwargs.get("chapter_draft_version_source") == "ai_refresh":
            kwargs["composition_metadata"] = {
                "composition_run_id": refresh_run_id,
                "composition_snapshot_id": "CSNAP-REFRESH-002",
                "operation_receipt_id": f"OREC-{refresh_run_id}",
                # Deliberately omit provenance_block_id to simulate missing block.
            }
            kwargs["force_new_version"] = True
        return original_persist(*args, **kwargs)

    monkeypatch.setattr(app_module, "_persist_packet_revision", persist_with_refresh_linkage_no_block)
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    regenerated = client.post(
        "/api/workstation/chapter-packets/CHPK-ARCHIVE-003/regenerate",
        params=ws_params,
    )
    assert regenerated.status_code == 200
    refreshed_packet = regenerated.json()["packet"]
    refreshed_version = refreshed_packet["chapter_draft_versions"][-1]
    assert refreshed_version["source"] == "ai_refresh"
    version_id = refreshed_version["version_id"]

    summary = client.get(
        f"/api/writing-studio/chapters/{refreshed_packet['chapter_id']}/provenance-summary",
        params={**ws_params, "version_id": version_id},
    ).json()
    records_resp = client.get(
        f"/api/writing-studio/chapters/{refreshed_packet['chapter_id']}/provenance-records",
        params={**ws_params, "version_id": version_id},
    ).json()

    # Summary must report ai_generated.
    assert summary["version_source"] == "ai_refresh"
    assert summary["authorship_mix"] == {"ai_generated": 1, "human_authored": 0, "unknown": 0}

    # Records must agree — derived record is ai_generated.
    assert len(records_resp["provenance_records"]) == 1
    derived = records_resp["provenance_records"][0]
    assert derived["authorship_type"] == "ai_generated"
    assert derived.get("derived") is True

    # Endpoints must agree.
    assert summary["authorship_mix"]["ai_generated"] == 1


def test_writing_studio_provenance_revert_to_ai_version_not_reported_as_human(
    tmp_path: Path, monkeypatch
):
    """A revert that restores a previously AI-composed version must not be
    reported as human_authored; it must inherit the AI authorship from the
    reverted-to version's lineage."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]
    monkeypatch.setattr(
        app_module, "_require_chapter_factory_upstream_gates", lambda *a, **kw: None
    )

    # Step 1: Compose an AI version.
    composed = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    ).json()
    assert composed["status"] == "succeeded"
    ai_version_id = composed["version_id"]

    # Step 2: Do a manual edit so the AI version is no longer active.
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": "<p>Manual overwrite after AI composition.</p>"},
        ).status_code
        == 200
    )

    # Step 3: Revert back to the AI version.
    assert (
        client.post(
            f"/api/writing-studio/chapters/{chapter_id}/revert",
            params=ws_params,
            json={"version_id": ai_version_id},
        ).status_code
        == 200
    )

    # The active version is now the revert version.
    chapters = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    chapter = next(c for c in chapters if c["chapter_id"] == chapter_id)
    revert_version_id = chapter["active_version_id"]
    revert_version = next(
        v for v in chapter["versions"] if v["version_id"] == revert_version_id
    )
    assert revert_version["source"] == "revert"
    assert revert_version["reverted_to_version_id"] == ai_version_id

    # provenance-summary must NOT report human_authored; must report unknown or ai_generated.
    summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params=ws_params,
    ).json()
    assert summary["version_source"] == "revert"
    # The revert restored an ai_composition version — authorship must inherit AI.
    assert summary["authorship_mix"]["human_authored"] == 0
    assert summary["authorship_mix"]["ai_generated"] == 1

    # provenance-records must agree with summary.
    records_resp = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params=ws_params,
    ).json()
    derived = records_resp["provenance_records"][0]
    assert derived["authorship_type"] != "human_authored"
    assert derived["authorship_type"] == "ai_generated"

    # Endpoints must agree with each other.
    summary_ai = summary["authorship_mix"]["ai_generated"]
    record_ai = 1 if derived["authorship_type"] == "ai_generated" else 0
    assert summary_ai == record_ai


def test_writing_studio_provenance_revert_unresolvable_target_returns_unknown(
    tmp_path: Path, monkeypatch
):
    """A revert where the reverted-to version cannot be resolved must return
    unknown authorship (fail open) rather than falsely asserting human_authored."""
    import novelwriter.web.app as app_module

    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )
    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0][
        "chapter_id"
    ]

    # Create a manual version V1 to revert TO later.
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": "<p>Manual version that will be reverted to.</p>"},
        ).status_code
        == 200
    )
    chapters = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    chapter = next(c for c in chapters if c["chapter_id"] == chapter_id)
    target_version_id = chapter["active_version_id"]

    # Create a second manual version V2 with different content so V1 != active.
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": "<p>Second manual version — different content.</p>"},
        ).status_code
        == 200
    )

    # Now revert to V1; this creates a new revert version V3 with different content.
    assert (
        client.post(
            f"/api/writing-studio/chapters/{chapter_id}/revert",
            params=ws_params,
            json={"version_id": target_version_id},
        ).status_code
        == 200
    )

    # Confirm a revert version was created.
    packet = app_module._find_packet_for_chapter(ARCHIVE_SIEGE_DEMO_PROJECT_ID, chapter_id)
    revert_version_id = packet.get("active_chapter_draft_version_id")
    versions = list(packet.get("chapter_draft_versions") or [])
    revert_version = next((v for v in versions if v.get("version_id") == revert_version_id), None)
    assert revert_version is not None
    assert revert_version["source"] == "revert"
    assert revert_version.get("reverted_to_version_id") == target_version_id

    # Corrupt the reverted_to_version_id so the lineage cannot be resolved.
    for v in versions:
        if v.get("version_id") == revert_version_id:
            v["reverted_to_version_id"] = "CDV-NONEXISTENT-999"
            break
    packet["chapter_draft_versions"] = versions
    app_module._write_json(
        app_module._artifact_path(packet["revision_id"]),
        packet,
    )

    summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params=ws_params,
    ).json()
    records_resp = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params=ws_params,
    ).json()

    # Must fail open: unknown, not human_authored.
    assert summary["authorship_mix"]["human_authored"] == 0
    assert summary["authorship_mix"]["unknown"] == 1

    derived = records_resp["provenance_records"][0]
    assert derived["authorship_type"] == "unknown"

    # Both endpoints must agree.
    assert summary["authorship_mix"]["unknown"] == 1
    assert derived["authorship_type"] == "unknown"


def test_writing_studio_provenance_manual_authoring_no_stored_block_returns_human_authored(
    tmp_path: Path,
):
    """A manual_authoring version with no stored provenance block must still
    return truthful human_authored derived fallback — not unknown."""
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert (
        client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code
        == 200
    )

    chapters = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"]
    chapter_id = chapters[0]["chapter_id"]
    assert (
        client.patch(
            f"/api/writing-studio/chapters/{chapter_id}",
            params=ws_params,
            json={"prose": "<p>Human-authored manual text.</p>"},
        ).status_code
        == 200
    )

    summary = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-summary",
        params=ws_params,
    ).json()
    records_resp = client.get(
        f"/api/writing-studio/chapters/{chapter_id}/provenance-records",
        params=ws_params,
    ).json()

    # Summary must be human_authored.
    assert summary["version_source"] == "manual_authoring"
    assert summary["authorship_mix"] == {"ai_generated": 0, "human_authored": 1, "unknown": 0}

    # Records must agree.
    assert len(records_resp["provenance_records"]) == 1
    derived = records_resp["provenance_records"][0]
    assert derived["authorship_type"] == "human_authored"
    assert derived.get("derived") is True

    # Endpoints must be consistent.
    assert summary["authorship_mix"]["human_authored"] == 1
    assert derived["authorship_type"] == "human_authored"


def test_full_refresh_behavior_non_regression_still_available_when_surgery_unsafe(
    tmp_path: Path, monkeypatch
):
    client = _build_client(tmp_path)
    assert client.post("/api/demo/seed").status_code == 200
    ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    assert client.post("/api/workstation/chapter-packets/bootstrap", params=ws_params).status_code == 200
    monkeypatch.setattr(web_app_module, "_require_chapter_factory_upstream_gates", lambda *_a, **_k: None)

    chapter_id = client.get("/api/writing-studio/chapters", params=ws_params).json()["chapters"][0]["chapter_id"]
    compose = client.post(
        "/api/planning-studio/compose-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert compose.status_code == 200

    original_context = web_app_module._project_governing_context

    def blocking_context(project_id: str):
        context = original_context(project_id)
        context["governed_revision"] = "SPEC-UNSAFE-BLOCKING-001"
        return context

    monkeypatch.setattr(web_app_module, "_project_governing_context", blocking_context)
    planning_grid = client.get("/api/workstation/planning-grid", params=ws_params).json()
    row_id = planning_grid["rows"][0]["id"]
    assert client.patch(
        f"/api/workstation/planning-grid/{row_id}",
        params=ws_params,
        json={"notes": "trigger blocking stale"},
    ).status_code == 200

    surgical = client.post(
        f"/api/planning-studio/chapters/{chapter_id}/flow-through-propagation",
        params=ws_params,
        json={"note": "should fallback"},
    )
    assert surgical.status_code == 409

    refresh = client.post(
        "/api/planning-studio/refresh-chapter",
        params=ws_params,
        json={"chapter_id": chapter_id},
    )
    assert refresh.status_code == 200
    assert refresh.json()["status"] in {"succeeded", "committed_pending_finalization"}
