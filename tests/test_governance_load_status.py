from __future__ import annotations

from fastapi.testclient import TestClient

from novelwriter.governance import api as governance_api
from novelwriter.web import app as web_app_module


def _reset_governance_globals() -> None:
    governance_api._engines.clear()
    governance_api._graphs.clear()
    governance_api._adapters.clear()
    governance_api._load_statuses.clear()


def test_governance_load_status_propagates_corrupt_state(tmp_path) -> None:
    _reset_governance_globals()
    project_id = "PROJ-GOV-CORRUPT"
    state_path = tmp_path / project_id / "governance_state.json"
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text("{not-json", encoding="utf-8")

    governance_api._get_or_create_engine(project_id, data_dir=tmp_path)
    status = governance_api._get_load_status(project_id)

    assert status.state == "corrupt"
    assert status.warnings


def test_governance_load_status_endpoint_returns_persistence_status(tmp_path) -> None:
    _reset_governance_globals()
    web_app_module.CHECKPOINT_DIR = tmp_path / "checkpoints"
    web_app_module.EDITORIAL_DIR = tmp_path / "editorial"
    web_app_module.BENCHMARK_DIR = tmp_path / "benchmarks"
    web_app_module.ARTIFACT_DIR = tmp_path / "artifacts"
    web_app_module.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.BENCHMARK_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    project_id = "PROJ-GOV-MISSING"
    app = web_app_module.create_app()
    client = TestClient(app)

    response = client.get(f"/api/governance/{project_id}/load-status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["state"] == "missing"
