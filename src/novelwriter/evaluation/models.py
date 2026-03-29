"""Pydantic models for the evaluation and repair subsystem."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class Severity(StrEnum):
    """Severity levels for evaluation findings."""

    info = "info"
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class EvaluationFinding(BaseModel):
    """A single finding produced by an evaluator."""

    finding_id: str
    evaluator_id: str
    category: str
    title: str
    description: str
    severity: Severity
    evidence: list[str]
    location: str | None = None
    recommendation: str | None = None
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)


class EvaluationResult(BaseModel):
    """Result returned by a single evaluator run."""

    evaluator_id: str
    category: str
    score: float = Field(ge=0.0, le=1.0)
    passed: bool
    findings: list[EvaluationFinding] = []
    evidence_summary: str = ""
    metadata: dict[str, Any] = {}
    evaluated_at: str


class ScorecardEntry(BaseModel):
    """One row in a scorecard – aggregated result for a category."""

    category: str
    score: float = Field(ge=0.0, le=1.0)
    passed: bool
    weight: float = Field(ge=0.0, le=1.0, default=1.0)
    findings_count: int = 0
    critical_count: int = 0
    high_count: int = 0
    evaluator_id: str = ""


class Scorecard(BaseModel):
    """Aggregated evaluation scorecard for an artifact."""

    scorecard_id: str
    target_artifact_id: str
    target_artifact_type: str
    overall_score: float = Field(ge=0.0, le=1.0)
    passed: bool
    entries: list[ScorecardEntry]
    findings: list[EvaluationFinding]
    recommendations: list[str]
    evaluated_at: str
    evaluator_ids: list[str]
    metadata: dict[str, Any] = {}


class ComparisonResult(BaseModel):
    """Result of comparing two scorecards."""

    comparison_id: str
    rubric_id: str
    candidate_a_id: str
    candidate_b_id: str
    winner: str
    score_a: float = Field(ge=0.0, le=1.0)
    score_b: float = Field(ge=0.0, le=1.0)
    tradeoffs: list[dict[str, Any]]
    category_scores: dict[str, dict[str, float]]
    rationale: str
    evaluated_at: str


class EvaluationLineageRecord(BaseModel):
    """Tracks provenance of an evaluation run."""

    lineage_id: str
    evaluation_id: str
    evaluator_id: str
    target_artifact_id: str
    target_artifact_version: str
    parent_artifact_id: str | None = None
    scorecard_id: str | None = None
    created_at: str
    metadata: dict[str, Any] = {}


class RepairRecommendation(BaseModel):
    """A single repair recommendation derived from a finding."""

    recommendation_id: str
    finding_id: str
    target_artifact_id: str
    issue_type: str
    severity: Severity
    repair_strategy: str
    description: str
    requires_regeneration: bool = False
    requires_manual_review: bool = False
    estimated_blast_radius: str = "local"
    confidence: float = Field(ge=0.0, le=1.0, default=0.7)
    precedent_key: str | None = None
    issue_family: str | None = None
    repair_scope: str = "local"
    boundedness_notes: list[str] = Field(default_factory=list)
    regression_checks: list[str] = Field(default_factory=list)
    editorial_brief: list[str] = Field(default_factory=list)


class RepairPlan(BaseModel):
    """Complete repair plan produced from a scorecard."""

    plan_id: str
    source_scorecard_id: str
    target_artifact_id: str
    recommendations: list[RepairRecommendation]
    total_issues: int
    regeneration_needed: bool
    manual_review_needed: bool
    priority_order: list[str]
    created_at: str
    metadata: dict[str, Any] = {}
