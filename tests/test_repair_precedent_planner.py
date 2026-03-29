from novelwriter.evaluation.models import (
    EvaluationFinding,
    RepairPlan,
    Scorecard,
    ScorecardEntry,
    Severity,
)
from novelwriter.repair import BoundedRepairPlanner


def _scorecard_for(*findings: EvaluationFinding) -> Scorecard:
    categories = sorted({finding.category for finding in findings}) or ["revision_delta"]
    entries = [
        ScorecardEntry(
            category=category,
            score=0.2,
            passed=False,
            weight=1.0,
            findings_count=sum(1 for finding in findings if finding.category == category),
            critical_count=sum(
                1
                for finding in findings
                if finding.category == category and finding.severity == Severity.critical
            ),
            high_count=sum(
                1
                for finding in findings
                if finding.category == category and finding.severity == Severity.high
            ),
            evaluator_id=f"{category}_evaluator",
        )
        for category in categories
    ]
    return Scorecard(
        scorecard_id="score-001",
        target_artifact_id="MANU-001",
        target_artifact_type="manuscript",
        overall_score=0.2,
        passed=False,
        entries=entries,
        findings=list(findings),
        recommendations=[],
        evaluated_at="2026-03-28T00:00:00Z",
        evaluator_ids=[entry.evaluator_id for entry in entries],
    )


def test_placeholder_collapse_uses_explicit_precedent():
    planner = BoundedRepairPlanner()
    finding = EvaluationFinding(
        finding_id="finding-001",
        evaluator_id="revision_delta_evaluator",
        category="revision_delta",
        title="Placeholder protagonist and generic setting",
        description=(
            "Draft collapses the seed into 'Man', 'Setting appropriate to Literary Fiction', "
            "and generic promise language about the human condition."
        ),
        severity=Severity.critical,
        evidence=[
            "Man",
            "Setting appropriate to Literary Fiction",
            "human condition",
        ],
        location="chapter 1",
        recommendation="Replace placeholders with seed-grounded specifics.",
        confidence=0.82,
    )

    plan = planner.plan(_scorecard_for(finding))
    recommendation = plan.recommendations[0]

    assert recommendation.precedent_key == "placeholder_collapse"
    assert recommendation.issue_family == "placeholder_collapse"
    assert recommendation.repair_strategy == "rewrite_chapter_packet"
    assert recommendation.requires_regeneration is True
    assert "seed" in " ".join(recommendation.regression_checks).lower()
    assert any(
        "concrete narrative commitments" in line.lower()
        for line in recommendation.editorial_brief
    )
    assert "placeholder_collapse" in plan.metadata["precedent_keys"]


def test_repetition_filler_maps_to_local_line_repair():
    planner = BoundedRepairPlanner()
    finding = EvaluationFinding(
        finding_id="finding-002",
        evaluator_id="pacing_evaluator",
        category="pacing",
        title="Repeated filler language and duplicated paragraph motion",
        description=(
            "Multiple adjacent paragraphs repeat the same reflective filler and duplicate sentence stems."
        ),
        severity=Severity.high,
        evidence=[
            "complexity of the situation",
            "duplicated paragraph",
            "same phrase repeated",
        ],
        location="chapter 2",
        recommendation="Tighten duplicated lines and remove filler repetition.",
        confidence=0.88,
    )

    plan = planner.plan(_scorecard_for(finding))
    recommendation = plan.recommendations[0]

    assert recommendation.precedent_key == "repetition_filler_overuse"
    assert recommendation.issue_family == "repetition_filler_overuse"
    assert recommendation.repair_strategy == "patch_text"
    assert recommendation.requires_regeneration is False
    assert any("duplicate paragraphs" in check.lower() for check in recommendation.regression_checks)
    assert any("local line repair" in line.lower() for line in recommendation.editorial_brief)
    assert any(
        item["precedent_key"] == "repetition_filler_overuse"
        for item in plan.metadata["regression_checks"]
    )


def test_plan_metadata_surfaces_aggregated_regression_and_editorial_guidance():
    planner = BoundedRepairPlanner()
    placeholder = EvaluationFinding(
        finding_id="finding-003",
        evaluator_id="revision_delta_evaluator",
        category="revision_delta",
        title="Placeholder protagonist",
        description="The chapter still uses placeholder protagonist language.",
        severity=Severity.critical,
        evidence=["Man", "placeholder protagonist"],
        recommendation="Restore the real protagonist details.",
        confidence=0.81,
    )
    repetition = EvaluationFinding(
        finding_id="finding-004",
        evaluator_id="pacing_evaluator",
        category="pacing",
        title="Repetition and filler",
        description="Paragraphs echo each other with repeated filler.",
        severity=Severity.high,
        evidence=["repetition", "repeated filler"],
        recommendation="Tighten repeated lines.",
        confidence=0.9,
    )

    plan = planner.plan(_scorecard_for(placeholder, repetition))

    assert isinstance(plan, RepairPlan)
    assert "editorial_brief_lines" in plan.metadata
    assert "boundedness_notes" in plan.metadata
    assert len(plan.metadata["regression_checks"]) == 2
    assert "placeholder_collapse" in plan.metadata["precedent_keys"]
    assert "repetition_filler_overuse" in plan.metadata["precedent_keys"]
