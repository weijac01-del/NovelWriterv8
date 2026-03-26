"""Tests for api_router module."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from workstreams.platform_reliability_governance.api_router import router


@pytest.fixture
def client():
    """Create a test client with the platform reliability router mounted."""
    test_app = FastAPI()
    test_app.include_router(router)
    return TestClient(test_app)


class TestExtendedHealth:
    def test_returns_health_report(self, client):
        response = client.get("/api/platform/health")
        assert response.status_code == 200
        data = response.json()
        assert "overall_status" in data
        assert "components" in data
        assert "timestamp" in data

    def test_includes_resource_usage(self, client):
        response = client.get("/api/platform/health")
        data = response.json()
        assert "resource_usage" in data


class TestSetupValidation:
    def test_returns_setup_report(self, client):
        response = client.get("/api/platform/setup")
        assert response.status_code == 200
        data = response.json()
        assert "passed" in data
        assert "checks" in data
        assert len(data["checks"]) > 0


class TestGovernanceCheck:
    def test_empty_check_compliant(self, client):
        response = client.post(
            "/api/platform/governance/check",
            json={},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["compliant"] is True

    def test_lock_discipline_violation(self, client):
        response = client.post(
            "/api/platform/governance/check",
            json={
                "spec_status": "draft",
                "drafting_requested": True,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["compliant"] is False
        assert data["blocking_count"] >= 1

    def test_artifact_check(self, client):
        response = client.post(
            "/api/platform/governance/check",
            json={
                "artifacts": [
                    {
                        "id": "SPEC-001",
                        "provenance": {"source": "generated", "rights": "owned"},
                        "tags": ["genre:fantasy"],
                    }
                ],
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["compliant"] is True


class TestValidateLock:
    def test_lockable_spec(self, client):
        response = client.post(
            "/api/platform/governance/validate-lock",
            json={
                "characters": [{"name": "Alice"}],
                "story_architecture": {
                    "chapters": [{"title": "Ch1"}, {"title": "Ch2"}, {"title": "Ch3"}]
                },
                "target_word_count": 60000,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["lockable"] is True
        assert len(data["violations"]) == 0

    def test_unlockable_spec(self, client):
        response = client.post(
            "/api/platform/governance/validate-lock",
            json={"characters": []},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["lockable"] is False
        assert len(data["violations"]) > 0


class TestValidateTransition:
    def test_valid_transition(self, client):
        response = client.post(
            "/api/platform/governance/validate-transition",
            params={"current_status": "draft", "new_status": "active"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["allowed"] is True

    def test_invalid_transition(self, client):
        response = client.post(
            "/api/platform/governance/validate-transition",
            params={"current_status": "draft", "new_status": "locked"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["allowed"] is False


class TestManifestValidation:
    def test_repo_manifest(self, client):
        repo = Path(__file__).resolve().parents[3]
        manifest = repo / "MASTER_MANIFEST.json"
        if manifest.exists():
            response = client.get(
                "/api/platform/manifest/validate",
                params={"path": str(manifest)},
            )
            assert response.status_code == 200

    def test_missing_manifest(self, client):
        response = client.get(
            "/api/platform/manifest/validate",
            params={"path": "/nonexistent/manifest.json"},
        )
        assert response.status_code == 404


class TestIntegrityCheck:
    def test_check_directory(self, client, tmp_path):
        (tmp_path / "test.json").write_text('{"valid": true}')
        response = client.post(
            "/api/platform/integrity/check",
            json={"directory": str(tmp_path)},
        )
        assert response.status_code == 200
        data = response.json()
        assert "all_verified" in data
        assert "total_checked" in data

    def test_generate_manifest(self, client, tmp_path):
        (tmp_path / "test.json").write_text('{"key": "value"}')
        response = client.post(
            "/api/platform/integrity/generate-manifest",
            json={"directory": str(tmp_path)},
        )
        assert response.status_code == 200
        data = response.json()
        assert "entries" in data
        assert "schema" in data


class TestAuditEndpoints:
    def test_query_empty(self, client):
        response = client.get("/api/platform/audit/events")
        assert response.status_code == 200
        data = response.json()
        assert "events" in data
        assert "event_count" in data

    def test_invalid_event_type(self, client):
        response = client.get(
            "/api/platform/audit/events",
            params={"event_type": "nonexistent_type"},
        )
        assert response.status_code == 400

    def test_artifact_history(self, client):
        response = client.get("/api/platform/audit/artifact/SPEC-001")
        assert response.status_code == 200
        data = response.json()
        assert data["artifact_id"] == "SPEC-001"

    def test_run_timeline(self, client):
        response = client.get("/api/platform/audit/run/RUN-001")
        assert response.status_code == 200
        data = response.json()
        assert data["run_id"] == "RUN-001"

    def test_audit_stats(self, client):
        response = client.get("/api/platform/audit/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_events" in data
        assert "by_type" in data
