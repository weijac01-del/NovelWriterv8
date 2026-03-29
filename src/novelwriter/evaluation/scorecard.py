"""Scorecard builder and comparison utilities."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from novelwriter.evaluation.models import (
    ComparisonResult,
    EvaluationFinding,
    EvaluationResult,
    Scorecard,
    ScorecardEntry,
    Severity,
)


def _make_id() -> str:
    return uuid.uuid4().hex[:12]


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


_DEFAULT_WEIGHTS: dict[str, float] = {
    "continuity": 1.0,
    "contradiction": 1.0,
    "style_fit": 0.8,
    "pacing": 0.7,
    "completeness": 0.9,
    "revision_delta": 0.8,
    "narrative_voice": 0.9,
    "emotional_arc": 0.7,
    "dialogue_quality": 0.7,
}


class ScorecardBuilder:
    """Aggregates evaluation results into a single scorecard."""

    def __init__(
        self,
        category_weights: dict[str, float] | None = None,
    ) -> None:
        self._weights = category_weights or _DEFAULT_WEIGHTS

    def build(
        self,
        target_artifact_id: str,
        target_artifact_type: str,
        results: list[EvaluationResult],
    ) -> Scorecard:
        """Build a scorecard from a list of evaluation results."""
        entries: list[ScorecardEntry] = []
        all_findings: list[EvaluationFinding] = []
        evaluator_ids: list[str] = []

        for result in results:
            weight = self._weights.get(result.category, 1.0)
            critical = sum(
                1 for f in result.findings
                if f.severity == Severity.critical
            )
            high = sum(
                1 for f in result.findings
                if f.severity == Severity.high
            )
            entries.append(ScorecardEntry(
                category=result.category,
                score=result.score,
                passed=result.passed,
                weight=weight,
                findings_count=len(result.findings),
                critical_count=critical,
                high_count=high,
                evaluator_id=result.evaluator_id,
            ))
            all_findings.extend(result.findings)
            evaluator_ids.append(result.evaluator_id)

        if not entries:
            raise ValueError(
                "Cannot build scorecard with no evaluation results"
            )

        overall = self._weighted_average(entries)
        passed = all(e.passed for e in entries)

        recommendations = self._collect_recommendations(
            all_findings
        )

        # Compute revision effectiveness score from revision_delta results
        metadata: dict[str, Any] = {}
        revision_results = [
            r for r in results if r.category == "revision_delta"
        ]
        if revision_results:
            rev_result = revision_results[0]
            total_issues = len(rev_result.metadata.get("issues_to_fix", []))
            if total_issues == 0:
                # Fall back to counting findings as unresolved issues
                total_issues = max(
                    rev_result.metadata.get("total_issues", 0),
                    len(rev_result.findings) + 1,
                )
            unresolved = sum(
                1 for f in rev_result.findings
                if "unaddressed" in f.title.lower()
                or "still present" in f.title.lower()
            )
            resolved = max(0, total_issues - unresolved)
            effectiveness = (
                round(resolved / total_issues, 3)
                if total_issues > 0
                else 1.0
            )
            metadata["revision_effectiveness_score"] = effectiveness

        return Scorecard(
            scorecard_id=_make_id(),
            target_artifact_id=target_artifact_id,
            target_artifact_type=target_artifact_type,
            overall_score=round(overall, 3),
            passed=passed,
            entries=entries,
            findings=all_findings,
            recommendations=recommendations,
            evaluated_at=_now_iso(),
            evaluator_ids=evaluator_ids,
            metadata=metadata,
        )

    def compare(
        self,
        scorecard_a: Scorecard,
        scorecard_b: Scorecard,
        rubric_id: str,
    ) -> ComparisonResult:
        """Compare two scorecards and produce a structured result."""
        category_scores: dict[str, dict[str, float]] = {}
        tradeoffs: list[dict[str, Any]] = []
        a_wins = 0
        b_wins = 0

        cats_a = {e.category: e for e in scorecard_a.entries}
        cats_b = {e.category: e for e in scorecard_b.entries}
        all_cats = set(cats_a) | set(cats_b)

        for cat in sorted(all_cats):
            sa = cats_a[cat].score if cat in cats_a else 0.0
            sb = cats_b[cat].score if cat in cats_b else 0.0
            category_scores[cat] = {"a": sa, "b": sb}
            if abs(sa - sb) > 0.05:
                better = "a" if sa > sb else "b"
                if better == "a":
                    a_wins += 1
                else:
                    b_wins += 1
                tradeoffs.append({
                    "category": cat,
                    "winner": better,
                    "delta": round(abs(sa - sb), 3),
                })

        if scorecard_a.overall_score > scorecard_b.overall_score + 0.05:
            winner = "a"
        elif scorecard_b.overall_score > scorecard_a.overall_score + 0.05:
            winner = "b"
        else:
            winner = "tie"

        rationale_parts = [
            f"Overall: A={scorecard_a.overall_score:.3f}, "
            f"B={scorecard_b.overall_score:.3f}.",
        ]
        if tradeoffs:
            rationale_parts.append(
                f"A wins {a_wins} categories, "
                f"B wins {b_wins} categories."
            )

        return ComparisonResult(
            comparison_id=_make_id(),
            rubric_id=rubric_id,
            candidate_a_id=scorecard_a.scorecard_id,
            candidate_b_id=scorecard_b.scorecard_id,
            winner=winner,
            score_a=scorecard_a.overall_score,
            score_b=scorecard_b.overall_score,
            tradeoffs=tradeoffs,
            category_scores=category_scores,
            rationale=" ".join(rationale_parts),
            evaluated_at=_now_iso(),
        )

    # -- private helpers ------------------------------------------

    @staticmethod
    def _weighted_average(entries: list[ScorecardEntry]) -> float:
        total_weight = sum(e.weight for e in entries)
        if total_weight == 0:
            return 0.0
        return sum(
            e.score * e.weight for e in entries
        ) / total_weight

    @staticmethod
    def _collect_recommendations(
        findings: list[EvaluationFinding],
    ) -> list[str]:
        recs: list[str] = []
        for f in findings:
            if (
                f.severity in (Severity.critical, Severity.high)
                and f.recommendation
            ):
                recs.append(f.recommendation)
        return recs
