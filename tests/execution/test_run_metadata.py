"""Tests for execution run metadata and lineage persistence."""

from __future__ import annotations

from pathlib import Path

from novelwriter.execution.engine import ExecutionEngine
from novelwriter.execution.models import (
    ArtifactRef,
    CheckpointState,
    ExecutionRun,
    RunStatus,
    StageOutcome,
)
from novelwriter.execution.provider_adapter import ExecutionProviderAdapter
from novelwriter.execution.checkpoint import CheckpointManager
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
        content={"seed_idea": "A cartographer discovers roads that move.", "genre": "Fantasy"},
    )


class TestRunMetadata:
    """Tests for execution run metadata and evidence."""

    def test_run_has_timestamps(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )
        assert run.created_at != ""
        assert run.completed_at != ""

    def test_run_has_run_id(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )
        assert run.run_id.startswith("EXEC-")

    def test_custom_run_id(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
            run_id="CUSTOM-RUN-001",
        )
        assert run.run_id == "CUSTOM-RUN-001"

    def test_stage_outcomes_recorded(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )
        assert len(run.stage_outcomes) == 1
        outcome = run.stage_outcomes[0]
        assert outcome.stage_id == "concept_refinement"
        assert outcome.status == RunStatus.completed
        assert outcome.duration_ms >= 0
        assert outcome.provider_id != ""
        assert outcome.inference_record_id != ""

    def test_source_artifacts_preserved(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        seed = _seed_artifact()
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": seed},
        )
        assert "SEED-001" in run.source_artifacts
        assert run.source_artifacts["SEED-001"].content["seed_idea"] == seed.content["seed_idea"]

    def test_produced_artifacts_tracked(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )
        assert len(run.produced_artifacts) >= 1
        for aid, art in run.produced_artifacts.items():
            assert art.artifact_type != ""
            assert art.stage_id == "concept_refinement"
            assert art.run_id == run.run_id

    def test_to_evidence_dict(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )
        evidence = run.to_evidence()
        assert evidence["run_id"] == run.run_id
        assert evidence["status"] == "completed"
        assert evidence["stage_chain"] == ["concept_refinement"]
        assert len(evidence["stage_outcomes"]) == 1
        assert "SEED-001" in evidence["source_artifact_ids"]
        assert len(evidence["produced_artifact_ids"]) >= 1

    def test_evidence_persisted_to_disk(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )
        evidence_path = tmp_path / "evidence" / f"{run.run_id}.evidence.json"
        assert evidence_path.exists()
        import json

        data = json.loads(evidence_path.read_text(encoding="utf-8"))
        assert data["run_id"] == run.run_id

    def test_metadata_custom_fields(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
            metadata={"triggered_by": "test", "experiment": "alpha"},
        )
        assert run.metadata["triggered_by"] == "test"
        assert run.metadata["experiment"] == "alpha"


class TestArtifactLineage:
    """Tests for artifact lineage tracking."""

    def test_artifact_ref_has_lineage_fields(self):
        ref = ArtifactRef(
            artifact_id="ART-001",
            artifact_type="concept_packet",
            parent_artifact_id="SEED-001",
            version=2,
            content={"title": "Test"},
        )
        assert ref.parent_artifact_id == "SEED-001"
        assert ref.version == 2

    def test_multi_stage_lineage(self, tmp_path: Path):
        engine = _build_engine(tmp_path)
        run = engine.execute_chain(
            stage_ids=["concept_refinement", "novel_spec_synthesis"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )
        assert run.status == RunStatus.completed
        assert len(run.produced_artifacts) >= 2
        # Each stage should have produced at least one artifact
        stage_ids_producing = {
            art.stage_id for art in run.produced_artifacts.values()
        }
        assert "concept_refinement" in stage_ids_producing
        assert "novel_spec_synthesis" in stage_ids_producing

    def test_artifact_ref_default_version(self):
        ref = ArtifactRef(
            artifact_id="X",
            artifact_type="t",
            content={},
        )
        assert ref.version == 1
        assert ref.parent_artifact_id == ""
