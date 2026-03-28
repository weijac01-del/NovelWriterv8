"""Artifact contracts and stage definitions for the execution layer.

Every execution stage declares:
- input artifact contract  (what it requires)
- output artifact contract (what it produces)
- prompt template reference
- validation hook
- checkpoint metadata
"""

from __future__ import annotations

from typing import Any, Callable

from pydantic import BaseModel, ConfigDict, Field


class ArtifactContract(BaseModel):
    """Declares the shape of artifacts flowing into or out of a stage."""

    model_config = ConfigDict(extra="forbid")

    artifact_type: str = Field(description="Artifact type identifier (e.g. 'seed_packet').")
    required_fields: list[str] = Field(
        default_factory=list,
        description="Top-level keys that must be present in the artifact dict.",
    )
    description: str = Field(default="", description="Human-readable description.")

    def validate_artifact(self, artifact: dict[str, Any]) -> list[str]:
        """Return a list of missing required fields (empty = valid)."""
        return [f for f in self.required_fields if f not in artifact]


class StageContract(BaseModel):
    """Full contract for a single execution stage.

    Captures everything needed to drive one stage: what goes in,
    what comes out, which prompt template to use, and how to
    validate the result.
    """

    model_config = ConfigDict(extra="forbid", arbitrary_types_allowed=True)

    stage_id: str = Field(description="Unique stage identifier.")
    display_name: str = Field(description="Human-readable stage name.")
    description: str = Field(default="", description="What this stage does.")
    input_contract: ArtifactContract = Field(
        description="Declares the input artifact shape."
    )
    output_contract: ArtifactContract = Field(
        description="Declares the output artifact shape."
    )
    prompt_template_id: str = Field(
        description="Prompt registry key for this stage's template."
    )
    checkpoint_label: str = Field(
        default="",
        description="Label used for checkpoint persistence (defaults to stage_id).",
    )
    max_retries: int = Field(
        default=2, ge=0, description="Maximum retry attempts for this stage."
    )
    timeout_seconds: int = Field(
        default=120, ge=1, description="Timeout for this stage's execution."
    )

    def effective_checkpoint_label(self) -> str:
        """Return the checkpoint label, defaulting to stage_id."""
        return self.checkpoint_label or self.stage_id
