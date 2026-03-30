"""Prompt variant registry for NovelWriter Prompt Lab.

Stores and manages prompt variants per pipeline stage, enabling
systematic comparison of prompt formulations.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from novelwriter.scoring.metrics import Stage


class PromptVariant(BaseModel):
    """A registered prompt variant for a specific stage."""

    variant_id: str
    stage: Stage
    template: str
    description: str = ""
    version: str = "1.0"
    tags: list[str] = Field(default_factory=list)
    is_baseline: bool = False


class PromptRegistry:
    """Registry for prompt variants across all stages."""

    def __init__(self) -> None:
        self._variants: dict[str, PromptVariant] = {}

    def register(self, variant: PromptVariant) -> None:
        """Register a prompt variant."""
        key = f"{variant.stage.value}:{variant.variant_id}"
        self._variants[key] = variant

    def get(self, stage: Stage, variant_id: str) -> PromptVariant | None:
        """Return a specific variant by stage and id, or ``None``."""
        key = f"{stage.value}:{variant_id}"
        return self._variants.get(key)

    def list_variants(self, stage: Stage | None = None) -> list[PromptVariant]:
        """List all variants, optionally filtered by stage."""
        variants = list(self._variants.values())
        if stage is not None:
            variants = [v for v in variants if v.stage == stage]
        return variants

    def get_baseline(self, stage: Stage) -> PromptVariant | None:
        """Get the baseline variant for a stage."""
        for v in self._variants.values():
            if v.stage == stage and v.is_baseline:
                return v
        return None

    def variant_count(self, stage: Stage | None = None) -> int:
        """Return the number of registered variants."""
        return len(self.list_variants(stage))
