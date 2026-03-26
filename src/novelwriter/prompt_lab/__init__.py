"""NovelWriter Prompt Lab – systematic prompt variant management.

Provides a registry for prompt variants and a comparison engine that
evaluates variants against eval suites, identifying winners and
regressions relative to a baseline.
"""

from .comparison import ComparisonResult, PromptComparison, VariantResult
from .registry import PromptRegistry, PromptVariant

__all__ = [
    "ComparisonResult",
    "PromptComparison",
    "PromptRegistry",
    "PromptVariant",
    "VariantResult",
]
