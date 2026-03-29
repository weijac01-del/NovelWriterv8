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

_STRATEGY_MAP: dict[str, str] = {
    "continuity": "adjust_continuity",
    "contradiction": "patch_text",
    "style_fit": "patch_text",
    "pacing": "regenerate_scene",
    "completeness": "manual_review",
    "revision_delta": "regenerate_scene",
}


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
        )

    # -- private helpers -----------------------------------------

    @staticmethod
    def _recommendation_for(
        finding: EvaluationFinding,
        scorecard: Scorecard,
    ) -> RepairRecommendation:
        precedent = match_precedent(finding.category, finding.severity.value)
        strategy = (
            str(precedent.get("repair_strategy"))
            if precedent and precedent.get("repair_strategy")
            else _STRATEGY_MAP.get(finding.category, "manual_review")
        )
        needs_regen = (
            finding.severity == Severity.critical
            and finding.confidence < 0.6
        )
        needs_manual = (
            finding.severity == Severity.high
            and finding.confidence < 0.7
        )

        blast = "local"
        loc = (finding.location or "").lower()
        if "chapter" in loc or "global" in loc:
            blast = "chapter"
        if finding.severity == Severity.critical:
            blast = "global"
        if precedent and precedent.get("escalation") == "regeneration":
            needs_regen = True
        if precedent and precedent.get("escalation") == "manual_review":
            needs_manual = True

        success_criteria = (
            f"The flagged {finding.category} issue '{finding.title}' "
            f"should no longer appear in re-evaluation."
        )

        return RepairRecommendation(
            recommendation_id=_make_id(),
            finding_id=finding.finding_id,
            target_artifact_id=scorecard.target_artifact_id,
            issue_type=finding.category,
            severity=finding.severity,
            repair_strategy=strategy,
            description=(
                f"Repair for: {finding.title}. "
                f"{finding.recommendation or finding.description}"
            ),
            requires_regeneration=needs_regen,
            requires_manual_review=needs_manual,
            estimated_blast_radius=blast,
            confidence=finding.confidence,
            precedent_id=str(precedent.get("precedent_id")) if precedent else None,
            precedent_rationale=str(precedent.get("rationale")) if precedent else None,
            metadata={"success_criteria": success_criteria},
        )