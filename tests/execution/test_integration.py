"""Tests for stage-specific mock responses, CLI commands, and API endpoints."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from novelwriter.ai.providers.mock import MockAIProvider
from novelwriter.execution import ArtifactRef, ExecutionEngine, RunStatus
from novelwriter.execution.checkpoint import CheckpointManager
from novelwriter.execution.provider_adapter import ExecutionProviderAdapter
from novelwriter.stages import StageRegistry

# ---------------------------------------------------------------------------
# Mock response tests: scene_generation, bounded_drafting, revision
# ---------------------------------------------------------------------------


class TestSceneGenerationMock:
    """Verify the scene_generation stage produces structured scene packets."""

    def test_mock_returns_scene_packet(self):
        provider = MockAIProvider(latency_ms=0)
        result = provider.complete(
            system_message="System",
            user_message="User",
            stage_hint="scene_generation",
        )
        data = json.loads(result["text"])
        assert "scenes" in data
        assert len(data["scenes"]) >= 1
        scene = data["scenes"][0]
        assert "scene_id" in scene
        assert "chapter_number" in scene
        assert "summary" in scene
        assert "target_words" in scene

    def test_scene_packet_has_required_fields(self):
        provider = MockAIProvider(latency_ms=0)
        result = provider.complete(
            system_message="S",
            user_message="U",
            stage_hint="scene_generation",
        )
        data = json.loads(result["text"])
        for scene in data["scenes"]:
            assert "scene_id" in scene
            assert "pov" in scene
            assert "location" in scene
            assert "characters" in scene


class TestBoundedDraftingMock:
    """Verify bounded_drafting returns prose content."""

    def test_mock_returns_draft_text(self):
        provider = MockAIProvider(latency_ms=0)
        result = provider.complete(
            system_message="S",
            user_message="U",
            stage_hint="bounded_drafting",
        )
        assert "Elena" in result["text"]
        assert len(result["text"]) > 100


class TestRevisionMock:
    """Verify revision and revision_regeneration return structured changes."""

    def test_revision_returns_structured_changes(self):
        provider = MockAIProvider(latency_ms=0)
        result = provider.complete(
            system_message="S",
            user_message="U",
            stage_hint="revision",
        )
        data = json.loads(result["text"])
        assert "issues_addressed" in data
        assert data["issues_addressed"] >= 1
        assert "changes" in data
        assert "text" in data
        assert "word_count" in data

    def test_revision_regeneration_returns_structured_changes(self):
        provider = MockAIProvider(latency_ms=0)
        result = provider.complete(
            system_message="S",
            user_message="U",
            stage_hint="revision_regeneration",
        )
        data = json.loads(result["text"])
        assert "issues_addressed" in data
        assert "changes" in data
        assert len(data["changes"]) >= 1
        change = data["changes"][0]
        assert "change_type" in change
        assert change["change_type"] in ("rewrite", "patch")


# ---------------------------------------------------------------------------
# Full pipeline with new stages
# ---------------------------------------------------------------------------


class TestFullPipelineWithNewStages:
    """Test execution chain including scene_generation and bounded_drafting."""

    def _build_engine(self, tmp_path: Path) -> ExecutionEngine:
        return ExecutionEngine(
            registry=StageRegistry.with_defaults(),
            provider=ExecutionProviderAdapter(),
            checkpoint_manager=CheckpointManager(checkpoint_dir=tmp_path / "ckpt"),
            evidence_dir=tmp_path / "evidence",
        )

    def _seed_artifact(self) -> ArtifactRef:
        return ArtifactRef(
            artifact_id="SEED-001",
            artifact_type="seed_packet",
            content={
                "seed_idea": "A cartographer discovers moving roads.",
                "genre": "Fantasy",
            },
        )

    def test_five_stage_chain_completes(self, tmp_path: Path):
        """Run concept → spec → chapters → scenes → drafting."""
        engine = self._build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=[
                "concept_refinement",
                "novel_spec_synthesis",
                "arc_chapter_generation",
                "scene_packet_generation",
                "bounded_drafting",
            ],
            initial_artifacts={"SEED-001": self._seed_artifact()},
        )
        assert run.status == RunStatus.completed
        assert len(run.stage_outcomes) == 5
        stage_ids = {o.stage_id for o in run.stage_outcomes}
        assert "scene_packet_generation" in stage_ids
        assert "bounded_drafting" in stage_ids

    def test_six_stage_chain_with_revision(self, tmp_path: Path):
        """Run the full 6-stage chain including revision."""
        engine = self._build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=[
                "concept_refinement",
                "novel_spec_synthesis",
                "arc_chapter_generation",
                "scene_packet_generation",
                "bounded_drafting",
                "revision_regeneration",
            ],
            initial_artifacts={"SEED-001": self._seed_artifact()},
        )
        assert run.status == RunStatus.completed
        assert len(run.stage_outcomes) == 6
        assert len(run.produced_artifacts) == 6


# ---------------------------------------------------------------------------
# Prompt YAML tests
# ---------------------------------------------------------------------------


class TestPromptYamlFiles:
    """Verify the new YAML prompt definitions exist and load correctly."""

    def test_scene_generation_prompt_loads(self):
        from novelwriter.ai.prompts import PromptRegistry

        registry = PromptRegistry.load_defaults()
        system, user = registry.render(
            "scene_generation",
            {
                "chapter_outlines_json": "[]",
                "spec_summary": "A novel about maps.",
                "style_controls": "literary fiction",
            },
        )
        assert "scene" in system.lower() or "scene" in user.lower()

    def test_revision_prompt_loads(self):
        from novelwriter.ai.prompts import PromptRegistry

        registry = PromptRegistry.load_defaults()
        system, user = registry.render(
            "revision",
            {
                "draft_text": "Sample draft.",
                "revision_notes": "Fix pacing.",
                "qa_feedback": "Pacing issue.",
                "style_controls": "literary fiction",
            },
        )
        assert "revis" in system.lower() or "revis" in user.lower()


# ---------------------------------------------------------------------------
# CLI tests
# ---------------------------------------------------------------------------


class TestExecutionCLI:
    """Test that execution CLI commands are registered and callable."""

    def test_list_stages_registered(self):
        from typer.testing import CliRunner

        from novelwriter.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["list-stages"])
        assert result.exit_code == 0
        assert "concept_refinement" in result.output
        assert "novel_spec_synthesis" in result.output
        assert "scene_packet_generation" in result.output
        assert "bounded_drafting" in result.output
        assert "revision_regeneration" in result.output

    def test_run_execution(self, tmp_path: Path):
        from typer.testing import CliRunner

        from novelwriter.cli import app

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "run-execution",
                "A mapmaker discovers moving roads.",
                "--genre",
                "Fantasy",
                "--stages",
                "concept_refinement",
                "--checkpoint-dir",
                str(tmp_path / "ckpt"),
                "--evidence-dir",
                str(tmp_path / "evidence"),
            ],
        )
        assert result.exit_code == 0
        assert "Execution Run:" in result.output
        assert "completed" in result.output.lower()

    def test_execution_status_not_found(self, tmp_path: Path):
        from typer.testing import CliRunner

        from novelwriter.cli import app

        runner = CliRunner()
        result = runner.invoke(
            app,
            [
                "execution-status",
                "NONEXISTENT-RUN",
                "--checkpoint-dir",
                str(tmp_path / "ckpt"),
                "--evidence-dir",
                str(tmp_path / "evidence"),
            ],
        )
        assert result.exit_code == 1


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------


class TestExecutionAPI:
    """Test execution subsystem API endpoints."""

    @pytest.fixture()
    def client(self):
        from fastapi.testclient import TestClient

        from novelwriter.web.app import create_app

        test_app = create_app()
        return TestClient(test_app)

    def test_get_stages(self, client):
        resp = client.get("/api/execution/stages")
        assert resp.status_code == 200
        data = resp.json()
        assert "stages" in data
        stage_ids = [s["stage_id"] for s in data["stages"]]
        assert "concept_refinement" in stage_ids
        assert "scene_packet_generation" in stage_ids
        assert "revision_regeneration" in stage_ids

    def test_run_execution(self, client):
        resp = client.post(
            "/api/execution/run",
            json={
                "seed_idea": "A mapmaker discovers moving roads.",
                "genre": "Fantasy",
                "stage_ids": ["concept_refinement"],
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "completed"
        assert data["stages_completed"] == 1
        assert len(data["produced_artifacts"]) >= 1

    def test_run_detail_not_found(self, client):
        resp = client.get("/api/execution/run/NONEXISTENT")
        assert resp.status_code == 404
