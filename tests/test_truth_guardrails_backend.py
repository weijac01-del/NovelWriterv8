"""Backend truth guardrails — anti-fake-state contract tests.

Invariant owned: backend truth never mutates or invents state on read,
and route authority beats fallback heuristics.

Must NOT test: full happy-path workflow progression, editor rendering,
or export payload detail formatting.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from novelwriter.web import app as web_app_module
from novelwriter.web.archive_siege_seed import ARCHIVE_SIEGE_DEMO_PROJECT_ID

EXAMPLE_DIR = (
    Path(__file__).resolve().parents[1]
    / "pipeline"
    / "03_PIPELINE"
    / "schemas"
    / "examples"
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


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


def _save_project_record(tmp_path: Path, record: dict) -> None:
    checkpoint_dir = tmp_path / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    path = checkpoint_dir / f"project-record-{record['project_id']}.json"
    path.write_text(json.dumps(record), encoding="utf-8")


# ---------------------------------------------------------------------------
# Seed / Demo Isolation
# ---------------------------------------------------------------------------


def test_projects_list_does_not_auto_seed_demo_records(tmp_path: Path):
    """GET /api/projects must never auto-seed the demo project."""
    client = _build_client(tmp_path)
    resp = client.get("/api/projects")
    assert resp.status_code == 200
    project_ids = [p["project_id"] for p in resp.json()["projects"]]
    assert ARCHIVE_SIEGE_DEMO_PROJECT_ID not in project_ids


def test_demo_artifacts_return_404_before_explicit_seed(tmp_path: Path):
    """Demo artifact IDs must return 404 before POST /api/demo/seed is called.

    This is the core silent-substitution guardrail: demo in-memory payloads
    must never be silently returned as authoritative artifact truth before
    the demo has been explicitly bootstrapped.
    """
    client = _build_client(tmp_path)
    for artifact_id in ["SPEC-000001", "STRUCT-000001", "SCENES-000001"]:
        resp = client.get(f"/api/artifacts/{artifact_id}")
        assert resp.status_code == 404, (
            f"Demo artifact {artifact_id} must return 404 before seeding, "
            f"got {resp.status_code}"
        )


def test_demo_run_does_not_appear_in_runs_list_before_seed(tmp_path: Path):
    """GET /api/runs must not surface the demo run before POST /api/demo/seed."""
    client = _build_client(tmp_path)
    resp = client.get("/api/runs")
    assert resp.status_code == 200
    run_ids = [r["checkpoint_id"] for r in resp.json()["runs"]]
    assert "GPRUN-ARCHIVE-SIEGE" not in run_ids, (
        "Demo run must not appear in runs list before explicit seeding"
    )


def test_project_load_missing_returns_404_without_creating_state(tmp_path: Path):
    """GET /api/projects/{id} for a missing project returns 404 and creates
    no state on disk."""
    client = _build_client(tmp_path)
    resp = client.get(f"/api/projects/{ARCHIVE_SIEGE_DEMO_PROJECT_ID}")
    assert resp.status_code == 404
    # No state file should exist for this project.
    state_file = (
        web_app_module.CHECKPOINT_DIR
        / f"project-record-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}.json"
    )
    assert not state_file.exists()


def test_workstation_surface_missing_project_returns_typed_missing_project_error(tmp_path: Path):
    """Project-scoped workstation reads must fail as missing_project for unknown IDs."""
    client = _build_client(tmp_path)
    resp = client.get("/api/workstation/planning-grid", params={"project_id": "PROJ-404"})
    assert resp.status_code == 404
    body = resp.json()
    assert body["error_code"] == "missing_project"
    assert body["endpoint"] == "/api/workstation/planning-grid"
    assert body["method"] == "GET"


# ---------------------------------------------------------------------------
# Read/Write Purity — Artifact GETs
# ---------------------------------------------------------------------------


def test_artifact_detail_get_does_not_create_files_for_demo_artifacts(tmp_path: Path):
    """GET /api/artifacts/{artifact_id} must not write demo artifacts to disk."""
    client = _build_client(tmp_path)

    artifact_dir = web_app_module.ARTIFACT_DIR
    files_before = set(artifact_dir.iterdir()) if artifact_dir.exists() else set()

    # Request a known demo artifact that does not exist on disk yet
    client.get(f"/api/artifacts/{ARCHIVE_SIEGE_DEMO_PROJECT_ID}-SPEC")
    # It's okay if this returns 404 — the point is it must NOT create files
    files_after = set(artifact_dir.iterdir()) if artifact_dir.exists() else set()
    created = files_after - files_before

    assert not created, (
        f"GET artifact created files on disk: {[p.name for p in created]}"
    )


def test_artifact_detail_get_requires_explicit_demo_seed_before_returning_demo_spec(tmp_path: Path):
    """GET /api/artifacts/SPEC-000001 must return 404 before demo seeding.

    Demo artifacts must not be served from in-memory fallbacks in unseeded state.
    After explicit POST /api/demo/seed, the spec is available on disk and can be read.
    """
    client = _build_client(tmp_path)

    artifact_dir = web_app_module.ARTIFACT_DIR
    spec_path = artifact_dir / "SPEC-000001.json"
    assert not spec_path.exists(), "Precondition: spec file should not exist yet"

    # Before seeding: demo artifacts must not be served (no silent substitution)
    resp_before = client.get("/api/artifacts/SPEC-000001")
    assert resp_before.status_code == 404, (
        "Demo spec must return 404 before explicit seeding — not silently served from memory"
    )
    assert not spec_path.exists(), "No file must be created on a 404 response"

    # After explicit seeding via POST /api/demo/seed:
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    resp_after = client.get("/api/artifacts/SPEC-000001")
    assert resp_after.status_code == 200
    body = resp_after.json()
    assert body["artifact_id"] == "SPEC-000001"
    assert body["type"] == "novel_spec"


def test_artifact_history_get_does_not_create_files(tmp_path: Path):
    """GET /api/artifacts/{id}/history must not write to disk."""
    client = _build_client(tmp_path)

    # Seed demo first so the artifact is accessible
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    artifact_dir = web_app_module.ARTIFACT_DIR
    files_before = set(artifact_dir.iterdir()) if artifact_dir.exists() else set()

    resp = client.get("/api/artifacts/SPEC-000001/history")
    assert resp.status_code == 200

    files_after = set(artifact_dir.iterdir()) if artifact_dir.exists() else set()
    created = files_after - files_before
    assert not created, (
        f"GET artifact history created files: {[p.name for p in created]}"
    )


def test_artifact_diff_get_does_not_create_files(tmp_path: Path):
    """GET /api/artifacts/{id}/diff/{other} must not write to disk."""
    client = _build_client(tmp_path)

    # Seed demo first so the artifact is accessible
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    artifact_dir = web_app_module.ARTIFACT_DIR
    files_before = set(artifact_dir.iterdir()) if artifact_dir.exists() else set()

    resp = client.get("/api/artifacts/SPEC-000001/diff/SPEC-000001")
    assert resp.status_code == 200

    files_after = set(artifact_dir.iterdir()) if artifact_dir.exists() else set()
    created = files_after - files_before
    assert not created, (
        f"GET artifact diff created files: {[p.name for p in created]}"
    )


# ---------------------------------------------------------------------------
# Read/Write Purity — Workstation
# ---------------------------------------------------------------------------


def test_workstation_project_graph_get_does_not_create_state(tmp_path: Path):
    """GET workstation project-graph must not write any state to disk."""
    client = _build_client(tmp_path)

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    state_file = (
        web_app_module.CHECKPOINT_DIR
        / f"workstation-state-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}.json"
    )

    # Manually create minimal state so the GET succeeds without needing seed
    state = web_app_module._default_workstation_state(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
    state["revision"] = 7
    state.pop("binder_order", None)
    state.pop("binder_titles", None)
    state.pop("checkpoint_reviews", None)
    state.pop("chapter_packet_current_ids", None)
    state_file.write_text(json.dumps(state), encoding="utf-8")
    before = state_file.read_text(encoding="utf-8")

    graph = client.get("/api/workstation/project-graph", params=_ws_params)
    assert graph.status_code == 200
    body = graph.json()
    assert body["chapter_packets"] == []

    # GUARDRAIL: State file unchanged after read
    assert state_file.read_text(encoding="utf-8") == before
    # GUARDRAIL: No artifacts auto-created
    assert not any(web_app_module.ARTIFACT_DIR.glob("CHPK-ARCHIVE-*.json"))


def test_chapter_packets_list_get_returns_unbootstrapped_state_without_creating_packets(
    tmp_path: Path,
):
    """GET chapter-packets for an un-bootstrapped project returns empty
    without creating state files or artifacts."""
    client = _build_client(tmp_path)

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    state_file = (
        web_app_module.CHECKPOINT_DIR
        / f"workstation-state-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}.json"
    )

    packets = client.get("/api/workstation/chapter-packets", params=_ws_params)
    assert packets.status_code == 200
    body = packets.json()
    assert body["packets"] == []
    assert "Chapter packets have not been bootstrapped yet." in body["release_state"]["blockers"]

    # GUARDRAIL: No implicit state creation
    assert not state_file.exists()
    assert not any(web_app_module.ARTIFACT_DIR.glob("CHPK-ARCHIVE-*.json"))


# ---------------------------------------------------------------------------
# Read/Write Purity — Runtime Controls
# ---------------------------------------------------------------------------


def test_runtime_controls_catalog_get_does_not_materialize_default_frameworks_for_real_projects(
    tmp_path: Path,
):
    """GET runtime-controls/catalog for a real (non-demo) project returns
    empty catalog without materializing any default frameworks."""
    client = _build_client(tmp_path)

    # Create a non-demo project
    created = client.post(
        "/api/projects",
        json={"title": "Real RC Project", "workflow_mode": "hybrid"},
    )
    assert created.status_code == 200
    project_id = created.json()["project_id"]
    assert project_id != ARCHIVE_SIEGE_DEMO_PROJECT_ID

    catalog = client.get(
        "/api/workstation/runtime-controls/catalog",
        params={"project_id": project_id},
    )
    assert catalog.status_code == 200
    catalog_body = catalog.json()
    # Real project with no spec has no framework
    assert catalog_body["spec_id"] is None
    assert catalog_body["framework_registry"] == []
    assert catalog_body["controls"] == []


# ---------------------------------------------------------------------------
# Read/Write Purity — Child Documents
# ---------------------------------------------------------------------------


def test_child_documents_list_get_does_not_create_child_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    """GET /api/child-documents/{project_id} returns empty list and does not
    create the child_documents.json store file or the project state directory.
    """
    from fastapi import FastAPI

    from novelwriter.child_documents_api import child_documents_router

    app = FastAPI()
    monkeypatch.setattr(
        "novelwriter.child_documents_api._STATE_ROOT",
        tmp_path / "child_document_state",
    )
    app.include_router(child_documents_router)
    cd_client = TestClient(app)

    resp = cd_client.get("/api/child-documents/NO-SUCH-PROJECT")
    assert resp.status_code == 200
    body = resp.json()
    assert body["documents"] == []
    assert body["total"] == 0

    # GUARDRAIL: list-read did not create the store file
    store_file = tmp_path / "child_document_state" / "NO-SUCH-PROJECT" / "child_documents.json"
    assert not store_file.exists()

    # GUARDRAIL: list-read did not create the project state directory either
    project_dir = tmp_path / "child_document_state" / "NO-SUCH-PROJECT"
    assert not project_dir.exists()


def test_child_document_get_missing_returns_404_without_creating_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    """GET /api/child-documents/{project_id}/{doc_type} for a missing
    document returns 404 and does not create the child_documents.json store
    or the project state directory.
    """
    from fastapi import FastAPI

    from novelwriter.child_documents_api import child_documents_router

    app = FastAPI()
    monkeypatch.setattr(
        "novelwriter.child_documents_api._STATE_ROOT",
        tmp_path / "child_document_state",
    )
    app.include_router(child_documents_router)
    cd_client = TestClient(app)

    resp = cd_client.get("/api/child-documents/NO-SUCH-PROJECT/story_structure")
    assert resp.status_code == 404

    # GUARDRAIL: Reading did not create the store file
    store_file = tmp_path / "child_document_state" / "NO-SUCH-PROJECT" / "child_documents.json"
    assert not store_file.exists()

    # GUARDRAIL: Reading did not create the project state directory either
    project_dir = tmp_path / "child_document_state" / "NO-SUCH-PROJECT"
    assert not project_dir.exists()


def test_export_readiness_get_does_not_create_directories(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    """GET /api/child-documents/{project_id}/export-readiness is side-effect-free.

    The export-readiness endpoint additionally calls the governance engine
    via _get_or_create_engine.  Neither the child-document state directory
    nor the governance data directory should be created for a project that
    does not exist on disk.
    """
    from fastapi import FastAPI

    from novelwriter.child_documents_api import child_documents_router

    monkeypatch.setattr(
        "novelwriter.child_documents_api._STATE_ROOT",
        tmp_path / "child_document_state",
    )
    monkeypatch.setenv(
        "NOVELWRITER_GOVERNANCE_DATA_DIR",
        str(tmp_path / "governance_state"),
    )
    # Clear cached governance engine state so this test gets a fresh lookup
    # that honours the monkeypatched env var.
    import novelwriter.governance.api as _gov_api

    _gov_api._engines.pop("NO-SUCH-PROJECT", None)
    _gov_api._graphs.pop("NO-SUCH-PROJECT", None)
    _gov_api._adapters.pop("NO-SUCH-PROJECT", None)

    app = FastAPI()
    app.include_router(child_documents_router)
    cd_client = TestClient(app)

    resp = cd_client.get("/api/child-documents/NO-SUCH-PROJECT/export-readiness")
    assert resp.status_code == 200

    # GUARDRAIL: export-readiness read left the child-document storage root absent
    assert not (tmp_path / "child_document_state").exists()
    # GUARDRAIL: export-readiness read did not create the child-document project dir
    assert not (tmp_path / "child_document_state" / "NO-SUCH-PROJECT").exists()

    # GUARDRAIL: export-readiness read left the governance storage root absent
    assert not (tmp_path / "governance_state").exists()
    # GUARDRAIL: export-readiness read did not create the governance project dir
    assert not (tmp_path / "governance_state" / "NO-SUCH-PROJECT").exists()


# ---------------------------------------------------------------------------
# Route Authority — Child Documents
# ---------------------------------------------------------------------------


def test_child_document_migrate_uses_route_project_id_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    """migrate_blueprint uses the route project_id exclusively."""
    from fastapi import FastAPI

    from novelwriter.child_documents_api import child_documents_router
    from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

    app = FastAPI()
    monkeypatch.setattr(
        "novelwriter.child_documents_api._STATE_ROOT",
        tmp_path / "child_document_state",
    )
    app.include_router(child_documents_router)
    cd_client = TestClient(app)

    runner = GoldenPathRunner()
    inp = GoldenPathInput(
        title="Route Auth Test",
        seed_idea="A librarian who collects impossible books.",
    )
    prepared = runner.prepare_concepts(inp)
    concept_id = prepared.concept_candidates[0].concept.metadata.id
    spec_run = runner.build_spec(prepared, concept_id)
    spec_dict = spec_run.spec.model_dump(mode="json")

    resp = cd_client.post(
        "/api/child-documents/ROUTE-PROJ-MIGRATE/migrate",
        json={"blueprint": spec_dict},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["project_id"] == "ROUTE-PROJ-MIGRATE"


def test_register_child_governance_uses_route_project_id_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
):
    """register_child_governance uses the route project_id exclusively."""
    from fastapi import FastAPI

    from novelwriter.child_documents_api import child_documents_router
    from novelwriter.golden_path import GoldenPathInput, GoldenPathRunner

    app = FastAPI()
    monkeypatch.setattr(
        "novelwriter.child_documents_api._STATE_ROOT",
        tmp_path / "child_document_state",
    )
    monkeypatch.setenv("NOVELWRITER_GOVERNANCE_DATA_DIR", str(tmp_path))
    from novelwriter.governance.api import _adapters, _engines, _graphs

    _graphs.clear()
    _engines.clear()
    _adapters.clear()

    app.include_router(child_documents_router)
    cd_client = TestClient(app)

    # First migrate so there is a store to register against
    runner = GoldenPathRunner()
    inp = GoldenPathInput(
        title="Route Auth Test",
        seed_idea="A librarian who collects impossible books.",
    )
    prepared = runner.prepare_concepts(inp)
    concept_id = prepared.concept_candidates[0].concept.metadata.id
    spec_run = runner.build_spec(prepared, concept_id)
    spec_dict = spec_run.spec.model_dump(mode="json")

    cd_client.post(
        "/api/child-documents/ROUTE-PROJ-GOV/migrate",
        json={"blueprint": spec_dict},
    )

    resp = cd_client.post(
        "/api/child-documents/ROUTE-PROJ-GOV/register-governance",
        json={"blueprint_id": "SPEC-001"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["project_id"] == "ROUTE-PROJ-GOV"


# ---------------------------------------------------------------------------
# Neutral seed state
# ---------------------------------------------------------------------------


def test_new_chapter_packets_start_neutral_until_authoritative_actions(
    tmp_path: Path,
):
    """The demo project (once seeded) has no chapter packets until an explicit
    bootstrap action is taken.  The workstation graph surfaces a clear
    blocker message instead of auto-creating packets."""
    client = _build_client(tmp_path)

    # Seed the demo project so the workstation graph endpoint is reachable
    seed = client.post("/api/demo/seed")
    assert seed.status_code == 200
    project_id = seed.json()["project_id"]

    # Manually clear any pre-seeded chapter packets to test neutral state
    state_file = (
        web_app_module.CHECKPOINT_DIR
        / f"workstation-state-{project_id}.json"
    )
    if state_file.exists():
        state = json.loads(state_file.read_text(encoding="utf-8"))
        state.pop("chapter_packet_current_ids", None)
        state_file.write_text(json.dumps(state), encoding="utf-8")

    # Remove any pre-existing chapter packet artifacts
    for p in web_app_module.ARTIFACT_DIR.glob("CHPK-*.json"):
        p.unlink()

    packets = client.get(
        "/api/workstation/chapter-packets", params={"project_id": project_id},
    )
    assert packets.status_code == 200
    body = packets.json()
    assert body["packets"] == []
    assert any(
        "not been bootstrapped" in b for b in body["release_state"]["blockers"]
    )


# ---------------------------------------------------------------------------
# Mock execution truth
# ---------------------------------------------------------------------------


def test_post_runs_labels_mock_execution_explicitly(tmp_path: Path):
    """POST /api/runs must explicitly label mock execution runs as development-only.

    The execution_notice must be clear that the run does not perform real AI generation.
    The is_mock_run flag must be present and True.
    """
    client = _build_client(tmp_path)

    resp = client.post("/api/runs", json={"pipeline": "chapter", "project_id": "TEST-PROJ"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["execution_mode"] == "mock_deterministic"
    assert body["is_mock_run"] is True
    assert "DEVELOPMENT ONLY" in body["execution_notice"]
    assert "mock" in body["execution_notice"].lower()
    assert "not perform real AI generation" in body["execution_notice"]
