from __future__ import annotations

from novelwriter.golden_path import GoldenPathInput, GoldenPathResult, StageResult, StageStatus
from novelwriter.web.workflow_jobs import _semantic_stages


def _result_with_stages(stages: list[StageResult]) -> GoldenPathResult:
    return GoldenPathResult(
        run_id="GPRUN-TEST",
        input=GoldenPathInput(
            seed_idea="A mapmaker discovers roads that move at night.",
            title="Night Roads",
            genre="Fantasy",
            chapter_count=6,
            target_word_count=30000,
        ),
        stages=stages,
    )


def test_semantic_stages_use_real_pipeline_identifiers() -> None:
    result = _result_with_stages(
        [
            StageResult(stage="planning", status=StageStatus.success),
            StageResult(stage="drafting", status=StageStatus.success),
            StageResult(stage="continuity_update", status=StageStatus.success),
            StageResult(stage="qa_evaluation", status=StageStatus.success),
            StageResult(stage="revision", status=StageStatus.success),
            StageResult(stage="export", status=StageStatus.success),
        ]
    )

    semantic = {entry["id"]: entry for entry in _semantic_stages(result)}
    assert semantic["drafting"]["status"] == "completed"
    assert semantic["planning"]["status"] == "completed"
    assert semantic["export"]["status"] == "completed"
