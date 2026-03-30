"""NovelWriter scoring module — stage-aware AI evaluation metrics."""

from __future__ import annotations

from .metrics import (
    STAGE_METRICS,
    STAGE_THRESHOLDS,
    MetricScore,
    Stage,
    StageScoreResult,
)
from .scorer import StageScorer

__all__ = [
    "MetricScore",
    "STAGE_METRICS",
    "STAGE_THRESHOLDS",
    "Stage",
    "StageScoreResult",
    "StageScorer",
]
