"""Model configuration registry for NovelWriter Model Lab.

Manages model configurations per pipeline stage, enabling
systematic comparison of models and their settings.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from novelwriter.scoring.metrics import Stage


class ModelConfig(BaseModel):
    """A registered model configuration."""
    config_id: str
    model_name: str
    provider: str = ""
    parameters: dict[str, float | int | str | bool] = Field(default_factory=dict)
    cost_per_1k_tokens: float | None = None
    description: str = ""
    tags: list[str] = Field(default_factory=list)


class ModelRegistry:
    """Registry for model configurations."""

    def __init__(self) -> None:
        self._configs: dict[str, ModelConfig] = {}

    def register(self, config: ModelConfig) -> None:
        self._configs[config.config_id] = config

    def get(self, config_id: str) -> ModelConfig | None:
        return self._configs.get(config_id)

    def list_configs(self, provider: str | None = None) -> list[ModelConfig]:
        configs = list(self._configs.values())
        if provider:
            configs = [c for c in configs if c.provider == provider]
        return configs

    def config_count(self) -> int:
        return len(self._configs)
