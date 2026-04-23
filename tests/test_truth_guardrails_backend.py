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
from fastapi import HTTPException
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


def test_schema_examples_with_classification_declare_non_live_semantics() -> None:
    """Classified example JSON files must declare non-live semantics consistently."""
    classified_count = 0
    invalid: list[str] = []
    for path in sorted(EXAMPLE_DIR.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        classification = payload.get("_classification")
        if not isinstance(classification, dict):
            continue
        classified_count += 1
        if (
            classification.get("is_live_runtime_state") is not False
            or classification.get("scope") != "fixture_or_example_only"
            or classification.get("requires_explicit_demo_or_test_opt_in") is not True
        ):
            invalid.append(path.name)

    assert classified_count > 0, "Expected at least one classified schema example fixture."
    assert not invalid, f"Invalid non-live _classification in example files: {invalid}"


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


def test_artifact_detail_get_returns_demo_spec_without_writing(tmp_path: Path):
    """After explicit seeding, GET /api/artifacts/SPEC-000001 must read from
    the seeded file on disk and must not create any additional artifact files."""
    client = _build_client(tmp_path)

    # Seed must happen explicitly before the demo spec is accessible.
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    artifact_dir = web_app_module.ARTIFACT_DIR
    spec_path = artifact_dir / "SPEC-000001.json"
    assert spec_path.exists(), "Seeding must write SPEC-000001.json to disk"

    files_before = set(artifact_dir.iterdir())

    resp = client.get("/api/artifacts/SPEC-000001")
    assert resp.status_code == 200

    body = resp.json()
    assert body["artifact_id"] == "SPEC-000001"
    assert body["type"] == "novel_spec"
    # The read must not create any additional artifact files.
    files_after = set(artifact_dir.iterdir())
    assert files_after == files_before, (
        f"GET /api/artifacts/SPEC-000001 created new files: "
        f"{[p.name for p in files_after - files_before]}"
    )


def test_artifact_history_get_does_not_create_files(tmp_path: Path):
    """After explicit seeding, GET /api/artifacts/{id}/history must not write to disk."""
    client = _build_client(tmp_path)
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


def test_artifact_detail_rejects_classified_non_live_payload_without_opt_in(tmp_path: Path):
    """Ordinary artifact reads must 409 on classified non-live payloads."""
    client = _build_client(tmp_path)
    artifact_id = "ART-CLASSIFIED-0001"
    artifact_path = web_app_module.ARTIFACT_DIR / f"{artifact_id}.json"
    artifact_path.write_text(
        json.dumps(
            {
                "metadata": {"id": artifact_id, "type": "novel_spec"},
                "_classification": {
                    "is_live_runtime_state": False,
                    "scope": "fixture_or_example_only",
                    "requires_explicit_demo_or_test_opt_in": True,
                },
            }
        ),
        encoding="utf-8",
    )

    resp = client.get(f"/api/artifacts/{artifact_id}")
    assert resp.status_code == 409
    assert "requires explicit demo/test opt-in" in resp.json()["detail"]


def test_artifact_diff_get_does_not_create_files(tmp_path: Path):
    """After explicit seeding, GET /api/artifacts/{id}/diff/{other} must not write to disk."""
    client = _build_client(tmp_path)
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
    """After explicit seeding, GET workstation project-graph must be read-only.

    The graph endpoint must not write any new artifact files and must not
    modify the workstation state file written before the request.
    """
    client = _build_client(tmp_path)

    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    state_file = (
        web_app_module.CHECKPOINT_DIR
        / f"workstation-state-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}.json"
    )

    # Overwrite with a trimmed-down state (no chapter_packet_current_ids)
    # to validate the read-only contract on our written state.
    state = web_app_module._default_workstation_state(ARCHIVE_SIEGE_DEMO_PROJECT_ID)
    state["revision"] = 7
    state.pop("binder_order", None)
    state.pop("binder_titles", None)
    state.pop("checkpoint_reviews", None)
    state.pop("chapter_packet_current_ids", None)
    state_file.write_text(json.dumps(state), encoding="utf-8")
    before = state_file.read_text(encoding="utf-8")

    # Record all artifact files before the graph read.
    artifacts_before = set(web_app_module.ARTIFACT_DIR.glob("*.json"))

    graph = client.get("/api/workstation/project-graph", params=_ws_params)
    assert graph.status_code == 200

    # GUARDRAIL: State file must be unchanged after read.
    assert state_file.read_text(encoding="utf-8") == before, (
        "project-graph must not modify the workstation state file"
    )
    # GUARDRAIL: No new artifact files must be created by the read.
    artifacts_after = set(web_app_module.ARTIFACT_DIR.glob("*.json"))
    assert artifacts_after == artifacts_before, (
        f"project-graph created new artifact files: "
        f"{[p.name for p in artifacts_after - artifacts_before]}"
    )


def test_chapter_packets_list_get_returns_unbootstrapped_state_without_creating_packets(
    tmp_path: Path,
):
    """GET chapter-packets must fail honestly before explicit demo seeding."""
    client = _build_client(tmp_path)

    _ws_params = {"project_id": ARCHIVE_SIEGE_DEMO_PROJECT_ID}
    state_file = (
        web_app_module.CHECKPOINT_DIR
        / f"workstation-state-{ARCHIVE_SIEGE_DEMO_PROJECT_ID}.json"
    )

    packets = client.get("/api/workstation/chapter-packets", params=_ws_params)
    assert packets.status_code == 404

    # GUARDRAIL: No implicit state creation
    assert not state_file.exists()
    assert not any(web_app_module.ARTIFACT_DIR.glob("CHPK-ARCHIVE-*.json"))


def test_workflow_state_404_after_file_deletion(tmp_path: Path):
    """Seeded demo workflow-state reads must not reconstruct missing files in-memory."""
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    state_path = web_app_module.CHECKPOINT_DIR / "workflow-state-GPRUN-ARCHIVE-SIEGE.json"
    assert state_path.exists()
    state_path.unlink()

    resp = client.get("/api/golden-path/runs/GPRUN-ARCHIVE-SIEGE/workflow-state")
    assert resp.status_code == 404
    assert not state_path.exists()


def test_artifact_404_after_file_deletion(tmp_path: Path):
    """Seeded demo artifact reads must not reconstruct missing files in-memory."""
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    spec_path = web_app_module.ARTIFACT_DIR / "SPEC-000001.json"
    assert spec_path.exists()
    spec_path.unlink()

    resp = client.get("/api/artifacts/SPEC-000001")
    assert resp.status_code == 404
    assert not spec_path.exists()


def test_seeded_session_reads_honor_persisted_session_file(tmp_path: Path):
    """Ordinary demo session-backed reads must use the persisted seeded session file."""
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    session_path = (
        web_app_module.CHECKPOINT_DIR / "golden-path-session-GPRUN-ARCHIVE-SIEGE.json"
    )
    payload = json.loads(session_path.read_text(encoding="utf-8"))
    payload["project_title"] = "Edited Persisted Session Title"
    payload["status"] = "failed"
    session_path.write_text(json.dumps(payload), encoding="utf-8")

    session = web_app_module._archive_siege_session_state()
    assert session.project_title == "Edited Persisted Session Title"
    assert session.status == "failed"


def test_runs_list_excludes_classified_non_live_sessions_without_explicit_demo_opt_in(
    tmp_path: Path,
):
    """Non-demo run IDs must not load classified non-live session payloads."""
    client = _build_client(tmp_path)
    seed_resp = client.post("/api/demo/seed")
    assert seed_resp.status_code == 200

    archive_session_path = (
        web_app_module.CHECKPOINT_DIR / "golden-path-session-GPRUN-ARCHIVE-SIEGE.json"
    )
    archive_session = json.loads(archive_session_path.read_text(encoding="utf-8"))

    fake_run_id = "GPRUN-CLASSIFIED-FIXTURE"
    archive_session["run_id"] = fake_run_id
    archive_session["project_id"] = "PROJ-FIXTURE-ONLY"
    archive_session["_classification"] = {
        "is_live_runtime_state": False,
        "scope": "fixture_or_example_only",
        "requires_explicit_demo_or_test_opt_in": True,
    }
    (web_app_module.CHECKPOINT_DIR / f"golden-path-session-{fake_run_id}.json").write_text(
        json.dumps(archive_session),
        encoding="utf-8",
    )

    runs = client.get("/api/runs")
    assert runs.status_code == 200
    run_ids = {row["checkpoint_id"] for row in runs.json()["runs"]}
    assert fake_run_id not in run_ids


def test_project_record_list_and_load_skip_classified_non_live_payloads(tmp_path: Path):
    """Classified non-live project-record files must not be treated as live project truth."""
    client = _build_client(tmp_path)
    project_id = "PROJ-CLASSIFIED-RECORD"
    record_path = web_app_module.CHECKPOINT_DIR / f"project-record-{project_id}.json"
    record_path.write_text(
        json.dumps(
            {
                "project_id": project_id,
                "title": "Fixture-only Project",
                "_classification": {
                    "is_live_runtime_state": False,
                    "scope": "fixture_or_example_only",
                    "requires_explicit_demo_or_test_opt_in": True,
                },
            }
        ),
        encoding="utf-8",
    )

    listed = client.get("/api/projects")
    assert listed.status_code == 200
    listed_ids = {item["project_id"] for item in listed.json()["projects"]}
    assert project_id not in listed_ids

    loaded = client.get(f"/api/projects/{project_id}")
    assert loaded.status_code == 404


def test_workflow_state_endpoint_rejects_classified_non_live_state_without_opt_in(tmp_path: Path):
    """Non-demo run workflow-state reads must 409 on classified non-live payload files."""
    client = _build_client(tmp_path)
    created = client.post(
        "/api/golden-path/runs",
        json={
            "seed_idea": "A courier finds tomorrow's news in burned envelopes.",
            "title": "Classified Workflow State",
            "genre": "Speculative Thriller",
        },
    )
    assert created.status_code == 200
    run_id = created.json()["run_id"]

    workflow_path = web_app_module.CHECKPOINT_DIR / f"workflow-state-{run_id}.json"
    assert workflow_path.exists(), "create path must persist initial workflow-state authority"
    workflow = json.loads(workflow_path.read_text(encoding="utf-8"))
    assert workflow["status"] == "pending"
    assert workflow["semantic_stages"][0]["id"] == "concepting"
    assert workflow["semantic_stages"][0]["status"] == "completed"
    assert workflow["stage_completion"] == {"completed": 1, "total": 5}
    assert workflow["next_required_action"] == "Select a concept and greenlight it to continue."

    first_read = client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert first_read.status_code == 200
    first_payload = first_read.json()
    assert first_payload["status"] == "pending"
    assert first_payload["semantic_stages"][0]["status"] == "completed"
    assert first_payload["stage_completion"] == {"completed": 1, "total": 5}
    workflow["_classification"] = {
        "is_live_runtime_state": False,
        "scope": "fixture_or_example_only",
        "requires_explicit_demo_or_test_opt_in": True,
    }
    workflow_path.write_text(json.dumps(workflow), encoding="utf-8")

    resp = client.get(f"/api/golden-path/runs/{run_id}/workflow-state")
    assert resp.status_code == 409
    assert "requires explicit demo/test opt-in" in resp.json()["detail"]


def test_workstation_state_consumer_rejects_classified_non_live_payload(tmp_path: Path):
    """Workstation state consumer must 409 on classified non-live state."""
    _build_client(tmp_path)
    project_id = "PROJ-STATE-CLASSIFIED"
    state_path = web_app_module.CHECKPOINT_DIR / f"workstation-state-{project_id}.json"
    state_path.write_text(
        json.dumps(
            {
                "project_id": project_id,
                "revision": 1,
                "_classification": {
                    "is_live_runtime_state": False,
                    "scope": "fixture_or_example_only",
                    "requires_explicit_demo_or_test_opt_in": True,
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(HTTPException) as exc:
        web_app_module._load_workstation_state(project_id)
    assert exc.value.status_code == 409


def test_chapter_packet_listing_rejects_classified_non_live_packet_payload(tmp_path: Path):
    """Chapter-packet discovery/listing paths must 409 on classified non-live packet payloads."""
    client = _build_client(tmp_path)
    seeded = client.post("/api/demo/seed")
    assert seeded.status_code == 200
    project_id = seeded.json()["project_id"]

    packet_path = next(web_app_module.ARTIFACT_DIR.glob("CHPK-ARCHIVE-*.json"))
    packet = json.loads(packet_path.read_text(encoding="utf-8"))
    packet["_classification"] = {
        "is_live_runtime_state": False,
        "scope": "fixture_or_example_only",
        "requires_explicit_demo_or_test_opt_in": True,
    }
    packet_path.write_text(json.dumps(packet), encoding="utf-8")

    resp = client.get("/api/workstation/chapter-packets", params={"project_id": project_id})
    assert resp.status_code == 409
    assert "requires explicit demo/test opt-in" in resp.json()["detail"]


def test_archive_checkpoint_mapping_consumer_rejects_classified_non_live_artifact(tmp_path: Path):
    """Artifact-backed checkpoint mapping helpers must 409 on classified non-live payloads."""
    _build_client(tmp_path)
    artifact_id = "ART-CHECKPOINT-CLASSIFIED"
    path = web_app_module.ARTIFACT_DIR / f"{artifact_id}.json"
    path.write_text(
        json.dumps(
            {
                "metadata": {"id": artifact_id, "type": "chapter_packet"},
                "queue_state": "planned",
                "_classification": {
                    "is_live_runtime_state": False,
                    "scope": "fixture_or_example_only",
                    "requires_explicit_demo_or_test_opt_in": True,
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(HTTPException) as exc:
        web_app_module._archive_siege_checkpoint_for_artifact(artifact_id)
    assert exc.value.status_code == 409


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
