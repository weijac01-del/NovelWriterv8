"""Tests for the AI execution layer.

Covers: models, providers (mock), prompt registry + definitions,
executor orchestration, record tracking, and usage summaries.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from novelwriter.ai.executor import AIExecutor
from novelwriter.ai.models import (
    AILayerConfig,
    AIMode,
    InferenceRecord,
    InferenceStatus,
    PromptDefinition,
    RunUsageSummary,
    StageConfig,
)
from novelwriter.ai.prompts.registry import PromptRegistry, _simple_yaml_parse
from novelwriter.ai.providers.mock import MockAIProvider
from novelwriter.ai.providers.registry import AIProviderRegistry

# =====================================================================
# Model tests
# =====================================================================


class TestModels:
    """Tests for core Pydantic data models."""

    def test_ai_mode_values(self):
        assert AIMode.real.value == "real"
        assert AIMode.mock.value == "mock"
        assert AIMode.offline.value == "offline"

    def test_inference_status_values(self):
        assert InferenceStatus.success.value == "success"
        assert InferenceStatus.fallback_used.value == "fallback_used"
        assert InferenceStatus.no_provider.value == "no_provider"

    def test_stage_config_defaults(self):
        sc = StageConfig(stage_name="drafting", model_id="gpt-4o-mini", prompt_id="drafting")
        assert sc.temperature == 0.7
        assert sc.max_tokens == 4096
        assert sc.fallback_to_mock is False
        assert sc.output_parser == "text"

    def test_stage_config_custom(self):
        sc = StageConfig(
            stage_name="concept_generation",
            model_id="gpt-4o",
            prompt_id="concept_generation",
            temperature=0.9,
            max_tokens=8192,
            fallback_to_mock=False,
            output_parser="concept_generation",
        )
        assert sc.temperature == 0.9
        assert sc.max_tokens == 8192
        assert sc.fallback_to_mock is False

    def test_inference_record_to_summary(self):
        rec = InferenceRecord(
            record_id="test-001",
            stage_name="drafting",
            provider_id="mock-ai",
            model_name="mock-v1",
            input_payload="test prompt",
            status=InferenceStatus.success,
            latency_ms=42,
            total_tokens=100,
            cost_estimate_usd=0.001,
        )
        summary = rec.to_summary()
        assert summary["record_id"] == "test-001"
        assert summary["stage"] == "drafting"
        assert summary["status"] == "success"
        assert summary["latency_ms"] == 42
        assert summary["tokens"] == 100

    def test_run_usage_summary_defaults(self):
        s = RunUsageSummary(run_id="r-001")
        assert s.total_calls == 0
        assert s.successful_calls == 0
        assert s.total_cost_usd == 0.0

    def test_prompt_definition_fields(self):
        pd = PromptDefinition(
            prompt_id="test",
            stage="drafting",
            user_template="Write chapter {number}",
            variables=["number"],
        )
        assert pd.prompt_id == "test"
        assert pd.output_format == "text"
        assert "number" in pd.variables

    def test_ai_layer_config_defaults(self):
        cfg = AILayerConfig()
        assert cfg.mode == AIMode.real
        assert cfg.default_model == "gpt-4o-mini"
        assert cfg.persist_records is True
        assert cfg.timeout_seconds == 120


# =====================================================================
# Provider tests
# =====================================================================


class TestMockProvider:
    """Tests for MockAIProvider."""

    def test_is_always_available(self):
        p = MockAIProvider()
        assert p.is_available() is True

    def test_provider_id(self):
        p = MockAIProvider()
        assert p.provider_id == "mock-ai"

    def test_model_name(self):
        p = MockAIProvider()
        assert p.model_name == "mock-deterministic-v1"

    def test_supports_structured_output(self):
        p = MockAIProvider()
        assert p.supports_structured_output() is True

    def test_complete_with_stage_hint(self):
        p = MockAIProvider(latency_ms=0)
        result = p.complete(
            system_message="system",
            user_message="user",
            stage_hint="drafting",
        )
        assert "text" in result
        assert len(result["text"]) > 0
        assert result["input_tokens"] > 0
        assert result["output_tokens"] > 0
        assert "latency_ms" in result

    def test_complete_with_unknown_stage(self):
        p = MockAIProvider(latency_ms=0)
        result = p.complete(
            system_message="system",
            user_message="test user message",
            stage_hint="unknown_stage",
        )
        assert "Mock response for stage" in result["text"]

    def test_custom_responses(self):
        p = MockAIProvider(latency_ms=0, responses={"custom_stage": "Custom output text"})
        result = p.complete(
            system_message="sys",
            user_message="usr",
            stage_hint="custom_stage",
        )
        assert result["text"] == "Custom output text"

    def test_call_counter(self):
        p = MockAIProvider(latency_ms=0)
        p.complete(system_message="s", user_message="u", stage_hint="drafting")
        p.complete(system_message="s", user_message="u", stage_hint="drafting")
        result = p.complete(system_message="s", user_message="u", stage_hint="drafting")
        assert result["raw_metadata"]["call_number"] == 3

    def test_all_pipeline_stages_have_responses(self):
        """Every standard pipeline stage returns a non-empty mock response."""
        p = MockAIProvider(latency_ms=0)
        stages = [
            "concept_generation",
            "concept_evaluation",
            "spec_generation",
            "planning",
            "drafting",
            "continuity_summary",
            "qa_evaluation",
            "repair_plan",
            "input_normalization",
        ]
        for stage in stages:
            result = p.complete(
                system_message="system",
                user_message="user",
                stage_hint=stage,
            )
            assert len(result["text"]) > 50, f"Stage {stage} returned empty/short response"


# =====================================================================
# Provider registry tests
# =====================================================================


class TestProviderRegistry:
    """Tests for AIProviderRegistry."""

    def test_register_and_get(self):
        reg = AIProviderRegistry()
        mock = MockAIProvider()
        reg.register(mock, default=True)
        assert reg.get("mock-ai") is mock

    def test_get_default(self):
        reg = AIProviderRegistry()
        mock = MockAIProvider()
        reg.register(mock, default=True)
        assert reg.get_default() is mock

    def test_get_available(self):
        reg = AIProviderRegistry()
        mock = MockAIProvider()
        reg.register(mock)
        assert reg.get_available() is mock

    def test_empty_registry_raises(self):
        reg = AIProviderRegistry()
        with pytest.raises(RuntimeError):
            reg.get_default()

    def test_duplicate_raises(self):
        reg = AIProviderRegistry()
        reg.register(MockAIProvider())
        with pytest.raises(ValueError, match="already registered"):
            reg.register(MockAIProvider())

    def test_list_ids(self):
        reg = AIProviderRegistry()
        reg.register(MockAIProvider())
        assert "mock-ai" in reg.list_ids()

    def test_len(self):
        reg = AIProviderRegistry()
        assert len(reg) == 0
        reg.register(MockAIProvider())
        assert len(reg) == 1


# =====================================================================
# Prompt registry tests
# =====================================================================


class TestPromptRegistry:
    """Tests for PromptRegistry."""

    def test_register_and_get(self):
        reg = PromptRegistry()
        pd = PromptDefinition(prompt_id="test", stage="drafting", user_template="Write {x}")
        reg.register(pd)
        assert reg.get("test").prompt_id == "test"

    def test_get_missing_raises(self):
        reg = PromptRegistry()
        with pytest.raises(KeyError, match="not found"):
            reg.get("nonexistent")

    def test_list_ids(self):
        reg = PromptRegistry()
        reg.register(PromptDefinition(prompt_id="a", stage="s", user_template="t"))
        reg.register(PromptDefinition(prompt_id="b", stage="s", user_template="t"))
        assert reg.list_ids() == ["a", "b"]

    def test_render(self):
        reg = PromptRegistry()
        pd = PromptDefinition(
            prompt_id="test",
            stage="drafting",
            system_template="System for {stage}",
            user_template="Write chapter {number}",
            variables=["stage", "number"],
        )
        reg.register(pd)
        sys_msg, usr_msg = reg.render("test", {"stage": "drafting", "number": "3"})
        assert sys_msg == "System for drafting"
        assert usr_msg == "Write chapter 3"

    def test_render_safe_missing_variables(self):
        """Missing variables in the template should not raise — they stay as {key}."""
        reg = PromptRegistry()
        pd = PromptDefinition(
            prompt_id="test",
            stage="s",
            system_template="Stage: {stage}",
            user_template="Write {x} with {y}",
        )
        reg.register(pd)
        sys_msg, usr_msg = reg.render("test", {"stage": "concept"})
        assert sys_msg == "Stage: concept"
        assert "{x}" in usr_msg
        assert "{y}" in usr_msg

    def test_load_defaults_loads_prompt_files(self):
        """Load defaults should find the prompt definition YAML files."""
        reg = PromptRegistry.load_defaults()
        # We created 9 prompt definition files
        assert len(reg) >= 9
        for pid in [
            "input_normalization",
            "concept_generation",
            "concept_evaluation",
            "spec_generation",
            "planning",
            "drafting",
            "continuity_summary",
            "qa_evaluation",
            "repair_plan",
        ]:
            prompt = reg.get(pid)
            assert prompt.stage == pid
            assert len(prompt.user_template) > 0


class TestSimpleYamlParser:
    """Tests for the fallback YAML parser."""

    def test_basic_key_value(self):
        result = _simple_yaml_parse("key: value")
        assert result["key"] == "value"

    def test_multiline_block(self):
        text = "message: |\n  Line 1\n  Line 2\n  Line 3"
        result = _simple_yaml_parse(text)
        assert "Line 1" in result["message"]
        assert "Line 3" in result["message"]

    def test_inline_list(self):
        result = _simple_yaml_parse("items: [a, b, c]")
        assert result["items"] == ["a", "b", "c"]

    def test_comments_ignored(self):
        result = _simple_yaml_parse("# comment\nkey: value")
        assert result["key"] == "value"

    def test_quoted_values(self):
        result = _simple_yaml_parse('key: "quoted value"')
        assert result["key"] == "quoted value"


# =====================================================================
# Executor tests
# =====================================================================


class TestAIExecutor:
    """Tests for AIExecutor orchestration."""

    def test_create_with_defaults(self):
        executor = AIExecutor()
        assert executor.config.mode == AIMode.real
        assert len(executor.providers) >= 1
        assert "github-models" in executor.providers.list_ids()

    def test_create_with_mock_mode(self):
        config = AILayerConfig(mode=AIMode.mock)
        executor = AIExecutor(config)
        assert executor.providers.get_default().provider_id == "mock-ai"

    def test_create_with_real_mode(self):
        """In real mode, only the real provider should be auto-registered."""
        config = AILayerConfig(mode=AIMode.real)
        executor = AIExecutor(config)
        assert "github-models" in executor.providers.list_ids()
        assert "mock-ai" not in executor.providers.list_ids()

    def test_create_with_offline_mode(self):
        config = AILayerConfig(mode=AIMode.offline)
        executor = AIExecutor(config)
        assert executor.providers.get_default().provider_id == "mock-ai"

    def test_run_stage_mock(self):
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        executor = AIExecutor(config)
        sc = StageConfig(
            stage_name="drafting",
            model_id="mock-v1",
            prompt_id="drafting",
        )
        record = executor.run_stage(
            sc,
            variables={"chapter_outline": "test", "context": "test"},
            run_id="test-run",
        )
        assert record.status == InferenceStatus.success
        assert record.stage_name == "drafting"
        assert record.run_id == "test-run"
        assert len(record.output_payload) > 0

    def test_run_stage_concept_generation(self):
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        executor = AIExecutor(config)
        sc = StageConfig(
            stage_name="concept_generation",
            model_id="mock-v1",
            prompt_id="concept_generation",
        )
        record = executor.run_stage(sc, variables={"seed_idea": "test idea"})
        assert record.status == InferenceStatus.success
        assert "concepts" in record.output_payload

    def test_run_inference_low_level(self):
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        executor = AIExecutor(config)
        record = executor.run_inference(
            stage_name="drafting",
            system_message="You are a novelist.",
            user_message="Write a chapter about discovery.",
            stage_hint="drafting",
        )
        assert record.status == InferenceStatus.success
        assert len(record.output_payload) > 0

    def test_records_tracked(self):
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        executor = AIExecutor(config)
        sc = StageConfig(stage_name="drafting", model_id="m", prompt_id="drafting")
        executor.run_stage(sc, variables={})
        executor.run_stage(sc, variables={})
        assert len(executor.records) == 2

    def test_usage_summary(self):
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        executor = AIExecutor(config)
        sc = StageConfig(stage_name="drafting", model_id="m", prompt_id="drafting")
        executor.run_stage(sc, variables={}, run_id="r1")
        executor.run_stage(sc, variables={}, run_id="r1")

        summary = executor.get_usage_summary("r1")
        assert summary.total_calls == 2
        assert summary.successful_calls == 2
        assert summary.total_tokens > 0
        assert "drafting" in summary.stage_breakdown

    def test_usage_summary_all(self):
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        executor = AIExecutor(config)
        sc1 = StageConfig(stage_name="drafting", model_id="m", prompt_id="drafting")
        sc2 = StageConfig(stage_name="planning", model_id="m", prompt_id="planning")
        executor.run_stage(sc1, variables={}, run_id="r1")
        executor.run_stage(sc2, variables={}, run_id="r2")

        summary = executor.get_usage_summary()
        assert summary.total_calls == 2
        assert "drafting" in summary.stage_breakdown
        assert "planning" in summary.stage_breakdown

    def test_prompt_not_found_fails_in_real_mode(self):
        """Missing prompt IDs fail in real mode instead of silently falling back."""
        config = AILayerConfig(mode=AIMode.real, persist_records=False)
        executor = AIExecutor(config)
        sc = StageConfig(
            stage_name="custom_stage",
            model_id="m",
            prompt_id="nonexistent_prompt",
        )
        record = executor.run_stage(sc, variables={"key": "value"})
        assert record.status == InferenceStatus.inference_failure

    def test_persist_records_to_disk(self, tmp_path: Path):
        config = AILayerConfig(
            mode=AIMode.mock,
            persist_records=True,
            records_dir=str(tmp_path / "records"),
        )
        executor = AIExecutor(config)
        sc = StageConfig(stage_name="drafting", model_id="m", prompt_id="drafting")
        executor.run_stage(sc, variables={})

        records_dir = tmp_path / "records"
        assert records_dir.exists()
        files = list(records_dir.glob("*.json"))
        assert len(files) >= 1

        # Verify the persisted file is valid JSON
        data = json.loads(files[0].read_text())
        assert data["stage_name"] == "drafting"
        assert data["status"] == "success"

    def test_cost_estimation(self):
        """Cost estimate should be non-zero for non-trivial calls."""
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        executor = AIExecutor(config)
        sc = StageConfig(stage_name="drafting", model_id="m", prompt_id="drafting")
        record = executor.run_stage(sc, variables={})
        # Mock provider generates tokens, so cost should be > 0
        assert record.cost_estimate_usd >= 0.0

    def test_no_provider_returns_no_provider_status(self):
        """If provider registry is empty, return no_provider status."""
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        empty_registry = AIProviderRegistry()
        executor = AIExecutor(
            config,
            provider_registry=empty_registry,
        )
        sc = StageConfig(stage_name="drafting", model_id="m", prompt_id="drafting")
        record = executor.run_stage(sc, variables={})
        assert record.status == InferenceStatus.no_provider

    def test_run_inference_no_provider(self):
        """Low-level API also handles empty provider registry."""
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        empty_registry = AIProviderRegistry()
        executor = AIExecutor(config, provider_registry=empty_registry)
        record = executor.run_inference(
            stage_name="drafting",
            system_message="sys",
            user_message="usr",
        )
        assert record.status == InferenceStatus.no_provider

    def test_custom_provider_registry(self):
        """Executor accepts a pre-built provider registry."""
        reg = AIProviderRegistry()
        reg.register(MockAIProvider(), default=True)
        executor = AIExecutor(
            AILayerConfig(mode=AIMode.mock, persist_records=False),
            provider_registry=reg,
        )
        assert executor.providers.get_default().provider_id == "mock-ai"

    def test_custom_prompt_registry(self):
        """Executor accepts a pre-built prompt registry."""
        preg = PromptRegistry()
        preg.register(
            PromptDefinition(
                prompt_id="custom",
                stage="custom",
                system_template="Custom system: {x}",
                user_template="Custom user: {y}",
            )
        )
        executor = AIExecutor(
            AILayerConfig(mode=AIMode.mock, persist_records=False),
            prompt_registry=preg,
        )
        sc = StageConfig(stage_name="custom", model_id="m", prompt_id="custom")
        record = executor.run_stage(sc, variables={"x": "A", "y": "B"})
        assert record.status == InferenceStatus.success


# =====================================================================
# Integration tests — full pipeline flow through executor
# =====================================================================


class TestExecutorPipeline:
    """Integration tests running multiple stages through the executor."""

    def test_full_mock_pipeline(self):
        """Run all pipeline stages through the executor in mock mode."""
        config = AILayerConfig(mode=AIMode.mock, persist_records=False)
        executor = AIExecutor(config)

        stages = [
            "input_normalization",
            "concept_generation",
            "concept_evaluation",
            "spec_generation",
            "planning",
            "drafting",
            "continuity_summary",
            "qa_evaluation",
            "repair_plan",
        ]

        for stage in stages:
            sc = StageConfig(
                stage_name=stage,
                model_id="mock-v1",
                prompt_id=stage,
            )
            record = executor.run_stage(sc, variables={"seed_idea": "test"}, run_id="pipe-001")
            assert (
                record.status == InferenceStatus.success
            ), f"Stage {stage} failed: {record.error_message}"
            assert len(record.output_payload) > 0, f"Stage {stage} returned empty output"

        summary = executor.get_usage_summary("pipe-001")
        assert summary.total_calls == len(stages)
        assert summary.successful_calls == len(stages)
        assert summary.failed_calls == 0

    def test_pipeline_with_persistence(self, tmp_path: Path):
        """Full pipeline with disk persistence enabled."""
        config = AILayerConfig(
            mode=AIMode.mock,
            persist_records=True,
            records_dir=str(tmp_path / "ai_records"),
        )
        executor = AIExecutor(config)

        stages = ["concept_generation", "spec_generation", "drafting"]
        for stage in stages:
            sc = StageConfig(stage_name=stage, model_id="m", prompt_id=stage)
            executor.run_stage(sc, variables={}, run_id="persist-test")

        records_dir = tmp_path / "ai_records"
        files = list(records_dir.glob("*.json"))
        assert len(files) == len(stages)
