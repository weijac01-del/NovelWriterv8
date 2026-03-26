"""AI execution layer for NovelWriter.

Provides stage-aware AI inference with:
- Provider abstraction (GitHub Models, mock, offline)
- Stage-to-model routing
- Repo-native prompt registry
- Typed inference artifacts
- Cost/latency/token tracking
- Fallback and failure handling
"""

from novelwriter.ai.models import (
    AILayerConfig,
    AIMode,
    InferenceRecord,
    InferenceStatus,
    StageConfig,
)
from novelwriter.ai.executor import AIExecutor

__all__ = [
    "AIExecutor",
    "AILayerConfig",
    "AIMode",
    "InferenceRecord",
    "InferenceStatus",
    "StageConfig",
]
