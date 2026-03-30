"""Stage-level scorecards for NovelWriter Model Lab.

Produces per-stage scorecards that answer: quality, pass/fail, cost,
latency, confidence, and best prompt/model pair.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from novelwriter.scoring.metrics import Stage


class StageRecommendation(BaseModel):
    """Best-known prompt/model pair for a stage."""

    stage: Stage
    best_model: str | None = None
    best_prompt: str | None = None
    quality_score: float = 0.0
    cost_usd: float | None = None
    latency_ms: float | None = None
    confidence: str = "low"


class StageScorecard(BaseModel):
    """Comprehensive scorecard for a single stage."""

    stage: Stage
    quality_score: float
    passed: bool
    cost_usd: float | None = None
    latency_ms: float | None = None
    confidence: str = "low"
    sample_size: int = 0
    recommendation: StageRecommendation | None = None
    notes: list[str] = Field(default_factory=list)


class ScorecardBuilder:
    """Builds stage scorecards from evaluation results."""

    def build(
        self,
        stage: Stage,
        quality_score: float,
        passed: bool,
        *,
        cost_usd: float | None = None,
        latency_ms: float | None = None,
        sample_size: int = 0,
        best_model: str | None = None,
        best_prompt: str | None = None,
        notes: list[str] | None = None,
    ) -> StageScorecard:
        confidence = self._compute_confidence(sample_size, quality_score)
        recommendation = None
        if best_model or best_prompt:
            recommendation = StageRecommendation(
                stage=stage,
                best_model=best_model,
                best_prompt=best_prompt,
                quality_score=quality_score,
                cost_usd=cost_usd,
                latency_ms=latency_ms,
                confidence=confidence,
            )
        return StageScorecard(
            stage=stage,
            quality_score=round(quality_score, 4),
            passed=passed,
            cost_usd=cost_usd,
            latency_ms=latency_ms,
            confidence=confidence,
            sample_size=sample_size,
            recommendation=recommendation,
            notes=notes or [],
        )

    @staticmethod
    def _compute_confidence(sample_size: int, score: float) -> str:
        if sample_size >= 10 and score > 0.3:
            return "high"
        if sample_size >= 5:
            return "medium"
        return "low"

    def format_scorecard(self, sc: StageScorecard) -> str:
        lines = [
            f"═══ {sc.stage.value} Scorecard ═══",
            f"Quality : {sc.quality_score:.2%}",
            f"Status  : {'✅ PASS' if sc.passed else '❌ FAIL'}",
            f"Confidence: {sc.confidence} (n={sc.sample_size})",
        ]
        if sc.cost_usd is not None:
            lines.append(f"Cost    : ${sc.cost_usd:.4f}")
        if sc.latency_ms is not None:
            lines.append(f"Latency : {sc.latency_ms:.0f}ms")
        if sc.recommendation:
            lines.append("")
            lines.append("Best Known Pair:")
            if sc.recommendation.best_model:
                lines.append(f"  Model  : {sc.recommendation.best_model}")
            if sc.recommendation.best_prompt:
                lines.append(f"  Prompt : {sc.recommendation.best_prompt}")
        if sc.notes:
            lines.append("")
            lines.append("Notes:")
            for note in sc.notes:
                lines.append(f"  • {note}")
        return "\n".join(lines)
