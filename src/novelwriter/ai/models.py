"""Core data models for the AI execution layer."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AIMode(StrEnum):
    """Execution mode for the AI layer."""

    real = "real"
    mock = "mock"
    offline = "offline"


class InferenceStatus(StrEnum):
    """Outcome of a single inference call."""

    success = "success"
    provider_auth_failure = "provider_auth_failure"
    inference_failure = "inference_failure"
    parsing_failure = "parsing_failure"
    schema_failure = "schema_failure"
    timeout = "timeout"
    no_provider = "no_provider"
    fallback_used = "fallback_used"


class StageConfig(BaseModel):
    """Configuration for a single pipeline stage's AI call."""

    model_config = ConfigDict(extra="forbid")

    stage_name: str = Field(description="Pipeline stage identifier.")
    model_id: str = Field(description="Model to use for this stage.")
    prompt_id: str = Field(description="Prompt definition identifier.")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, ge=1)
    top_p: float = Field(default=1.0, ge=0.0, le=1.0)
    fallback_to_mock: bool = Field(
        default=False,
        description="Whether to fall back to mock provider on failure.",
    )
    output_parser: str = Field(
        default="text",
        description="Parser to apply to model output (e.g. 'concept_generation', 'json').",
    )


class InferenceRecord(BaseModel):
    """Structured record of a single AI inference call.

    Every AI call produces one of these, capturing the full context
    for later inspection, debugging, and cost analysis.
    """

    model_config = ConfigDict(extra="forbid")

    record_id: str = Field(description="Unique record identifier.")
    run_id: str = Field(default="", description="Parent run linkage.")
    stage_name: str = Field(description="Pipeline stage that triggered this call.")
    provider_id: str = Field(description="Provider that handled the call.")
    model_name: str = Field(description="Model used for generation.")
    prompt_id: str = Field(default="", description="Prompt definition identifier.")
    prompt_version: str = Field(default="v1.0", description="Prompt version.")
    input_payload: str = Field(description="The rendered prompt sent to the model.")
    output_payload: str = Field(default="", description="Raw model response text.")
    parsed_result: dict[str, Any] | None = Field(
        default=None,
        description="Structured parsed output if parsing succeeded.",
    )
    status: InferenceStatus = Field(description="Outcome of this call.")
    error_message: str | None = Field(default=None, description="Error details if failed.")
    latency_ms: int = Field(default=0, description="Wall-clock latency in milliseconds.")
    input_tokens: int = Field(default=0, description="Tokens in the prompt.")
    output_tokens: int = Field(default=0, description="Tokens in the response.")
    total_tokens: int = Field(default=0, description="Total tokens consumed.")
    cost_estimate_usd: float = Field(default=0.0, description="Estimated cost in USD.")
    audit_persisted: bool = Field(
        default=True,
        description="Whether inference audit record persistence completed successfully.",
    )
    audit_persistence_error: str | None = Field(
        default=None,
        description="Persistence failure detail when audit_persisted is false.",
    )
    timestamp: str = Field(
        default_factory=lambda: datetime.now(tz=UTC).isoformat(),
        description="ISO 8601 timestamp.",
    )

    def to_summary(self) -> dict[str, Any]:
        """Return a compact summary dict for logging/display."""
        return {
            "record_id": self.record_id,
            "stage": self.stage_name,
            "model": self.model_name,
            "status": self.status.value,
            "latency_ms": self.latency_ms,
            "tokens": self.total_tokens,
            "cost_usd": self.cost_estimate_usd,
        }


class RunUsageSummary(BaseModel):
    """Aggregate cost/token/latency accounting for a pipeline run."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(description="Pipeline run identifier.")
    total_calls: int = Field(default=0)
    successful_calls: int = Field(default=0)
    failed_calls: int = Field(default=0)
    total_input_tokens: int = Field(default=0)
    total_output_tokens: int = Field(default=0)
    total_tokens: int = Field(default=0)
    total_latency_ms: int = Field(default=0)
    total_cost_usd: float = Field(default=0.0)
    stage_breakdown: dict[str, dict[str, Any]] = Field(default_factory=dict)


class PromptDefinition(BaseModel):
    """A repo-native prompt definition loaded from YAML."""

    model_config = ConfigDict(extra="forbid")

    prompt_id: str = Field(description="Unique prompt identifier.")
    version: str = Field(default="v1.0", description="Prompt version.")
    stage: str = Field(description="Pipeline stage this prompt serves.")
    description: str = Field(default="", description="Human-readable description.")
    system_template: str = Field(
        default="",
        description="System message template (supports {variable} interpolation).",
    )
    user_template: str = Field(
        description="User message template (supports {variable} interpolation).",
    )
    output_format: str = Field(
        default="text",
        description="Expected output format hint (text, json, structured).",
    )
    variables: list[str] = Field(
        default_factory=list,
        description="List of variable names expected in the template.",
    )


class AILayerConfig(BaseModel):
    """Top-level configuration for the AI execution layer."""

    model_config = ConfigDict(extra="forbid")

    mode: AIMode = Field(default=AIMode.real, description="Execution mode.")
    default_model: str = Field(
        default="gpt-4o-mini",
        description="Default model when stage config does not specify one.",
    )
    github_token_env: str = Field(
        default="GITHUB_TOKEN",
        description="Environment variable name for GitHub Models auth token.",
    )
    api_base_url: str = Field(
        default="https://models.inference.ai.azure.com",
        description="Base URL for GitHub Models API.",
    )
    persist_records: bool = Field(
        default=True,
        description="Whether to persist inference records to disk.",
    )
    records_dir: str = Field(
        default="pipeline/06_EXPORTS/inference_records",
        description="Directory for persisted inference records.",
    )
    timeout_seconds: int = Field(default=120, ge=1)
    max_retries: int = Field(default=2, ge=0)
