from __future__ import annotations

from novelwriter.ai.executor import AIExecutor
from novelwriter.ai.models import AILayerConfig, AIMode, InferenceStatus, StageConfig
from novelwriter.ai.providers.base import AIProvider
from novelwriter.ai.providers.mock import MockAIProvider
from novelwriter.ai.providers.registry import AIProviderRegistry

from .conftest import guardrail_xfail


class _FailingProvider(AIProvider):
    @property
    def provider_id(self) -> str:
        return "real-fail"

    @property
    def model_name(self) -> str:
        return "failing-model"

    def complete(self, **kwargs):
        raise RuntimeError("provider auth failure")

    def is_available(self) -> bool:
        return True


@guardrail_xfail(
    tracker_id="AI_REAL_FALLBACK_SILENT_SUCCESS",
    file_ref="src/novelwriter/ai/executor.py:281",
    reason="fallback_used is currently counted as ordinary success in run usage summaries",
)
def test_real_mode_fallback_is_not_counted_as_ordinary_success() -> None:
    registry = AIProviderRegistry()
    registry.register(_FailingProvider(), default=True)
    registry.register(MockAIProvider())
    executor = AIExecutor(
        AILayerConfig(mode=AIMode.real, persist_records=False),
        provider_registry=registry,
    )

    record = executor.run_stage(
        StageConfig(stage_name="drafting", model_id="x", prompt_id="drafting", fallback_to_mock=True),
        {"chapter_outline": "x"},
    )
    assert record.status == InferenceStatus.fallback_used

    summary = executor.get_usage_summary()
    assert summary.successful_calls == 0
    assert summary.failed_calls >= 1


def test_real_mode_failure_is_retained_when_fallback_disabled() -> None:
    registry = AIProviderRegistry()
    registry.register(_FailingProvider(), default=True)
    registry.register(MockAIProvider())
    executor = AIExecutor(
        AILayerConfig(mode=AIMode.real, persist_records=False),
        provider_registry=registry,
    )

    record = executor.run_stage(
        StageConfig(stage_name="drafting", model_id="x", prompt_id="drafting", fallback_to_mock=False),
        {"chapter_outline": "x"},
    )

    assert record.status in {InferenceStatus.provider_auth_failure, InferenceStatus.inference_failure}
