from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
from novelwriter.providers import MockProvider, ProviderRegistry
from novelwriter.web import app as web_app_module

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_DIR = REPO_ROOT / "03_PIPELINE" / "schemas" / "examples"


def _build_client(tmp_path: Path) -> TestClient:
    web_app_module.CHECKPOINT_DIR = tmp_path / "checkpoints"
    web_app_module.EDITORIAL_DIR = tmp_path / "editorial"
    web_app_module.BENCHMARK_DIR = tmp_path / "benchmarks"
    web_app_module.REPO_ROOT = tmp_path
    web_app_module.EXAMPLE_DIR = EXAMPLE_DIR

    web_app_module.CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.EDITORIAL_DIR.mkdir(parents=True, exist_ok=True)
    web_app_module.BENCHMARK_DIR.mkdir(parents=True, exist_ok=True)

    app = web_app_module.create_app()
    return TestClient(app)


def _seed_checkpoint(checkpoint_dir: Path) -> None:
    reg = ProviderRegistry()
    mock = MockProvider()
    reg.register(mock.get_config().provider_id, mock)
    engine = ExecutionEngine(provider_registry=reg, checkpoint_dir=checkpoint_dir)
    graph = PipelineFactory.benchmark_pipeline()
    engine.execute(graph=graph, project_id="TEST-PROJ", initial_context={})


def test_dashboard_and_runs_endpoints(tmp_path: Path):
    client = _build_client(tmp_path)
    _seed_checkpoint(web_app_module.CHECKPOINT_DIR)

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["ok"] is True

    dashboard = client.get("/api/dashboard")
    assert dashboard.status_code == 200
    assert "recent_runs" in dashboard.json()

    runs = client.get("/api/runs")
    assert runs.status_code == 200
    run_rows = runs.json()["runs"]
    assert run_rows

    detail = client.get(f"/api/runs/{run_rows[0]['checkpoint_id']}")
    assert detail.status_code == 200
    assert "timeline" in detail.json()
    assert "graph" in detail.json()


def test_create_run_and_artifacts_endpoint(tmp_path: Path):
    client = _build_client(tmp_path)

    created = client.post(
        "/api/runs",
        json={"pipeline": "chapter", "project_id": "TEST-PROJ"},
    )
    assert created.status_code == 200
    trace = created.json()["trace"]
    assert trace["success"] is True

    artifacts = client.get("/api/artifacts")
    assert artifacts.status_code == 200
    assert isinstance(artifacts.json()["artifacts"], list)


def test_context_inspector_and_examples(tmp_path: Path):
    client = _build_client(tmp_path)

    spec = client.get("/api/examples/novel-spec")
    assert spec.status_code == 200
    assert spec.json()["metadata"]["type"] == "novel_spec"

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
    assert isinstance(export_center.json()["exports"], list)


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
