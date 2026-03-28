"""Core data models for the execution subsystem.

Every execution concept is an explicit, inspectable data structure:
- ExecutionRun: a traceable run through one or more stages
- StageOutcome: the result of executing one stage
- ArtifactRef: a pointer to an artifact with lineage metadata
- CheckpointState: resumable state at a stage boundary
- RegenerationRequest: bounded request to regenerate a specific artifact
"""

from __future__ import annotations

import secrets
from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


def _make_run_id() -> str:
    return f"EXEC-{secrets.token_hex(4).upper()}"


def _now_iso() -> str:
    return datetime.now(tz=UTC).isoformat()


class RunStatus(str, Enum):
    """Lifecycle status of an execution run."""

    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
    paused = "paused"
    cancelled = "cancelled"


class ArtifactRef(BaseModel):
    """A reference to an artifact with lineage metadata."""

    model_config = ConfigDict(extra="forbid")

    artifact_id: str = Field(description="Unique artifact identifier.")
    artifact_type: str = Field(description="Type of the artifact.")
    stage_id: str = Field(default="", description="Stage that produced this artifact.")
    run_id: str = Field(default="", description="Run that produced this artifact.")
    content: dict[str, Any] = Field(
        default_factory=dict,
        description="Artifact content as a structured dict.",
    )
    parent_artifact_id: str = Field(
        default="",
        description="ID of the artifact this was derived from (for lineage).",
    )
    version: int = Field(default=1, description="Version counter for regeneration tracking.")
    created_at: str = Field(default_factory=_now_iso, description="ISO 8601 creation timestamp.")


class StageOutcome(BaseModel):
    """Result of executing a single stage within a run."""

    model_config = ConfigDict(extra="forbid")

    stage_id: str = Field(description="Stage that was executed.")
    status: RunStatus = Field(description="Outcome status.")
    started_at: str = Field(default_factory=_now_iso, description="Start timestamp.")
    completed_at: str = Field(default="", description="Completion timestamp.")
    duration_ms: int = Field(default=0, description="Execution duration in ms.")
    input_artifact_ids: list[str] = Field(
        default_factory=list, description="IDs of input artifacts."
    )
    output_artifact_ids: list[str] = Field(
        default_factory=list, description="IDs of produced artifacts."
    )
    provider_id: str = Field(default="", description="Provider that executed this stage.")
    model_name: str = Field(default="", description="Model used for generation.")
    inference_record_id: str = Field(
        default="", description="Link to the underlying inference record."
    )
    error_message: str = Field(default="", description="Error details if failed.")
    retry_count: int = Field(default=0, description="Number of retries attempted.")


class CheckpointState(BaseModel):
    """Resumable state captured at a stage boundary."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(description="Run this checkpoint belongs to.")
    completed_stages: list[str] = Field(
        default_factory=list, description="Stages completed so far."
    )
    next_stage_id: str = Field(default="", description="Next stage to execute.")
    artifacts: dict[str, ArtifactRef] = Field(
        default_factory=dict,
        description="All artifacts produced so far, keyed by artifact ID.",
    )
    paused_at: str = Field(default_factory=_now_iso, description="When the run was paused.")
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata for resume context.",
    )

    def is_complete(self, all_stages: list[str]) -> bool:
        """Return True if all stages in the chain have been completed."""
        return set(all_stages).issubset(set(self.completed_stages))


class RegenerationRequest(BaseModel):
    """Bounded request to regenerate a specific artifact or stage output."""

    model_config = ConfigDict(extra="forbid")

    target_artifact_id: str = Field(
        description="ID of the artifact to regenerate."
    )
    target_stage_id: str = Field(
        description="Stage that originally produced the artifact."
    )
    reason: str = Field(default="", description="Why regeneration is requested.")
    preserve_original: bool = Field(
        default=True,
        description="Whether to keep the original artifact (non-destructive default).",
    )


class ExecutionRun(BaseModel):
    """A structured execution run through one or more stages.

    Captures full traceability: what went in, what came out,
    which provider/model was used, and the checkpoint/resume state.
    """

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(default_factory=_make_run_id, description="Unique run identifier.")
    status: RunStatus = Field(default=RunStatus.pending, description="Current run status.")
    stage_chain: list[str] = Field(
        default_factory=list,
        description="Ordered list of stage IDs to execute.",
    )
    stage_outcomes: list[StageOutcome] = Field(
        default_factory=list, description="Results of each completed stage."
    )
    source_artifacts: dict[str, ArtifactRef] = Field(
        default_factory=dict,
        description="Input artifacts keyed by artifact ID.",
    )
    produced_artifacts: dict[str, ArtifactRef] = Field(
        default_factory=dict,
        description="Output artifacts keyed by artifact ID.",
    )
    checkpoint: CheckpointState | None = Field(
        default=None, description="Checkpoint state for resumability."
    )
    provider_id: str = Field(default="", description="Primary provider used.")
    model_name: str = Field(default="", description="Primary model used.")
    created_at: str = Field(default_factory=_now_iso, description="Run creation timestamp.")
    completed_at: str = Field(default="", description="Run completion timestamp.")
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional run metadata."
    )

    def to_evidence(self) -> dict[str, Any]:
        """Export the full run as an inspectable evidence dict."""
        return {
            "run_id": self.run_id,
            "status": self.status.value,
            "stage_chain": self.stage_chain,
            "stage_outcomes": [o.model_dump() for o in self.stage_outcomes],
            "source_artifact_ids": list(self.source_artifacts.keys()),
            "produced_artifact_ids": list(self.produced_artifacts.keys()),
            "provider_id": self.provider_id,
            "model_name": self.model_name,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
            "metadata": self.metadata,
        }
