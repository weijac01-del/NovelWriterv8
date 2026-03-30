"""Tests for the evaluation and repair subsystem.

Covers: models, registry, evaluators, scorecard builder,
cross-artifact checks, lineage tracker, and repair planner.
"""

from __future__ import annotations

import pytest

from novelwriter.evaluation.cross_artifact import CrossArtifactChecker
from novelwriter.evaluation.evaluators import (
    CompletenessEvaluator,
    ContinuityEvaluator,
    ContradictionDetector,
    PacingEvaluator,
    RevisionDeltaEvaluator,
    StyleFitEvaluator,
)
from novelwriter.evaluation.lineage import EvaluationLineageTracker
from novelwriter.evaluation.models import (
    ComparisonResult,
    EvaluationFinding,
    EvaluationLineageRecord,
    EvaluationResult,
    RepairPlan,
    RepairRecommendation,
    Scorecard,
    ScorecardEntry,
    Severity,
)
from novelwriter.evaluation.registry import (
    VALID_CATEGORIES,
    EvaluationRegistry,
    create_default_registry,
)
from novelwriter.evaluation.scorecard import ScorecardBuilder
from novelwriter.repair.planner import BoundedRepairPlanner

# =====================================================================
# Model tests
# =====================================================================


class TestModels:
    """Tests for evaluation Pydantic data models."""

    def test_severity_values(self):
        assert Severity.info.value == "info"
        assert Severity.critical.value == "critical"

    def test_evaluation_finding_defaults(self):
        f = EvaluationFinding(
            finding_id="f1",
            evaluator_id="ev1",
            category="continuity",
            title="Test",
            description="desc",
            severity=Severity.low,
            evidence=["e1"],
        )
        assert f.confidence == 0.8
        assert f.location is None
        assert f.recommendation is None

    def test_evaluation_result_fields(self):
        r = EvaluationResult(
            evaluator_id="ev1",
            category="continuity",
            score=0.9,
            passed=True,
            evaluated_at="2025-01-01T00:00:00+00:00",
        )
        assert r.findings == []
        assert r.metadata == {}

    def test_scorecard_entry_defaults(self):
        e = ScorecardEntry(
            category="pacing",
            score=0.75,
            passed=True,
        )
        assert e.weight == 1.0
        assert e.findings_count == 0
        assert e.evaluator_id == ""

    def test_scorecard_fields(self):
        sc = Scorecard(
            scorecard_id="sc1",
            target_artifact_id="art1",
            target_artifact_type="scene",
            overall_score=0.85,
            passed=True,
            entries=[],
            findings=[],
            recommendations=[],
            evaluated_at="2025-01-01T00:00:00+00:00",
            evaluator_ids=["ev1"],
        )
        assert sc.metadata == {}

    def test_comparison_result(self):
        cr = ComparisonResult(
            comparison_id="c1",
            rubric_id="r1",
            candidate_a_id="a",
            candidate_b_id="b",
            winner="a",
            score_a=0.8,
            score_b=0.7,
            tradeoffs=[],
            category_scores={},
            rationale="A is better",
            evaluated_at="2025-01-01T00:00:00+00:00",
        )
        assert cr.winner == "a"

    def test_lineage_record_defaults(self):
        rec = EvaluationLineageRecord(
            lineage_id="l1",
            evaluation_id="e1",
            evaluator_id="ev1",
            target_artifact_id="art1",
            target_artifact_version="v1",
            created_at="2025-01-01T00:00:00+00:00",
        )
        assert rec.parent_artifact_id is None
        assert rec.scorecard_id is None
        assert rec.metadata == {}

    def test_repair_recommendation_defaults(self):
        rr = RepairRecommendation(
            recommendation_id="rr1",
            finding_id="f1",
            target_artifact_id="art1",
            issue_type="continuity",
            severity=Severity.high,
            repair_strategy="patch_text",
            description="Fix it",
        )
        assert rr.requires_regeneration is False
        assert rr.estimated_blast_radius == "local"
        assert rr.confidence == 0.7

    def test_repair_plan_fields(self):
        rp = RepairPlan(
            plan_id="rp1",
            source_scorecard_id="sc1",
            target_artifact_id="art1",
            recommendations=[],
            total_issues=0,
            regeneration_needed=False,
            manual_review_needed=False,
            priority_order=[],
            created_at="2025-01-01T00:00:00+00:00",
        )
        assert rp.metadata == {}

    def test_score_validation_bounds(self):
        with pytest.raises(ValueError):
            EvaluationResult(
                evaluator_id="ev1",
                category="c",
                score=1.5,
                passed=True,
                evaluated_at="2025-01-01",
            )
        with pytest.raises(ValueError):
            EvaluationResult(
                evaluator_id="ev1",
                category="c",
                score=-0.1,
                passed=True,
                evaluated_at="2025-01-01",
            )


