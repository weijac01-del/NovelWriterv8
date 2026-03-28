"""Evaluation subsystem for NovelWriter.

Provides evaluators, registry, scorecard builder, cross-artifact
checks, and lineage tracking.
"""

from __future__ import annotations

from novelwriter.evaluation.cross_artifact import CrossArtifactChecker
from novelwriter.evaluation.evaluators import (
    CompletenessEvaluator,
    ContinuityEvaluator,
    ContradictionDetector,
    PacingEvaluator,
    RevisionDeltaEvaluator,
    StyleFitEvaluator,
)
from novelwriter.evaluation.lineage import EvaluationLineageTracker
from novelwriter.evaluation.models import (
    ComparisonResult,
    EvaluationFinding,
    EvaluationLineageRecord,
    EvaluationResult,
    RepairPlan,
    RepairRecommendation,
    Scorecard,
    ScorecardEntry,
    Severity,
)
from novelwriter.evaluation.registry import (
    VALID_CATEGORIES,
    EvaluationRegistry,
    EvaluatorBase,
    create_default_registry,
)
from novelwriter.evaluation.scorecard import ScorecardBuilder

__all__ = [
    "CompletenessEvaluator",
    "ComparisonResult",
    "ContinuityEvaluator",
    "ContradictionDetector",
    "CrossArtifactChecker",
    "EvaluationFinding",
    "EvaluationLineageRecord",
    "EvaluationLineageTracker",
    "EvaluationRegistry",
    "EvaluationResult",
    "EvaluatorBase",
    "PacingEvaluator",
    "RepairPlan",
    "RepairRecommendation",
    "RevisionDeltaEvaluator",
    "Scorecard",
    "ScorecardBuilder",
    "ScorecardEntry",
    "Severity",
    "StyleFitEvaluator",
    "VALID_CATEGORIES",
    "create_default_registry",
]
