"""NovelWriter Model Lab – model comparison and stage scorecards."""

from .comparison import ModelComparison, ModelComparisonResult, ModelStageResult
from .registry import ModelConfig, ModelRegistry
from .scorecards import ScorecardBuilder, StageRecommendation, StageScorecard

__all__ = [
    "ModelComparison",
    "ModelComparisonResult",
    "ModelConfig",
    "ModelRegistry",
    "ModelStageResult",
    "ScorecardBuilder",
    "StageRecommendation",
    "StageScorecard",
]