# =====================================================================
# Registry tests
# =====================================================================


class TestRegistry:
    """Tests for EvaluationRegistry."""

    def test_register_and_get(self):
        registry = EvaluationRegistry()
        ev = ContinuityEvaluator()
        registry.register(ev)
        assert registry.get("continuity_evaluator") is ev

    def test_get_missing_raises(self):
        registry = EvaluationRegistry()
        with pytest.raises(KeyError):
            registry.get("nonexistent")

    def test_duplicate_register_raises(self):
        registry = EvaluationRegistry()
        ev = ContinuityEvaluator()
        registry.register(ev)
        with pytest.raises(ValueError):
            registry.register(ev)

    def test_get_by_category(self):
        registry = create_default_registry()
        cont = registry.get_by_category("continuity")
        assert len(cont) == 1
        assert cont[0].evaluator_id == "continuity_evaluator"

    def test_list_all(self):
        registry = create_default_registry()
        assert len(registry.list_all()) == 12

    def test_validate_default_registry(self):
        registry = create_default_registry()
        errors = registry.validate()
        assert errors == []

    def test_valid_categories_constant(self):
        assert "continuity" in VALID_CATEGORIES
        assert "contradiction" in VALID_CATEGORIES
        assert "style_fit" in VALID_CATEGORIES
        assert "pacing" in VALID_CATEGORIES
        assert "completeness" in VALID_CATEGORIES
        assert "revision_delta" in VALID_CATEGORIES

    def test_create_default_registry_has_all_categories(self):
        registry = create_default_registry()
        covered = {ev.category for ev in registry.list_all()}
        assert covered == set(VALID_CATEGORIES)


# =====================================================================
# Evaluator tests
# =====================================================================


class TestContinuityEvaluator:
    """Tests for ContinuityEvaluator."""

    def test_no_issues(self):
        ev = ContinuityEvaluator()
        result = ev.evaluate(
            {
                "text": "Alice walked through the forest.",
                "ledger_entries": [
                    {"name": "Alice", "state": "alive"},
                ],
            }
        )
        assert result.passed is True
        assert result.score == 1.0

    def test_detects_contradiction(self):
        ev = ContinuityEvaluator()
        result = ev.evaluate(
            {
                "text": "Alice is now dead.",
                "ledger_entries": [
                    {
                        "name": "Alice",
                        "state": "alive",
                        "contradicted_state": "dead",
                    },
                ],
            }
        )
        assert result.passed is False
        assert len(result.findings) == 1
        assert result.findings[0].severity == Severity.high

    def test_empty_inputs(self):
        ev = ContinuityEvaluator()
        result = ev.evaluate({"text": "", "ledger_entries": []})
        assert result.passed is True
        assert result.score == 1.0

    def test_properties(self):
        ev = ContinuityEvaluator()
        assert ev.evaluator_id == "continuity_evaluator"
        assert ev.category == "continuity"
        assert ev.required_inputs == ["text", "ledger_entries"]
        assert ev.output_schema_name == "EvaluationResult"


class TestContradictionDetector:
    """Tests for ContradictionDetector."""

    def test_no_contradictions(self):
        ev = ContradictionDetector()
        result = ev.evaluate(
            {
                "text": "Bob has blue eyes.",
                "facts": [
                    {"entity": "Bob", "value": "blue eyes"},
                ],
            }
        )
        assert result.passed is True

    def test_detects_contradiction(self):
        ev = ContradictionDetector()
        result = ev.evaluate(
            {
                "text": "Bob has brown eyes.",
                "facts": [
                    {
                        "entity": "Bob",
                        "value": "blue eyes",
                        "negated_value": "brown eyes",
                    },
                ],
            }
        )
        assert result.passed is False
        assert len(result.findings) == 1

    def test_entity_not_in_text(self):
        ev = ContradictionDetector()
        result = ev.evaluate(
            {
                "text": "Charlie walked away.",
                "facts": [
                    {
                        "entity": "Bob",
                        "value": "blue eyes",
                        "negated_value": "brown eyes",
                    },
                ],
            }
        )
        assert result.passed is True
        assert len(result.findings) == 0


