"""Regression detection for NovelWriter AI stages.

Compares baseline vs candidate eval runs to detect regressions,
improvements, and significant deltas.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from novelwriter.scoring.metrics import Stage
from .framework import EvalRun


class StageDelta(BaseModel):
    """Score delta for a single stage between baseline and candidate."""
    stage: Stage
    baseline_score: float
    candidate_score: float
    delta: float
    baseline_pass_rate: float
    candidate_pass_rate: float
    pass_rate_delta: float
    regressed: bool
    improved: bool
    significant: bool  # delta magnitude above threshold


class RegressionReport(BaseModel):
    """Full regression report across one or more stages."""
    baseline_id: str
    candidate_id: str
    deltas: list[StageDelta]
    has_regression: bool
    has_improvement: bool
    block_merge: bool
    summary: str


class RegressionDetector:
    """Detects regressions between baseline and candidate eval runs."""

    def __init__(
        self,
        regression_threshold: float = 0.05,
        improvement_threshold: float = 0.03,
        block_on_regression: bool = True,
    ):
        self._regression_threshold = regression_threshold
        self._improvement_threshold = improvement_threshold
        self._block_on_regression = block_on_regression

    def compare(
        self,
        baseline: EvalRun,
        candidate: EvalRun,
    ) -> StageDelta:
        """Compare a single stage's baseline and candidate runs."""
        b_score = baseline.summary.get("avg_score", 0.0)
        c_score = candidate.summary.get("avg_score", 0.0)
        delta = c_score - b_score

        b_pass = baseline.summary.get("pass_rate", 0.0)
        c_pass = candidate.summary.get("pass_rate", 0.0)
        pr_delta = c_pass - b_pass

        regressed = delta < -self._regression_threshold
        improved = delta > self._improvement_threshold
        significant = abs(delta) > self._regression_threshold

        return StageDelta(
            stage=baseline.stage,
            baseline_score=round(b_score, 4),
            candidate_score=round(c_score, 4),
            delta=round(delta, 4),
            baseline_pass_rate=round(b_pass, 4),
            candidate_pass_rate=round(c_pass, 4),
            pass_rate_delta=round(pr_delta, 4),
            regressed=regressed,
            improved=improved,
            significant=significant,
        )

    def compare_multi(
        self,
        baselines: dict[Stage, EvalRun],
        candidates: dict[Stage, EvalRun],
        *,
        baseline_id: str = "baseline",
        candidate_id: str = "candidate",
    ) -> RegressionReport:
        """Compare multiple stages and produce a full regression report."""
        deltas = []
        for stage in baselines:
            if stage in candidates:
                deltas.append(self.compare(baselines[stage], candidates[stage]))

        has_regression = any(d.regressed for d in deltas)
        has_improvement = any(d.improved for d in deltas)
        block_merge = has_regression and self._block_on_regression

        # Build summary
        regressed_stages = [d.stage.value for d in deltas if d.regressed]
        improved_stages = [d.stage.value for d in deltas if d.improved]
        parts = []
        if regressed_stages:
            parts.append(f"REGRESSIONS in: {', '.join(regressed_stages)}")
        if improved_stages:
            parts.append(f"Improvements in: {', '.join(improved_stages)}")
        if not parts:
            parts.append("No significant changes detected.")
        if block_merge:
            parts.append("⛔ MERGE BLOCKED due to regressions.")

        return RegressionReport(
            baseline_id=baseline_id,
            candidate_id=candidate_id,
            deltas=deltas,
            has_regression=has_regression,
            has_improvement=has_improvement,
            block_merge=block_merge,
            summary=" | ".join(parts),
        )
