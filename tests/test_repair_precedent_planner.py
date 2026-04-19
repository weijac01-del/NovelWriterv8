from novelwriter.evaluation.models import EvaluationFinding, Scorecard, ScorecardEntry, Severity
from novelwriter.repair.planner import BoundedRepairPlanner
from novelwriter.repair.precedents import load_revision_precedents


def _scorecard(*findings: EvaluationFinding) -> Scorecard:
    return Scorecard(
        scorecard_id="SC-1",
        target_artifact_id="ART-1",
        target_artifact_type="chapter_packet",
        overall_score=0.2,
        passed=False,
        entries=[ScorecardEntry(category="continuity", score=0.1, passed=False)],
        findings=list(findings),
        recommendations=[],
        evaluated_at="2026-03-29T00:00:00+00:00",
        evaluator_ids=["continuity_evaluator"],
    )


def test_precedent_library_loads() -> None:
    precedents = load_revision_precedents()
    assert precedents
    assert precedents[0]["precedent_id"].startswith("PREC-")


def test_planner_uses_explicit_precedent_when_available() -> None:
    finding = EvaluationFinding(
        finding_id="F-1",
        evaluator_id="continuity_evaluator",
        category="continuity",
        title="Name drift",
        description="Character naming drifted.",
        severity=Severity.high,
        evidence=["line 12"],
        confidence=0.95,
    )
    plan = BoundedRepairPlanner().plan(_scorecard(finding))
    rec = plan.recommendations[0]
    assert rec.repair_strategy == "adjust_continuity"
    assert rec.precedent_id == "PREC-CONT-HIGH-CASCADE-V1"
    assert rec.requires_manual_review is True


def test_planner_falls_back_when_no_precedent_match() -> None:
    finding = EvaluationFinding(
        finding_id="F-2",
        evaluator_id="style_evaluator",
        category="style_fit",
        title="Style variance",
        description="Tone slipped.",
        severity=Severity.high,
        evidence=["line 20"],
        confidence=0.9,
    )
    plan = BoundedRepairPlanner().plan(_scorecard(finding))
    rec = plan.recommendations[0]
    assert rec.precedent_id is None
    assert rec.repair_strategy == "patch_text"
