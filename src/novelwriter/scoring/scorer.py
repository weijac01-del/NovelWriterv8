"""Stage scorer: turns raw metric values into structured stage scores."""

from __future__ import annotations

from .metrics import (
    STAGE_METRICS,
    STAGE_THRESHOLDS,
    MetricScore,
    Stage,
    StageScoreResult,
)


class StageScorer:
    """Produces weighted ``StageScoreResult`` for any pipeline stage."""

    def __init__(self, custom_thresholds: dict[Stage, float] | None = None):
        self._thresholds = {**STAGE_THRESHOLDS, **(custom_thresholds or {})}

    def score(
        self,
        stage: Stage,
        raw_scores: dict[str, float],
        *,
        cost_usd: float | None = None,
        latency_ms: float | None = None,
        model_id: str | None = None,
        prompt_variant: str | None = None,
        rationales: dict[str, str] | None = None,
        metadata: dict | None = None,
    ) -> StageScoreResult:
        """Score a stage result.

        *raw_scores* maps metric_name → score (0..1).
        Missing metrics receive ``0.0``.
        """
        rationales = rationales or {}
        metric_defs = STAGE_METRICS.get(stage, [])
        metrics: list[MetricScore] = []
        for name, weight, _desc in metric_defs:
            val = raw_scores.get(name, 0.0)
            val = max(0.0, min(1.0, val))
            metrics.append(
                MetricScore(
                    name=name,
                    score=val,
                    weight=weight,
                    rationale=rationales.get(name, ""),
                )
            )
        overall = self._weighted_average(metrics)
        threshold = self._thresholds.get(stage, 0.60)
        return StageScoreResult(
            stage=stage,
            metrics=metrics,
            overall_score=round(overall, 4),
            passed=overall >= threshold,
            threshold=threshold,
            cost_usd=cost_usd,
            latency_ms=latency_ms,
            model_id=model_id,
            prompt_variant=prompt_variant,
            metadata=metadata or {},
        )

    @staticmethod
    def _weighted_average(metrics: list[MetricScore]) -> float:
        """Compute the weighted average across all metric scores."""
        total_weight = sum(m.weight for m in metrics)
        if total_weight == 0:
            return 0.0
        return sum(m.score * m.weight for m in metrics) / total_weight
