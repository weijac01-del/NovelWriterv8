"""Tests for bounded regeneration behavior."""

from __future__ import annotations

from pathlib import Path

from novelwriter.execution.checkpoint import CheckpointManager
from novelwriter.execution.engine import ExecutionEngine
from novelwriter.execution.models import ArtifactRef, RegenerationRequest, RunStatus
from novelwriter.execution.provider_adapter import ExecutionProviderAdapter
from novelwriter.stages.registry import StageRegistry


def _build_engine(tmp_path: Path) -> ExecutionEngine:
    return ExecutionEngine(
        registry=StageRegistry.with_defaults(),
        provider=ExecutionProviderAdapter(),
        checkpoint_manager=CheckpointManager(checkpoint_dir=tmp_path / "ckpt"),
        evidence_dir=tmp_path / "evidence",
    )


def _seed_artifact() -> ArtifactRef:
    return ArtifactRef(
        artifact_id="SEED-001",
        artifact_type="seed_packet",
        content={"seed_idea": "A cartographer discovers moving roads.", "genre": "Fantasy"},
    )


class TestBoundedRegeneration:
    """Tests for bounded regeneration of specific artifacts."""

    def test_regenerate_produces_new_artifact(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        original = ArtifactRef(
            artifact_id="CONCEPT-001",
            artifact_type="concept_packet",
            stage_id="concept_refinement",
            content={"title": "Old Title", "logline": "Old logline", "themes": ["old"]},
            version=1,
        )
        artifacts = {"SEED-001": _seed_artifact(), "CONCEPT-001": original}

        request = RegenerationRequest(
            target_artifact_id="CONCEPT-001",
            target_stage_id="concept_refinement",
            reason="Improve concept quality",
        )

        run, new_artifact = engine.regenerate(request, artifacts=artifacts)
        assert run.status == RunStatus.completed
        assert new_artifact is not None
        assert new_artifact.artifact_id != "CONCEPT-001"  # New ID
        assert new_artifact.parent_artifact_id == "CONCEPT-001"  # Lineage

    def test_regenerate_increments_version(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        original = ArtifactRef(
            artifact_id="CONCEPT-001",
            artifact_type="concept_packet",
            stage_id="concept_refinement",
            content={"title": "Old", "logline": "Old", "themes": []},
            version=3,
        )
        artifacts = {"SEED-001": _seed_artifact(), "CONCEPT-001": original}

        request = RegenerationRequest(
            target_artifact_id="CONCEPT-001",
            target_stage_id="concept_refinement",
        )

        _, new_artifact = engine.regenerate(request, artifacts=artifacts)
        assert new_artifact is not None
        assert new_artifact.version == 4  # Incremented from 3

    def test_regenerate_preserves_original_by_default(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        original = ArtifactRef(
            artifact_id="CONCEPT-001",
            artifact_type="concept_packet",
            stage_id="concept_refinement",
            content={"title": "Original", "logline": "Original", "themes": []},
            version=1,
        )
        artifacts = {"CONCEPT-001": original}

        request = RegenerationRequest(
            target_artifact_id="CONCEPT-001",
            target_stage_id="concept_refinement",
            preserve_original=True,
        )

        run, new_artifact = engine.regenerate(request, artifacts=artifacts)
        assert run.metadata["preserve_original"] is True
        # Original still in source artifacts
        assert "CONCEPT-001" in run.source_artifacts

    def test_regenerate_captures_reason(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        artifacts = {"SEED-001": _seed_artifact()}

        request = RegenerationRequest(
            target_artifact_id="SEED-001",
            target_stage_id="concept_refinement",
            reason="Needs more themes",
        )

        run, _ = engine.regenerate(request, artifacts=artifacts)
        assert run.metadata["reason"] == "Needs more themes"

    def test_regenerate_invalid_stage_raises(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        import pytest

        request = RegenerationRequest(
            target_artifact_id="X",
            target_stage_id="nonexistent_stage",
        )
        with pytest.raises(KeyError, match="not found"):
            engine.regenerate(request, artifacts={})

    def test_regenerate_run_is_traceable(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        artifacts = {"SEED-001": _seed_artifact()}

        request = RegenerationRequest(
            target_artifact_id="SEED-001",
            target_stage_id="concept_refinement",
        )

        run, _ = engine.regenerate(request, artifacts=artifacts)
        assert run.run_id.startswith("REGEN-")
        assert run.metadata["regeneration"] is True
        assert len(run.stage_outcomes) == 1
        evidence = run.to_evidence()
        assert evidence["run_id"] == run.run_id