class TestStyleFitEvaluator:
    """Tests for StyleFitEvaluator."""

    def test_passes_normal_text(self):
        ev = StyleFitEvaluator()
        text = (
            "The morning sun cast long shadows. "
            "Birds sang in the distance. "
            "She walked slowly through the meadow."
        )
        result = ev.evaluate({"text": text})
        assert result.passed is True
        assert result.score >= 0.7

    def test_flags_long_sentences(self):
        ev = StyleFitEvaluator()
        text = " ".join(["word"] * 50) + "."
        result = ev.evaluate(
            {"text": text},
            context={"max_avg_sentence_length": 10},
        )
        assert any("too long" in f.title.lower() for f in result.findings)

    def test_flags_short_sentences(self):
        ev = StyleFitEvaluator()
        text = "Go. Run. Stop. Now. Yes."
        result = ev.evaluate(
            {"text": text},
            context={"min_avg_sentence_length": 5},
        )
        assert any("too short" in f.title.lower() for f in result.findings)

    def test_tone_keyword_check(self):
        ev = StyleFitEvaluator()
        result = ev.evaluate(
            {"text": "The bright day was wonderful."},
            context={"target_tone": "melancholic"},
        )
        assert any("tone" in f.title.lower() for f in result.findings)


class TestPacingEvaluator:
    """Tests for PacingEvaluator."""

    def test_good_pacing(self):
        ev = PacingEvaluator()
        text = (
            "The door opened slowly.\n\n"
            "She stepped inside the room.\n\n"
            '"Hello," she said.\n\n'
            "The room was dark and cold."
        )
        result = ev.evaluate({"text": text})
        assert result.score >= 0.6

    def test_excessive_dialogue(self):
        ev = PacingEvaluator()
        lines = ['"Line of dialogue."'] * 20
        text = "\n".join(lines)
        result = ev.evaluate({"text": text})
        assert any("dialogue" in f.title.lower() for f in result.findings)

    def test_no_dialogue_long_text(self):
        ev = PacingEvaluator()
        text = "Word " * 200
        result = ev.evaluate({"text": text})
        assert any("no dialogue" in f.title.lower() for f in result.findings)

    def test_properties(self):
        ev = PacingEvaluator()
        assert ev.evaluator_id == "pacing_evaluator"
        assert ev.category == "pacing"


class TestCompletenessEvaluator:
    """Tests for CompletenessEvaluator."""

    def test_all_fields_present(self):
        ev = CompletenessEvaluator()
        result = ev.evaluate(
            {
                "artifact": {"title": "My Book", "author": "Me"},
                "required_fields": ["title", "author"],
            }
        )
        assert result.passed is True
        assert result.score == 1.0

    def test_missing_fields(self):
        ev = CompletenessEvaluator()
        result = ev.evaluate(
            {
                "artifact": {"title": "My Book"},
                "required_fields": ["title", "author", "genre"],
            }
        )
        assert result.passed is False
        assert len(result.findings) == 2

    def test_empty_string_counts_as_missing(self):
        ev = CompletenessEvaluator()
        result = ev.evaluate(
            {
                "artifact": {"title": ""},
                "required_fields": ["title"],
            }
        )
        assert result.passed is False

    def test_empty_list_counts_as_missing(self):
        ev = CompletenessEvaluator()
        result = ev.evaluate(
            {
                "artifact": {"tags": []},
                "required_fields": ["tags"],
            }
        )
        assert result.passed is False


class TestRevisionDeltaEvaluator:
    """Tests for RevisionDeltaEvaluator."""

    def test_good_revision(self):
        ev = RevisionDeltaEvaluator()
        result = ev.evaluate(
            {
                "original": "The cat sat on the mat quietly.",
                "revised": ("The tabby cat sat comfortably on " "the woven mat, purring quietly."),
                "issues_to_fix": ["add detail about the cat"],
            }
        )
        assert result.score > 0.5

    def test_no_change_detected(self):
        ev = RevisionDeltaEvaluator()
        text = "Same text."
        result = ev.evaluate(
            {
                "original": text,
                "revised": text,
                "issues_to_fix": [],
            }
        )
        assert result.passed is False
        assert any("no change" in f.title.lower() for f in result.findings)

    def test_excessive_content_loss(self):
        ev = RevisionDeltaEvaluator()
        result = ev.evaluate(
            {
                "original": "A long passage with many words " * 10,
                "revised": "Short.",
                "issues_to_fix": [],
            }
        )
        assert any("content loss" in f.title.lower() for f in result.findings)


