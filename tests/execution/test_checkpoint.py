"""Tests for checkpoint persistence and resumability."""

from __future__ import annotations

from pathlib import Path

import pytest

from novelwriter.execution.checkpoint import CheckpointManager
from novelwriter.execution.models import ArtifactRef, CheckpointState


class TestCheckpointManager:
    """Tests for CheckpointManager."""

    def test_save_and_load(self, tmp_path: Path):
        mgr = CheckpointManager(checkpoint_dir=tmp_path)
        state = CheckpointState(
            run_id="EXEC-TEST001",
            completed_stages=["concept_refinement"],
            next_stage_id="novel_spec_synthesis",
            artifacts={
                "SEED-001": ArtifactRef(
                    artifact_id="SEED-001",
                    artifact_type="seed_packet",
                    content={"seed_idea": "test"},
                ),
            },
        )
        path = mgr.save(state)
        assert path.exists()

        loaded = mgr.load("EXEC-TEST001")
        assert loaded is not None
        assert loaded.run_id == "EXEC-TEST001"
        assert loaded.completed_stages == ["concept_refinement"]
        assert loaded.next_stage_id == "novel_spec_synthesis"
        assert "SEED-001" in loaded.artifacts
        assert loaded.artifacts["SEED-001"].content["seed_idea"] == "test"

    def test_load_missing_returns_none(self, tmp_path: Path):
        mgr = CheckpointManager(checkpoint_dir=tmp_path)
        assert mgr.load("nonexistent") is None

    def test_delete_existing(self, tmp_path: Path):
        mgr = CheckpointManager(checkpoint_dir=tmp_path)
        state = CheckpointState(run_id="DEL-001", completed_stages=[])
        mgr.save(state)
        assert mgr.delete("DEL-001") is True
        assert mgr.load("DEL-001") is None

    def test_delete_nonexistent(self, tmp_path: Path):
        mgr = CheckpointManager(checkpoint_dir=tmp_path)
        assert mgr.delete("nonexistent") is False

    def test_list_checkpoints(self, tmp_path: Path):
        mgr = CheckpointManager(checkpoint_dir=tmp_path)
        for rid in ["RUN-A", "RUN-B", "RUN-C"]:
            mgr.save(CheckpointState(run_id=rid, completed_stages=[]))
        ids = mgr.list_checkpoints()
        assert set(ids) == {"RUN-A", "RUN-B", "RUN-C"}

    def test_list_empty_dir(self, tmp_path: Path):
        mgr = CheckpointManager(checkpoint_dir=tmp_path)
        assert mgr.list_checkpoints() == []

    def test_list_nonexistent_dir(self, tmp_path: Path):
        mgr = CheckpointManager(checkpoint_dir=tmp_path / "nope")
        assert mgr.list_checkpoints() == []

    def test_checkpoint_state_is_complete(self):
        state = CheckpointState(
            run_id="R",
            completed_stages=["a", "b", "c"],
        )
        assert state.is_complete(["a", "b"]) is True
        assert state.is_complete(["a", "b", "c"]) is True
        assert state.is_complete(["a", "b", "c", "d"]) is False

    def test_round_trip_preserves_artifact_lineage(self, tmp_path: Path):
        mgr = CheckpointManager(checkpoint_dir=tmp_path)
        art = ArtifactRef(
            artifact_id="ART-001",
            artifact_type="concept_packet",
            stage_id="concept_refinement",
            run_id="RUN-X",
            content={"title": "Test Novel", "logline": "A test story."},
            parent_artifact_id="SEED-001",
            version=2,
        )
        state = CheckpointState(
            run_id="RUN-X",
            completed_stages=["concept_refinement"],
            next_stage_id="novel_spec_synthesis",
            artifacts={"ART-001": art},
        )
        mgr.save(state)
        loaded = mgr.load("RUN-X")
        assert loaded is not None
        loaded_art = loaded.artifacts["ART-001"]
        assert loaded_art.parent_artifact_id == "SEED-001"
        assert loaded_art.version == 2
        assert loaded_art.content["title"] == "Test Novel"
