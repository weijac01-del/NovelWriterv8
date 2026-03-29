"""Bounded repair planner for the evaluation subsystem.

Translates scorecard findings into prioritised repair plans.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from novelwriter.evaluation.models import (
    EvaluationFinding,
    RepairPlan,
    RepairRecommendation,
    Scorecard,
    Severity,
)
from novelwriter.repair.precedents import match_precedent


def _make_id() -> str:
    return uuid.uuid4().hex[:12]


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


_SEVERITY_RANK: dict[Severity, int] = {
    Severity.critical: 0,
    Severity.high: 1,
    Severity.medium: 2,
    Severity.low: 3,
    Severity.info: 4,
}

_FALLBACK_STRATEGY_MAP: dict[str, str] = {
    "continuity": "adjust_continuity",
    "contradiction": "patch_text",
    "style_fit": "patch_text",
    "pacing": "regenerate_scene",
    "completeness": "manual_review",
    "revision_delta": "regenerate_scene",
}

_REGEN_STRATEGIES = {
    "regenerate_scene",
    "rewrite_chapter_packet",
    "rewrite_ending",
}


def _dedupe_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        if not value or value in seen:
            continue
        seen.add(value)
        ordered.append(value)
    return ordered


class BoundedRepairPlanner:
    """Generates repair plans from evaluation scorecards."""

    def plan(self, scorecard: Scorecard) -> RepairPlan:
        """Produce a :class:`RepairPlan` from *scorecard* findings.

        Only critical and high severity findings produce
        recommendations. Recommendations are ordered by severity
        (descending) then confidence (ascending, so least-confident
        repairs come first for triage).
        """
        recommendations: list[RepairRecommendation] = []

        actionable = [
            f for f in scorecard.findings
            if f.severity in (Severity.critical, Severity.high)
        ]

        for finding in actionable:
            rec = self._recommendation_for(finding, scorecard)
            recommendations.append(rec)

        # Sort: severity (critical first), then confidence ascending
        recommendations.sort(
            key=lambda r: (
                _SEVERITY_RANK.get(r.severity, 99),
                r.confidence,
            )
        )

        priority_order = [r.recommendation_id for r in recommendations]
        regen = any(r.requires_regeneration for r in recommendations)
        manual = any(
            r.requires_manual_review for r in recommendations
        )

        precedent_keys = _dedupe_preserve_order(
            [r.precedent_key or "" for r in recommendations]
        )
        issue_families = _dedupe_preserve_order(
            [r.issue_family or "" for r in recommendations]
        )
        editorial_brief_lines = _dedupe_preserve_order([
            line
            for rec in recommendations
            for line in rec.editorial_brief
        ])
        boundedness_notes = _dedupe_preserve_order([
            line
            for rec in recommendations
            for line in rec.boundedness_notes
        ])
        regression_checks = [
            {
                "finding_id": rec.finding_id,
                "precedent_key": rec.precedent_key,
                "checks": rec.regression_checks,
            }
            for rec in recommendations
            if rec.regression_checks
        ]

        return RepairPlan(
            plan_id=_make_id(),
            source_scorecard_id=scorecard.scorecard_id,
            target_artifact_id=scorecard.target_artifact_id,
            recommendations=recommendations,
            total_issues=len(recommendations),
            regeneration_needed=regen,
            manual_review_needed=manual,
            priority_order=priority_order,
            created_at=_now_iso(),
            metadata={
                "precedent_keys": precedent_keys,
                "issue_families": issue_families,
                "editorial_brief_lines": editorial_brief_lines,
                "boundedness_notes": boundedness_notes,
                "regression_checks": regression_checks,
            },
        )

    # -- private helpers -----------------------------------------

    @staticmethod
    def _recommendation_for(
        finding: EvaluationFinding,
        scorecard: Scorecard,
    ) -> RepairRecommendation:
        precedent = match_precedent(finding)
        strategy = (
            precedent.strategy
            if precedent is not None
            else _FALLBACK_STRATEGY_MAP.get(
                finding.category, "manual_review"
            )
        )

        needs_regen = (
            strategy in _REGEN_STRATEGIES
            or (
                finding.severity == Severity.critical
                and finding.confidence < 0.6
            )
        )
        needs_manual = (
            strategy == "manual_review"
            or (
                finding.severity == Severity.high
                and finding.confidence < 0.7
            )
        )

        blast = "local"
        if precedent is not None:
            blast = precedent.scope
        loc = (finding.location or "").lower()
        if "chapter" in loc or "global" in loc:
            blast = "chapter"
        if finding.severity == Severity.critical and blast == "local":
            blast = "chapter"

        issue_type = (
            precedent.issue_family
            if precedent is not None
            else finding.category
        )
        specificity = ""
        if precedent is not None:
            brief = " ".join(precedent.editorial_brief[:2])
            specificity = (
                f" Apply precedent '{precedent.precedent_key}': {brief}"
            )

        return RepairRecommendation(
            recommendation_id=_make_id(),
            finding_id=finding.finding_id,
            target_artifact_id=scorecard.target_artifact_id,
            issue_type=issue_type,
            severity=finding.severity,
            repair_strategy=strategy,
            description=(
                f"Repair for: {finding.title}. "
                f"{finding.recommendation or finding.description}."
                f"{specificity}"
            ),
            requires_regeneration=needs_regen,
            requires_manual_review=needs_manual,
            estimated_blast_radius=blast,
            confidence=finding.confidence,
            precedent_key=(
                precedent.precedent_key
                if precedent is not None
                else None
            ),
            issue_family=(
                precedent.issue_family
                if precedent is not None
                else finding.category
            ),
            repair_scope=(
                precedent.scope
                if precedent is not None
                else blast
            ),
            boundedness_notes=list(
                precedent.boundedness_notes
                if precedent is not None
                else ()
            ),
            regression_checks=list(
                precedent.regression_checks
                if precedent is not None
                else ()
            ),
            editorial_brief=list(
                precedent.editorial_brief
                if precedent is not None
                else ()
            ),
        )