# =====================================================================
# Scorecard builder tests
# =====================================================================


class TestScorecardBuilder:
    """Tests for ScorecardBuilder."""

    def _make_result(
        self,
        evaluator_id: str = "ev1",
        category: str = "continuity",
        score: float = 0.9,
        passed: bool = True,
        findings: list | None = None,
    ) -> EvaluationResult:
        return EvaluationResult(
            evaluator_id=evaluator_id,
            category=category,
            score=score,
            passed=passed,
            findings=findings or [],
            evaluated_at="2025-01-01T00:00:00+00:00",
        )

    def test_build_basic(self):
        builder = ScorecardBuilder()
        results = [
            self._make_result(score=0.9, passed=True),
            self._make_result(
                evaluator_id="ev2",
                category="pacing",
                score=0.8,
                passed=True,
            ),
        ]
        sc = builder.build("art1", "scene", results)
        assert sc.target_artifact_id == "art1"
        assert len(sc.entries) == 2
        assert sc.passed is True
        assert 0.0 <= sc.overall_score <= 1.0

    def test_build_fails_when_one_fails(self):
        builder = ScorecardBuilder()
        results = [
            self._make_result(score=0.9, passed=True),
            self._make_result(
                evaluator_id="ev2",
                category="pacing",
                score=0.3,
                passed=False,
            ),
        ]
        sc = builder.build("art1", "scene", results)
        assert sc.passed is False

    def test_build_collects_findings(self):
        finding = EvaluationFinding(
            finding_id="f1",
            evaluator_id="ev1",
            category="continuity",
            title="Issue",
            description="desc",
            severity=Severity.high,
            evidence=["e1"],
            recommendation="Fix it",
        )
        builder = ScorecardBuilder()
        results = [
            self._make_result(
                score=0.5,
                passed=False,
                findings=[finding],
            ),
        ]
        sc = builder.build("art1", "scene", results)
        assert len(sc.findings) == 1
        assert len(sc.recommendations) == 1

    def test_compare_a_wins(self):
        builder = ScorecardBuilder()
        sc_a = builder.build(
            "a",
            "scene",
            [
                self._make_result(score=0.95, passed=True),
            ],
        )
        sc_b = builder.build(
            "b",
            "scene",
            [
                self._make_result(score=0.5, passed=False),
            ],
        )
        cmp = builder.compare(sc_a, sc_b, "rubric1")
        assert cmp.winner == "a"
        assert cmp.score_a > cmp.score_b

    def test_compare_tie(self):
        builder = ScorecardBuilder()
        sc_a = builder.build(
            "a",
            "scene",
            [
                self._make_result(score=0.8, passed=True),
            ],
        )
        sc_b = builder.build(
            "b",
            "scene",
            [
                self._make_result(score=0.8, passed=True),
            ],
        )
        cmp = builder.compare(sc_a, sc_b, "rubric1")
        assert cmp.winner == "tie"

    def test_weighted_average(self):
        builder = ScorecardBuilder(category_weights={"continuity": 1.0, "pacing": 0.5})
        results = [
            self._make_result(
                category="continuity",
                score=1.0,
                passed=True,
            ),
            self._make_result(
                evaluator_id="ev2",
                category="pacing",
                score=0.0,
                passed=False,
            ),
        ]
        sc = builder.build("art1", "scene", results)
        # Weighted: (1.0*1.0 + 0.0*0.5) / 1.5 ≈ 0.667
        assert 0.6 <= sc.overall_score <= 0.7

    def test_build_raises_on_empty_results(self):
        builder = ScorecardBuilder()
        with pytest.raises(ValueError, match="no evaluation results"):
            builder.build("art1", "scene", [])


# =====================================================================
# Cross-artifact checker tests
# =====================================================================


