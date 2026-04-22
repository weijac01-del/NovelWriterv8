from __future__ import annotations

from novelwriter.ai.executor import AIExecutor
from novelwriter.ai.models import AILayerConfig, AIMode, StageConfig

from .conftest import guardrail_xfail


@guardrail_xfail(
    tracker_id="PROMPT_REAL_MODE_INLINE_FALLBACK",
    file_ref="src/novelwriter/ai/executor.py:334",
    reason="real-mode production path silently falls back to inline prompt when prompt ID is missing",
)
def test_real_mode_missing_prompt_is_not_silent_inline_fallback() -> None:
    executor = AIExecutor(AILayerConfig(mode=AIMode.real, persist_records=False))

    try:
        executor.run_stage(
            StageConfig(
                stage_name="drafting",
                model_id="gpt-4o-mini",
                prompt_id="does-not-exist",
                fallback_to_mock=False,
            ),
            {"chapter_outline": "x"},
        )
    except KeyError:
        return

    assert False, "real-mode missing prompt must not silently resolve to inline prompt"


def test_mock_mode_missing_prompt_can_use_inline_fallback() -> None:
    executor = AIExecutor(AILayerConfig(mode=AIMode.mock, persist_records=False))
    system, user = executor._resolve_prompt("does-not-exist", "drafting", {"chapter_outline": "x"})
    assert system
    assert "chapter_outline" in user
