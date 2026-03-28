"""Checkpoint manager for the execution layer.

Provides durable checkpoint persistence and resumption at stage boundaries.
Checkpoints are stored as JSON files for inspectability.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from novelwriter.execution.models import ArtifactRef, CheckpointState

logger = logging.getLogger(__name__)


class CheckpointManager:
    """Manages checkpoint persistence and resume for execution runs.

    Checkpoints are written as JSON to a configurable directory, one
    file per run. On resume, the checkpoint is loaded and the engine
    can continue from the last completed stage boundary.
    """

    def __init__(self, checkpoint_dir: Path | None = None) -> None:
        self._dir = checkpoint_dir or Path("pipeline/06_EXPORTS/execution_checkpoints")

    @property
    def checkpoint_dir(self) -> Path:
        return self._dir

    def save(self, state: CheckpointState) -> Path:
        """Persist a checkpoint to disk. Returns the written path."""
        self._dir.mkdir(parents=True, exist_ok=True)
        path = self._dir / f"{state.run_id}.checkpoint.json"
        data = state.model_dump(mode="json")
        path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        logger.debug("Checkpoint saved: %s", path)
        return path

    def load(self, run_id: str) -> CheckpointState | None:
        """Load a checkpoint from disk, or return None if not found."""
        path = self._dir / f"{run_id}.checkpoint.json"
        if not path.exists():
            return None
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            # Reconstruct ArtifactRef objects
            artifacts: dict[str, ArtifactRef] = {}
            for aid, adata in raw.get("artifacts", {}).items():
                artifacts[aid] = ArtifactRef(**adata)
            raw["artifacts"] = artifacts
            return CheckpointState(**raw)
        except Exception:
            logger.warning("Failed to load checkpoint for %s", run_id, exc_info=True)
            return None

    def delete(self, run_id: str) -> bool:
        """Delete a checkpoint file. Returns True if deleted."""
        path = self._dir / f"{run_id}.checkpoint.json"
        if path.exists():
            path.unlink()
            return True
        return False

    def list_checkpoints(self) -> list[str]:
        """Return run IDs that have persisted checkpoints."""
        if not self._dir.exists():
            return []
        return [
            p.stem.replace(".checkpoint", "")
            for p in sorted(self._dir.glob("*.checkpoint.json"))
        ]
