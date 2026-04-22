from __future__ import annotations

from novelwriter.ai.executor import AIExecutor
from novelwriter.ai.models import AILayerConfig, AIMode, StageConfig

from .conftest import guardrail_xfail


def test_real_mode_missing_prompt_is_not_silent_inline_fallback() -> None:
    # FIXED: real-mode now returns inference_failure instead of silently falling back to inline prompt
    from novelwriter.ai.models import InferenceStatus
    executor = AIExecutor(AILayerConfig(mode=AIMode.real, persist_records=False))

    record = executor.run_stage(
        StageConfig(
            stage_name="drafting",
            model_id="gpt-4o-mini",
            prompt_id="does-not-exist",
            fallback_to_mock=False,
        ),
        {"chapter_outline": "x"},
    )
    # Must fail explicitly, not silently fall back to inline prompt
    assert record.status == InferenceStatus.inference_failure
    assert "not registered" in str(record.error_message)


def test_mock_mode_missing_prompt_fails_explicitly() -> None:
    # TRUTHFULNESS: All modes fail explicitly on missing prompts (no split-brain inline fallback)
    executor = AIExecutor(AILayerConfig(mode=AIMode.mock, persist_records=False))
    try:
        executor._resolve_prompt("does-not-exist", "drafting", {"chapter_outline": "x"})
        assert False, "missing prompt must raise RuntimeError in all modes"
    except RuntimeError as exc:
        assert "not registered" in str(exc)
