"""Execution-level provider adapter.

Wraps the existing ``novelwriter.ai`` provider infrastructure to
present a clean interface for the execution engine.  No provider-specific
assumptions leak into stage logic — the adapter normalises every result
into an ``ExecutionProviderResult``.
"""

from __future__ import annotations

import time
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from novelwriter.ai.models import AILayerConfig, AIMode, InferenceRecord, StageConfig
from novelwriter.ai.executor import AIExecutor


class ExecutionProviderResult(BaseModel):
    """Normalised result from an execution provider call."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(default="", description="Generated text.")
    provider_id: str = Field(default="", description="Provider that handled the call.")
    model_name: str = Field(default="", description="Model used.")
    inference_record_id: str = Field(default="", description="Underlying inference record ID.")
    latency_ms: int = Field(default=0, description="Wall-clock latency in ms.")
    input_tokens: int = Field(default=0)
    output_tokens: int = Field(default=0)
    success: bool = Field(default=False, description="Whether the call succeeded.")
    error_message: str = Field(default="", description="Error details if failed.")
    raw_metadata: dict[str, Any] = Field(default_factory=dict)


class ExecutionProviderAdapter:
    """Adapts the AI layer for use by the execution engine.

    This adapter creates or wraps an ``AIExecutor`` and translates
    between the execution layer's needs and the AI layer's interface.
    The adapter ensures that:

    - No provider-specific logic leaks into stage execution.
    - Every result is normalised into ``ExecutionProviderResult``.
    - Provider/model metadata is always captured.
    """

    def __init__(
        self,
        *,
        ai_executor: AIExecutor | None = None,
        config: AILayerConfig | None = None,
    ) -> None:
        if ai_executor is not None:
            self._executor = ai_executor
        else:
            self._executor = AIExecutor(config or AILayerConfig(mode=AIMode.mock))

    @property
    def executor(self) -> AIExecutor:
        return self._executor

    def execute(
        self,
        *,
        system_message: str,
        user_message: str,
        stage_name: str,
        model_id: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        run_id: str = "",
    ) -> ExecutionProviderResult:
        """Execute an inference call and return a normalised result."""
        start = time.monotonic()
        try:
            record: InferenceRecord = self._executor.run_inference(
                stage_name=stage_name,
                system_message=system_message,
                user_message=user_message,
                model_id=model_id,
                temperature=temperature,
                max_tokens=max_tokens,
                run_id=run_id,
                stage_hint=stage_name,
            )
            elapsed = int((time.monotonic() - start) * 1000)
            success = record.status.value in ("success", "fallback_used")
            return ExecutionProviderResult(
                text=record.output_payload,
                provider_id=record.provider_id,
                model_name=record.model_name,
                inference_record_id=record.record_id,
                latency_ms=elapsed,
                input_tokens=record.input_tokens,
                output_tokens=record.output_tokens,
                success=success,
                error_message=record.error_message or "",
                raw_metadata={"status": record.status.value},
            )
        except Exception as exc:
            elapsed = int((time.monotonic() - start) * 1000)
            return ExecutionProviderResult(
                success=False,
                error_message=str(exc),
                latency_ms=elapsed,
            )
