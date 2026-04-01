"""Stage-aware scoring metrics for NovelWriter AI stages.

Each pipeline stage has distinct quality dimensions that must be
measured independently. This module defines the metric schemas,
scoring logic, and aggregation for all eight AI-relevant stages.
"""

from __future__ import annotations

from enum import Enum, StrEnum
from typing import Any

from pydantic import BaseModel, Field


class Stage(StrEnum):
    """NovelWriter AI pipeline stages."""

    CONCEPT_GENERATION = "concept_generation"
    CONCEPT_EVALUATION = "concept_evaluation"
    SPEC_GENERATION = "spec_generation"
    PLANNING = "planning"
    DRAFTING = "drafting"
    CONTINUITY = "continuity"
    QA = "qa"
    REPAIR = "repair"


class MetricScore(BaseModel):
    """A single scored metric dimension."""

    name: str
    score: float = Field(ge=0.0, le=1.0)
    weight: float = Field(default=1.0, ge=0.0)
    rationale: str = ""


class StageScoreResult(BaseModel):
    """Aggregated score result for a single stage evaluation."""

    stage: Stage
    metrics: list[MetricScore]
    overall_score: float = Field(ge=0.0, le=1.0)
    passed: bool
    threshold: float
    cost_usd: float | None = None
    latency_ms: float | None = None
    model_id: str | None = None
    prompt_variant: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @property
    def metric_names(self) -> list[str]:
        """Return the names of all metrics in this result."""
        return [m.name for m in self.metrics]


STAGE_METRICS: dict[Stage, list[tuple[str, float, str]]] = {
    Stage.CONCEPT_GENERATION: [
        ("novelty", 1.5, "Originality and freshness of the concept"),
        ("hook_strength", 1.5, "Strength of the narrative hook"),
        ("coherence", 1.0, "Internal logical consistency"),
        ("differentiation", 1.2, "Distinctiveness from common tropes"),
        ("market_viability", 0.8, "Commercial potential"),
    ],
    Stage.CONCEPT_EVALUATION: [
        ("scoring_consistency", 1.5, "Consistency of evaluation rationale"),
        ("ranking_usefulness", 1.2, "Quality of concept ranking"),
        ("coverage", 1.0, "Evaluation covers all important dimensions"),
        ("rationale_quality", 1.3, "Quality and depth of reasoning"),
    ],
    Stage.SPEC_GENERATION: [
        ("completeness", 1.5, "All required spec sections present"),
        ("structure_quality", 1.2, "Well-organized spec structure"),
        ("internal_consistency", 1.3, "No contradictions within spec"),
        ("character_depth", 1.0, "Sufficient character development"),
        ("plot_coherence", 1.0, "Logical plot structure"),
    ],
    Stage.PLANNING: [
        ("structural_usefulness", 1.5, "Plan is actionable and clear"),
        ("stage_coverage", 1.3, "Plan covers all needed stages"),
        ("pacing_design", 1.0, "Good pacing distribution"),
        ("arc_consistency", 1.2, "Character arcs are coherent"),
    ],
    Stage.DRAFTING: [
        ("task_completion", 1.5, "Draft fulfills the plan requirements"),
        ("coherence", 1.3, "Internal narrative consistency"),
        ("plan_adherence", 1.2, "Follows the spec and plan"),
        ("prose_quality", 1.0, "Quality of writing"),
        ("voice_consistency", 1.0, "Consistent narrative voice"),
    ],
    Stage.CONTINUITY: [
        ("fact_retention", 1.5, "Key facts preserved accurately"),
        ("contradiction_avoidance", 1.5, "No introduced contradictions"),
        ("completeness", 1.0, "All important details captured"),
        ("temporal_accuracy", 1.2, "Timeline events correctly tracked"),
    ],
    Stage.QA: [
        ("issue_usefulness", 1.5, "Issues found are real and actionable"),
        ("evidence_linkage", 1.3, "Issues linked to specific evidence"),
        ("severity_accuracy", 1.2, "Severity ratings are appropriate"),
        ("coverage", 1.0, "Evaluation covers all quality dimensions"),
        ("false_positive_rate", 1.0, "Low rate of spurious issues"),
    ],
    Stage.REPAIR: [
        ("relevance", 1.5, "Repair targets actual issues"),
        ("boundedness", 1.3, "Repair is minimal and scoped"),
        ("actionability", 1.2, "Repair plan is executable"),
        ("regression_safety", 1.0, "Low risk of new issues"),
    ],
}
"""Stage metric definitions mapping each stage to its scored dimensions.

Each entry is a tuple of ``(metric_name, weight, description)``.
"""

STAGE_THRESHOLDS: dict[Stage, float] = {
    Stage.CONCEPT_GENERATION: 0.60,
    Stage.CONCEPT_EVALUATION: 0.65,
    Stage.SPEC_GENERATION: 0.65,
    Stage.PLANNING: 0.60,
    Stage.DRAFTING: 0.55,
    Stage.CONTINUITY: 0.70,
    Stage.QA: 0.65,
    Stage.REPAIR: 0.60,
}
"""Default pass/fail thresholds per stage."""