class TestCrossArtifactChecker:
    """Tests for CrossArtifactChecker."""

    def test_scene_vs_spec_pass(self):
        checker = CrossArtifactChecker()
        result = checker.check_scene_vs_spec(
            scene={"pov": "Alice", "text": "A short scene."},
            spec={"characters": [{"name": "Alice"}]},
        )
        assert result.passed is True

    def test_scene_vs_spec_unknown_pov(self):
        checker = CrossArtifactChecker()
        result = checker.check_scene_vs_spec(
            scene={"pov": "Unknown", "text": "Some text."},
            spec={"characters": [{"name": "Alice"}]},
        )
        assert result.passed is False
        assert any("pov" in f.title.lower() for f in result.findings)

    def test_scene_vs_spec_word_limit(self):
        checker = CrossArtifactChecker()
        result = checker.check_scene_vs_spec(
            scene={"text": "word " * 200},
            spec={"max_scene_words": 100},
        )
        assert any("word limit" in f.title.lower() for f in result.findings)

    def test_chapter_vs_ledger_pass(self):
        checker = CrossArtifactChecker()
        result = checker.check_chapter_vs_ledger(
            chapter_text="Alice smiled brightly.",
            ledger_entries=[
                {"name": "Alice", "state": "happy"},
            ],
        )
        assert result.passed is True

    def test_chapter_vs_ledger_conflict(self):
        checker = CrossArtifactChecker()
        result = checker.check_chapter_vs_ledger(
            chapter_text="Alice was dead and cold.",
            ledger_entries=[
                {
                    "name": "Alice",
                    "state": "alive",
                    "contradicted_state": "dead",
                },
            ],
        )
        assert result.passed is False
        assert len(result.findings) == 1

    def test_revision_vs_parent_pass(self):
        checker = CrossArtifactChecker()
        result = checker.check_revision_vs_parent(
            revision={"text": "Improved text with more detail."},
            parent={"text": "Old text.", "issues": []},
        )
        assert result.passed is True

    def test_revision_vs_parent_no_change(self):
        checker = CrossArtifactChecker()
        result = checker.check_revision_vs_parent(
            revision={"text": "Same."},
            parent={"text": "Same.", "issues": []},
        )
        assert result.passed is False
        assert any("no change" in f.title.lower() for f in result.findings)


# =====================================================================
# Lineage tracker tests
# =====================================================================


class TestLineageTracker:
    """Tests for EvaluationLineageTracker."""

    def test_record_and_get_history(self):
        tracker = EvaluationLineageTracker()
        rec = tracker.record(
            evaluation_id="eval1",
            evaluator_id="ev1",
            target_artifact_id="art1",
            target_artifact_version="v1",
        )
        assert rec.lineage_id
        assert rec.evaluation_id == "eval1"

        history = tracker.get_history("art1")
        assert len(history) == 1

    def test_get_by_evaluation(self):
        tracker = EvaluationLineageTracker()
        tracker.record(
            evaluation_id="eval1",
            evaluator_id="ev1",
            target_artifact_id="art1",
            target_artifact_version="v1",
        )
        found = tracker.get_by_evaluation("eval1")
        assert found is not None
        assert found.evaluator_id == "ev1"

    def test_get_by_evaluation_not_found(self):
        tracker = EvaluationLineageTracker()
        assert tracker.get_by_evaluation("nope") is None

    def test_multiple_records_per_artifact(self):
        tracker = EvaluationLineageTracker()
        tracker.record(
            evaluation_id="e1",
            evaluator_id="ev1",
            target_artifact_id="art1",
            target_artifact_version="v1",
        )
        tracker.record(
            evaluation_id="e2",
            evaluator_id="ev2",
            target_artifact_id="art1",
            target_artifact_version="v2",
        )
        history = tracker.get_history("art1")
        assert len(history) == 2

    def test_optional_fields(self):
        tracker = EvaluationLineageTracker()
        rec = tracker.record(
            evaluation_id="e1",
            evaluator_id="ev1",
            target_artifact_id="art1",
            target_artifact_version="v1",
            parent_artifact_id="parent1",
            scorecard_id="sc1",
            metadata={"key": "value"},
        )
        assert rec.parent_artifact_id == "parent1"
        assert rec.scorecard_id == "sc1"
        assert rec.metadata == {"key": "value"}


# =====================================================================
# Repair planner tests
# =====================================================================


