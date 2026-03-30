"""Tests for evaluation & repair API endpoints."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from novelwriter.web import app as web_app_module

REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_DIR = REPO_ROOT / "pipeline" / "03_PIPELINE" / "schemas" / "examples"


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    os.environ["NOVELWRITER_QUEUE_MODE"] = "degraded_threadpool"
    web_app_module.CHECKPOINT_DIR = tmp_path / "checkpoints"
    web_app_module.EDITORIAL_DIR = tmp_path / "editorial"
    web_app_module.BENCHMARK_DIR = tmp_path / "benchmarks"
    web_app_module.ARTIFACT_DIR = tmp_path / "artifacts"
    web_app_module.REPO_ROOT = tmp_path
    web_app_module.EXAMPLE_DIR = EXAMPLE_DIR

    for d in (
        web_app_module.CHECKPOINT_DIR,
        web_app_module.EDITORIAL_DIR,
        web_app_module.BENCHMARK_DIR,
        web_app_module.ARTIFACT_DIR,
    ):
        d.mkdir(parents=True, exist_ok=True)

    # Clear the in-memory scorecard store between tests.
    web_app_module._scorecard_store.clear()

    app = web_app_module.create_app()
    return TestClient(app)


# ---------------------------------------------------------------------------
# POST /api/evaluation/run  (verify scorecard persistence)
# ---------------------------------------------------------------------------


class TestEvaluationRunPersistence:
    """POST /api/evaluation/run should persist the scorecard."""

    def test_run_stores_scorecard(self, client: TestClient):
        resp = client.post(
            "/api/evaluation/run",
            json={
                "artifact_id": "art-1",
                "artifact_type": "scene",
                "text": "Alice walked through the forest. The sun was bright.",
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert "scorecard" in body
        sc = body["scorecard"]
        assert sc["target_artifact_id"] == "art-1"
        assert isinstance(sc["overall_score"], (int, float))

        # Scorecard should now be retrievable via GET
        resp2 = client.get("/api/evaluation/scorecard/art-1")
        assert resp2.status_code == 200
        assert resp2.json()["scorecard"]["scorecard_id"] == sc["scorecard_id"]


# ---------------------------------------------------------------------------
# GET /api/evaluation/scorecard/{artifact_id}
# ---------------------------------------------------------------------------


class TestGetScorecard:
    """GET /api/evaluation/scorecard/{artifact_id}."""

    def test_scorecard_not_found(self, client: TestClient):
        resp = client.get("/api/evaluation/scorecard/nonexistent")
        assert resp.status_code == 404

    def test_scorecard_retrieved_after_evaluation(self, client: TestClient):
        # Seed scorecard by running evaluation
        client.post(
            "/api/evaluation/run",
            json={"artifact_id": "art-2", "text": "Bob opened the door."},
        )
        resp = client.get("/api/evaluation/scorecard/art-2")
        assert resp.status_code == 200
        data = resp.json()
        assert "scorecard" in data
        assert data["scorecard"]["target_artifact_id"] == "art-2"


# ---------------------------------------------------------------------------
# GET /api/evaluation/findings/{artifact_id}
# ---------------------------------------------------------------------------


class TestGetFindings:
    """GET /api/evaluation/findings/{artifact_id}."""

    def test_findings_not_found(self, client: TestClient):
        resp = client.get("/api/evaluation/findings/nonexistent")
        assert resp.status_code == 404

    def test_findings_shape(self, client: TestClient):
        client.post(
            "/api/evaluation/run",
            json={"artifact_id": "art-3", "text": "Short."},
        )
        resp = client.get("/api/evaluation/findings/art-3")
        assert resp.status_code == 200
        data = resp.json()
        assert "findings" in data
        assert isinstance(data["findings"], list)
        for f in data["findings"]:
            assert "finding_id" in f
            assert "severity" in f
            assert "evidence" in f


# ---------------------------------------------------------------------------
# POST /api/repair/plan
# ---------------------------------------------------------------------------


class TestRepairPlanEndpoint:
    """POST /api/repair/plan."""

    def test_repair_plan_no_scorecard(self, client: TestClient):
        resp = client.post(
            "/api/repair/plan",
            json={"artifact_id": "art-missing"},
        )
        assert resp.status_code == 404

    def test_repair_plan_from_persisted_scorecard(self, client: TestClient):
        # First run evaluation to persist a scorecard
        client.post(
            "/api/evaluation/run",
            json={"artifact_id": "art-4", "text": "The hero stood tall."},
        )
        resp = client.post(
            "/api/repair/plan",
            json={"artifact_id": "art-4"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "repair_plan" in data
        plan = data["repair_plan"]
        assert "plan_id" in plan
        assert "recommendations" in plan
        assert isinstance(plan["recommendations"], list)
        assert "total_issues" in plan
        assert "regeneration_needed" in plan
        assert "manual_review_needed" in plan
        assert "priority_order" in plan

    def test_repair_plan_with_inline_scorecard(self, client: TestClient):
        # Supply scorecard directly without prior evaluation
        scorecard_data = {
            "scorecard_id": "sc-inline",
            "target_artifact_id": "art-5",
            "target_artifact_type": "scene",
            "overall_score": 0.5,
            "passed": False,
            "entries": [],
            "findings": [
                {
                    "finding_id": "f-1",
                    "evaluator_id": "ev-1",
                    "category": "continuity",
                    "title": "Broken continuity",
                    "description": "Entity state contradicted",
                    "severity": "critical",
                    "evidence": ["line 12"],
                    "location": None,
                    "recommendation": "Fix entity state",
                    "confidence": 0.4,
                }
            ],
            "recommendations": ["Fix continuity"],
            "evaluated_at": "2025-01-01T00:00:00+00:00",
            "evaluator_ids": ["ev-1"],
            "metadata": {},
        }
        resp = client.post(
            "/api/repair/plan",
            json={"artifact_id": "art-5", "scorecard": scorecard_data},
        )
        assert resp.status_code == 200
        plan = resp.json()["repair_plan"]
        assert plan["total_issues"] >= 1
        assert len(plan["recommendations"]) >= 1
        assert plan["recommendations"][0]["severity"] == "critical"


# ---------------------------------------------------------------------------
# POST /api/evaluation/repair-plan  (existing endpoint, verify persistence)
# ---------------------------------------------------------------------------


class TestEvaluationRepairPlanPersistence:
    """POST /api/evaluation/repair-plan should also persist scorecard."""

    def test_repair_plan_persists_scorecard(self, client: TestClient):
        resp = client.post(
            "/api/evaluation/repair-plan",
            json={
                "artifact_id": "art-6",
                "text": "Rain pattered softly against the window.",
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert "scorecard" in body
        assert "repair_plan" in body

        # Scorecard should be retrievable
        resp2 = client.get("/api/evaluation/scorecard/art-6")
        assert resp2.status_code == 200
