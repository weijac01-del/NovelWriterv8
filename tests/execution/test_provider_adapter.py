"""Tests for the execution-level provider adapter."""

from __future__ import annotations

from novelwriter.ai.models import AILayerConfig, AIMode
from novelwriter.execution.provider_adapter import (
    ExecutionProviderAdapter,
    ExecutionProviderResult,
)


class TestExecutionProviderResult:
    """Tests for the normalised result model."""

    def test_default_values(self):
        result = ExecutionProviderResult()
        assert result.text == ""
        assert result.success is False
        assert result.error_message == ""

    def test_successful_result(self):
        result = ExecutionProviderResult(
            text="hello",
            provider_id="mock-ai",
            model_name="mock-v1",
            success=True,
        )
        assert result.success is True
        assert result.text == "hello"


class TestExecutionProviderAdapter:
    """Tests for the provider adapter wrapping AIExecutor."""

    def test_default_creates_mock_executor(self):
        adapter = ExecutionProviderAdapter()
        assert adapter.executor is not None

    def test_explicit_mock_config(self):
        config = AILayerConfig(mode=AIMode.mock)
        adapter = ExecutionProviderAdapter(config=config)
        assert adapter.executor.config.mode == AIMode.mock

    def test_execute_returns_normalised_result(self):
        adapter = ExecutionProviderAdapter()
        result = adapter.execute(
            system_message="You are a test assistant.",
            user_message="Write a test concept.",
            stage_name="concept_refinement",
            run_id="test-run",
        )
        assert isinstance(result, ExecutionProviderResult)
        assert result.success is True
        assert result.provider_id == "mock-ai"
        assert result.text != ""
        assert result.inference_record_id != ""
        assert result.latency_ms >= 0

    def test_execute_captures_provider_metadata(self):
        adapter = ExecutionProviderAdapter()
        result = adapter.execute(
            system_message="System.",
            user_message="User.",
            stage_name="drafting",
        )
        assert result.raw_metadata.get("status") in ("success", "fallback_used")

    def test_execute_with_custom_parameters(self):
        adapter = ExecutionProviderAdapter()
        result = adapter.execute(
            system_message="System.",
            user_message="User.",
            stage_name="planning",
            model_id="custom-model",
            temperature=0.5,
            max_tokens=2048,
        )
        assert result.success is True

    def test_provider_id_is_traced(self):
        adapter = ExecutionProviderAdapter()
        result = adapter.execute(
            system_message="S",
            user_message="U",
            stage_name="test",
        )
        assert result.provider_id != ""
        assert result.model_name != ""