class TestBoundedRepairPlanner:
    """Tests for BoundedRepairPlanner."""

    def _make_scorecard(
        self,
        findings: list[EvaluationFinding] | None = None,
    ) -> Scorecard:
        return Scorecard(
            scorecard_id="sc1",
            target_artifact_id="art1",
            target_artifact_type="scene",
            overall_score=0.5,
            passed=False,
            entries=[],
            findings=findings or [],
            recommendations=[],
            evaluated_at="2025-01-01T00:00:00+00:00",
            evaluator_ids=["ev1"],
        )

    def test_empty_scorecard(self):
        planner = BoundedRepairPlanner()
        plan = planner.plan(self._make_scorecard())
        assert plan.total_issues == 0
        assert plan.recommendations == []

    def test_critical_finding_produces_recommendation(self):
        finding = EvaluationFinding(
            finding_id="f1",
            evaluator_id="ev1",
            category="continuity",
            title="Critical issue",
            description="Something critical",
            severity=Severity.critical,
            evidence=["e1"],
            confidence=0.5,
        )
        planner = BoundedRepairPlanner()
        plan = planner.plan(self._make_scorecard([finding]))
        assert plan.total_issues == 1
        rec = plan.recommendations[0]
        assert rec.severity == Severity.critical
        assert rec.finding_id == "f1"

    def test_high_finding_produces_recommendation(self):
        finding = EvaluationFinding(
            finding_id="f2",
            evaluator_id="ev1",
            category="contradiction",
            title="High issue",
            description="Something high",
            severity=Severity.high,
            evidence=["e1"],
        )
        planner = BoundedRepairPlanner()
        plan = planner.plan(self._make_scorecard([finding]))
        assert plan.total_issues == 1

    def test_medium_finding_ignored(self):
        finding = EvaluationFinding(
            finding_id="f3",
            evaluator_id="ev1",
            category="pacing",
            title="Medium issue",
            description="Something medium",
            severity=Severity.medium,
            evidence=["e1"],
        )
        planner = BoundedRepairPlanner()
        plan = planner.plan(self._make_scorecard([finding]))
        assert plan.total_issues == 0

    def test_priority_ordering(self):
        findings = [
            EvaluationFinding(
                finding_id="f_high",
                evaluator_id="ev1",
                category="pacing",
                title="High",
                description="d",
                severity=Severity.high,
                evidence=["e"],
                confidence=0.9,
            ),
            EvaluationFinding(
                finding_id="f_crit",
                evaluator_id="ev1",
                category="continuity",
                title="Critical",
                description="d",
                severity=Severity.critical,
                evidence=["e"],
                confidence=0.4,
            ),
        ]
        planner = BoundedRepairPlanner()
        plan = planner.plan(self._make_scorecard(findings))
        assert len(plan.recommendations) == 2
        # Critical should come first
        assert plan.recommendations[0].severity == Severity.critical

    def test_regeneration_flag(self):
        finding = EvaluationFinding(
            finding_id="f1",
            evaluator_id="ev1",
            category="continuity",
            title="Critical low-confidence",
            description="d",
            severity=Severity.critical,
            evidence=["e"],
            confidence=0.4,
        )
        planner = BoundedRepairPlanner()
        plan = planner.plan(self._make_scorecard([finding]))
        assert plan.regeneration_needed is True

    def test_manual_review_flag(self):
        finding = EvaluationFinding(
            finding_id="f1",
            evaluator_id="ev1",
            category="contradiction",
            title="High med-confidence",
            description="d",
            severity=Severity.high,
            evidence=["e"],
            confidence=0.5,
        )
        planner = BoundedRepairPlanner()
        plan = planner.plan(self._make_scorecard([finding]))
        assert plan.manual_review_needed is True

    def test_blast_radius_critical_is_global(self):
        finding = EvaluationFinding(
            finding_id="f1",
            evaluator_id="ev1",
            category="continuity",
            title="Critical",
            description="d",
            severity=Severity.critical,
            evidence=["e"],
        )
        planner = BoundedRepairPlanner()
        plan = planner.plan(self._make_scorecard([finding]))
        rec = plan.recommendations[0]
        assert rec.estimated_blast_radius == "global"

    def test_plan_ids_are_unique(self):
        planner = BoundedRepairPlanner()
        p1 = planner.plan(self._make_scorecard())
        p2 = planner.plan(self._make_scorecard())
        assert p1.plan_id != p2.plan_id


# =====================================================================
# Package-level import tests
# =====================================================================


class TestPackageImports:
    """Verify that package __init__ exports work."""

    def test_evaluation_package_imports(self):
        from novelwriter.evaluation import (
            EvaluationRegistry,
        )

        assert EvaluationRegistry is not None

    def test_repair_package_imports(self):
        from novelwriter.repair import BoundedRepairPlanner

        assert BoundedRepairPlanner is not None
