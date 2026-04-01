"""Wave-2 ownership split for Round 1 mode and project-seed regressions."""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path

import pytest
from pydantic import ValidationError

from novelwriter.mode_policy import (
    DEFAULT_MODE,
    DEFERRED_MODES,
    SUPPORTED_MODES,
    resolve_effective_mode,
)
from novelwriter.models import ModeMetadata, ProjectRecord
from novelwriter.web import app as web_app_module
from novelwriter.web.archive_siege_seed import ARCHIVE_SIEGE_DEMO_PROJECT_ID

REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE" / "schemas" / "examples"


def _build_client(tmp_path: Path):
    from fastapi.testclient import TestClient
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


class TestProjectRecordModeValidation:
    def test_accepts_supported_modes(self):
        for mode in SUPPORTED_MODES:
            record = ProjectRecord(
                project_id="TEST-001",
                title="Test",
                status="active",
                workflow_mode=mode,
                created_at="2026-01-01T00:00:00Z",
                updated_at="2026-01-01T00:00:00Z",
            )
            assert record.workflow_mode == mode

    def test_accepts_null_mode(self):
        record = ProjectRecord(
            project_id="TEST-001",
            title="Test",
            status="active",
            workflow_mode=None,
            created_at="2026-01-01T00:00:00Z",
            updated_at="2026-01-01T00:00:00Z",
        )
        assert record.workflow_mode is None

    def test_rejects_deferred_modes(self):
        for mode in DEFERRED_MODES:
            with pytest.raises(ValidationError, match="not a supported project mode"):
                ProjectRecord(
                    project_id="TEST-001",
                    title="Test",
                    status="active",
                    workflow_mode=mode,
                    created_at="2026-01-01T00:00:00Z",
                    updated_at="2026-01-01T00:00:00Z",
                )

    def test_mode_metadata_still_accepts_all_canonical_modes(self):
        for mode in ("hybrid", "quick_draft", "heavy_outliner", "discovery", "series"):
            m = ModeMetadata(workflow_mode=mode)
            assert m.workflow_mode == mode


class TestModeFallbackLogging:
    def test_supported_mode_no_warning(self, caplog):
        with caplog.at_level(logging.WARNING, logger="novelwriter.mode_policy"):
            result = resolve_effective_mode("hybrid")
        assert result == "hybrid"
        assert "Unsupported mode" not in caplog.text

    def test_deferred_mode_logs_warning(self, caplog):
        with caplog.at_level(logging.WARNING, logger="novelwriter.mode_policy"):
            result = resolve_effective_mode("heavy_outliner")
        assert result == DEFAULT_MODE
        assert "Unsupported mode 'heavy_outliner'" in caplog.text

    def test_unknown_mode_logs_warning(self, caplog):
        with caplog.at_level(logging.WARNING, logger="novelwriter.mode_policy"):
            result = resolve_effective_mode("nonexistent")
        assert result == DEFAULT_MODE
        assert "Unsupported mode 'nonexistent'" in caplog.text

    def test_none_mode_no_warning(self, caplog):
        with caplog.at_level(logging.WARNING, logger="novelwriter.mode_policy"):
            result = resolve_effective_mode(None)
        assert result == DEFAULT_MODE
        assert "Unsupported mode" not in caplog.text

    def test_empty_string_no_warning(self, caplog):
        with caplog.at_level(logging.WARNING, logger="novelwriter.mode_policy"):
            result = resolve_effective_mode("")
        assert result == DEFAULT_MODE
        assert "Unsupported mode" not in caplog.text


class TestNoArchiveSiegeLeakage:
    def test_project_list_does_not_auto_seed_demo(self, tmp_path: Path):
        client = _build_client(tmp_path)
        resp = client.get("/api/projects")
        assert resp.status_code == 200
        project_ids = [p["project_id"] for p in resp.json()["projects"]]
        assert ARCHIVE_SIEGE_DEMO_PROJECT_ID not in project_ids

    def test_project_load_returns_404_for_missing(self, tmp_path: Path):
        client = _build_client(tmp_path)
        resp = client.get(f"/api/projects/{ARCHIVE_SIEGE_DEMO_PROJECT_ID}")
        assert resp.status_code == 404

    def test_project_list_returns_real_projects(self, tmp_path: Path):
        client = _build_client(tmp_path)
        _save_project_record(
            tmp_path,
            {
                "project_id": "REAL-001",
                "title": "Real Project",
                "status": "active",
                "workflow_mode": "hybrid",
                "is_demo": False,
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
            },
        )
        resp = client.get("/api/projects")
        assert resp.status_code == 200
        project_ids = [p["project_id"] for p in resp.json()["projects"]]
        assert "REAL-001" in project_ids
        assert ARCHIVE_SIEGE_DEMO_PROJECT_ID not in project_ids

    def test_explicit_demo_seed_endpoint_works(self, tmp_path: Path):
        client = _build_client(tmp_path)
        resp = client.post("/api/demo/seed")
        assert resp.status_code == 200
        body = resp.json()
        assert body["project_id"] == ARCHIVE_SIEGE_DEMO_PROJECT_ID
        assert body["is_demo"] is True

        projects_resp = client.get("/api/projects")
        project_ids = [p["project_id"] for p in projects_resp.json()["projects"]]
        assert ARCHIVE_SIEGE_DEMO_PROJECT_ID in project_ids


class TestSetProjectModeRevalidation:
    def test_set_supported_mode_succeeds(self, tmp_path: Path):
        client = _build_client(tmp_path)
        _save_project_record(
            tmp_path,
            {
                "project_id": "MODE-001",
                "title": "Mode Test",
                "status": "active",
                "workflow_mode": "hybrid",
                "is_demo": False,
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
            },
        )
        resp = client.post(
            "/api/projects/MODE-001/mode",
            json={"target_mode": "quick_draft"},
        )
        assert resp.status_code == 200
        assert resp.json()["new_mode"] == "quick_draft"

    def test_set_deferred_mode_rejected(self, tmp_path: Path):
        client = _build_client(tmp_path)
        _save_project_record(
            tmp_path,
            {
                "project_id": "MODE-002",
                "title": "Mode Test",
                "status": "active",
                "workflow_mode": "hybrid",
                "is_demo": False,
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
            },
        )
        resp = client.post(
            "/api/projects/MODE-002/mode",
            json={"target_mode": "heavy_outliner"},
        )
        assert resp.status_code == 422
