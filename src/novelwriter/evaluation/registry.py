"""Evaluator registry and abstract base class for evaluation subsystem."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from novelwriter.evaluation.models import EvaluationResult

VALID_CATEGORIES = frozenset({
    "continuity",
    "contradiction",
    "style_fit",
    "pacing",
    "completeness",
    "revision_delta",
    "plan_specificity",
    "placeholder_detection",
    "narrative_voice",
    "emotional_arc",
    "dialogue_quality",
    "editorial_rules",
})


class EvaluatorBase(ABC):
    """Abstract base class for all evaluators."""

    @property
    @abstractmethod
    def evaluator_id(self) -> str:
        """Unique identifier for this evaluator."""

    @property
    @abstractmethod
    def category(self) -> str:
        """Evaluation category this evaluator belongs to."""

    @property
    @abstractmethod
    def required_inputs(self) -> list[str]:
        """Artifact type strings required by this evaluator."""

    @property
    @abstractmethod
    def output_schema_name(self) -> str:
        """Name of the output schema produced by this evaluator."""

    @abstractmethod
    def evaluate(
        self,
        artifacts: dict[str, Any],
        context: dict[str, Any] | None = None,
    ) -> EvaluationResult:
        """Run the evaluator on provided artifacts and return a result."""


class EvaluationRegistry:
    """Registry that maps evaluator IDs and categories to instances."""

    def __init__(self) -> None:
        self._evaluators: dict[str, EvaluatorBase] = {}

    def register(self, evaluator: EvaluatorBase) -> None:
        """Register an evaluator instance."""
        if evaluator.evaluator_id in self._evaluators:
            raise ValueError(
                f"Evaluator '{evaluator.evaluator_id}' already registered"
            )
        self._evaluators[evaluator.evaluator_id] = evaluator

    def get(self, evaluator_id: str) -> EvaluatorBase:
        """Return an evaluator by ID, raising KeyError if missing."""
        if evaluator_id not in self._evaluators:
            raise KeyError(
                f"Evaluator '{evaluator_id}' not found in registry"
            )
        return self._evaluators[evaluator_id]

    def get_by_category(self, category: str) -> list[EvaluatorBase]:
        """Return all evaluators belonging to *category*."""
        return [
            e for e in self._evaluators.values()
            if e.category == category
        ]

    def list_all(self) -> list[EvaluatorBase]:
        """Return every registered evaluator."""
        return list(self._evaluators.values())

    def validate(self) -> list[str]:
        """Check that every evaluator has valid required fields.

        Returns a list of error messages (empty when valid).
        """
        errors: list[str] = []
        for ev in self._evaluators.values():
            if not ev.evaluator_id:
                errors.append("Evaluator has empty evaluator_id")
            if ev.category not in VALID_CATEGORIES:
                errors.append(
                    f"Evaluator '{ev.evaluator_id}' has invalid "
                    f"category '{ev.category}'"
                )
            if not ev.required_inputs:
                errors.append(
                    f"Evaluator '{ev.evaluator_id}' has empty "
                    f"required_inputs"
                )
            if not ev.output_schema_name:
                errors.append(
                    f"Evaluator '{ev.evaluator_id}' has empty "
                    f"output_schema_name"
                )
        return errors


def create_default_registry() -> EvaluationRegistry:
    """Build and return a registry pre-populated with built-in evaluators."""
    from novelwriter.evaluation.evaluators import (
        CompletenessEvaluator,
        ContinuityEvaluator,
        ContradictionDetector,
        DialogueQualityEvaluator,
        EditorialRuleEvaluator,
        EmotionalArcEvaluator,
        NarrativeVoiceEvaluator,
        PacingEvaluator,
        PlaceholderDetector,
        PlanSpecificityEvaluator,
        RevisionDeltaEvaluator,
        StyleFitEvaluator,
    )

    registry = EvaluationRegistry()
    registry.register(ContinuityEvaluator())
    registry.register(ContradictionDetector())
    registry.register(StyleFitEvaluator())
    registry.register(PacingEvaluator())
    registry.register(CompletenessEvaluator())
    registry.register(RevisionDeltaEvaluator())
    registry.register(PlanSpecificityEvaluator())
    registry.register(PlaceholderDetector())
    registry.register(NarrativeVoiceEvaluator())
    registry.register(EmotionalArcEvaluator())
    registry.register(DialogueQualityEvaluator())
    registry.register(EditorialRuleEvaluator())
    return registry
