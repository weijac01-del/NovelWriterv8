"""End-to-end golden-path execution test.

This test proves a real execution chain works:
1. Input planning artifacts (seed packet)
2. Generate a novel-spec-adjacent artifact (concept → spec)
3. Generate a downstream packet artifact (chapters)
4. Persist execution metadata and lineage
5. Support rerun/regeneration of one bounded stage
"""

from __future__ import annotations

import json
from pathlib import Path

from novelwriter.execution.engine import ExecutionEngine
from novelwriter.execution.models import (
    ArtifactRef,
    RegenerationRequest,
    RunStatus,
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
        content={
            "seed_idea": "A cartographer discovers that the roads they map move at night.",
            "genre": "Fantasy",
            "title": "Night Roads",
            "target_word_count": 60000,
        },
    )


class TestGoldenPathExecution:
    """End-to-end test: seed → concept → spec → chapters."""

    def test_three_stage_chain_completes(self, tmp_path: Path):
        """Run concept → spec → chapter generation in sequence."""
        engine = _build_engine(tmp_path)

        run = engine.execute_chain(
            stage_ids=[
                "concept_refinement",
                "novel_spec_synthesis",
                "arc_chapter_generation",
            ],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )

        # Run completed
        assert run.status == RunStatus.completed
        assert len(run.stage_outcomes) == 3

        # All stages succeeded
        for outcome in run.stage_outcomes:
            assert outcome.status == RunStatus.completed
            assert outcome.duration_ms >= 0
            assert outcome.provider_id != ""
            assert outcome.inference_record_id != ""

        # Produced artifacts from all three stages
        stage_ids_producing = {
            art.stage_id for art in run.produced_artifacts.values()
        }
        assert "concept_refinement" in stage_ids_producing
        assert "novel_spec_synthesis" in stage_ids_producing
        assert "arc_chapter_generation" in stage_ids_producing

        # Source artifacts preserved
        assert "SEED-001" in run.source_artifacts

    def test_golden_path_evidence_persisted(self, tmp_path: Path):
        """Evidence is written to disk and is inspectable."""
        engine = _build_engine(tmp_path)

        run = engine.execute_chain(
            stage_ids=["concept_refinement", "novel_spec_synthesis"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )

        evidence_file = tmp_path / "evidence" / f"{run.run_id}.evidence.json"
        assert evidence_file.exists()

        data = json.loads(evidence_file.read_text(encoding="utf-8"))
        assert data["status"] == "completed"
        assert len(data["stage_outcomes"]) == 2
        assert data["stage_chain"] == ["concept_refinement", "novel_spec_synthesis"]

    def test_golden_path_checkpoint_at_each_boundary(self, tmp_path: Path):
        """Checkpoints are saved after each stage."""
        engine = _build_engine(tmp_path)

        run = engine.execute_chain(
            stage_ids=["concept_refinement", "novel_spec_synthesis"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )

        # Final checkpoint should exist
        assert run.checkpoint is not None
        assert "concept_refinement" in run.checkpoint.completed_stages
        assert "novel_spec_synthesis" in run.checkpoint.completed_stages
        # All done, so next_stage should be empty
        assert run.checkpoint.next_stage_id == ""

    def test_golden_path_resume_after_pause(self, tmp_path: Path):
        """Execute first stage, then resume with the second."""
        engine = _build_engine(tmp_path)

        # Execute only the first stage
        run1 = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
            run_id="RESUME-TEST",
        )
        assert run1.status == RunStatus.completed
        assert run1.checkpoint is not None

        # Resume from checkpoint
        run2 = engine.resume_from_checkpoint(
            "RESUME-TEST",
            remaining_stages=["novel_spec_synthesis"],
        )
        assert run2 is not None
        assert run2.status == RunStatus.completed
        assert len(run2.stage_outcomes) == 1
        assert run2.stage_outcomes[0].stage_id == "novel_spec_synthesis"

    def test_golden_path_regeneration(self, tmp_path: Path):
        """Execute chain, then regenerate one stage's output."""
        engine = _build_engine(tmp_path)

        # Execute concept refinement
        run1 = engine.execute_chain(
            stage_ids=["concept_refinement"],
            initial_artifacts={"SEED-001": _seed_artifact()},
        )

        # Get the produced concept artifact
        concept_arts = [
            a for a in run1.produced_artifacts.values()
            if a.stage_id == "concept_refinement"
        ]
        assert len(concept_arts) >= 1
        concept_art = concept_arts[0]

        # Regenerate it
        request = RegenerationRequest(
            target_artifact_id=concept_art.artifact_id,
            target_stage_id="concept_refinement",
            reason="Need stronger themes",
        )

        all_artifacts = dict(run1.source_artifacts)
        all_artifacts.update(run1.produced_artifacts)

        regen_run, new_art = engine.regenerate(request, artifacts=all_artifacts)

        assert regen_run.status == RunStatus.completed
        assert new_art is not None
        assert new_art.artifact_id != concept_art.artifact_id
        assert new_art.parent_artifact_id == concept_art.artifact_id
        assert new_art.version == concept_art.version + 1

    def test_golden_path_full_metadata_audit(self, tmp_path: Path):
        """Verify complete audit trail across a multi-stage run."""
        engine = _build_engine(tmp_path)

        run = engine.execute_chain(
            stage_ids=[
                "concept_refinement",
                "novel_spec_synthesis",
                "arc_chapter_generation",
            ],
            initial_artifacts={"SEED-001": _seed_artifact()},
            metadata={"experiment": "golden-path-test"},
        )

        # Full evidence dict
        evidence = run.to_evidence()
        assert evidence["metadata"]["experiment"] == "golden-path-test"
        assert len(evidence["stage_outcomes"]) == 3

        # Every outcome has provider traceability
        for outcome_data in evidence["stage_outcomes"]:
            assert outcome_data["provider_id"] != ""
            assert outcome_data["inference_record_id"] != ""
            assert outcome_data["status"] == "completed"

        # Every produced artifact has stage and run linkage
        for art in run.produced_artifacts.values():
            assert art.run_id == run.run_id
            assert art.stage_id != ""
            assert art.content  # Not empty
