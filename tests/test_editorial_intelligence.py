"""Tests for the Editorial Intelligence and Automation layer.

Covers: data models, EditorialGatekeeper policy enforcement,
EditorialDecisionLog traceability, StyleConsistencyAnalyzer,
EditorialIntelligenceEngine brief/report generation, governance
gates, persistence, and narrative intelligence reports.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from novelwriter.ai.executor import AIExecutor
from novelwriter.ai.models import AILayerConfig, AIMode
from novelwriter.editorial_intelligence import (
    DecisionType,
    EditorialBrief,
    EditorialCategory,
    EditorialDecision,
    EditorialDecisionLog,
    EditorialFinding,
    EditorialGatekeeper,
    EditorialIntelligenceEngine,
    EditorialSeverity,
    GatekeeperPolicy,
    GateVerdict,
    NarrativeIntelligenceReport,
    StyleConsistencyAnalyzer,
    StyleConsistencyScore,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def mock_executor() -> AIExecutor:
    """Create a mock-mode AIExecutor for testing."""
    return AIExecutor(AILayerConfig(mode=AIMode.mock, persist_records=False))


@pytest.fixture()
def sample_chapters() -> list[dict[str, str]]:
    """Sample chapter data for testing."""
    return [
        {
            "chapter_number": "1",
            "text": (
                "The studio still smelled of ink and old paper. Elena stood in the doorway, "
                "one hand on the frame, as if the threshold itself might give way beneath her. "
                "Three months since Marcus had died."
            ),
        },
        {
            "chapter_number": "2",
            "text": (
                "Elena picked up a pen. The blank paper seemed to pulse with possibility. "
                "She drew a coastline that didn't exist, a harbor that had never been charted."
            ),
        },
        {
            "chapter_number": "3",
            "text": (
                "David Chen arrived with rain on his shoulders and a commission in his briefcase. "
                "His reputation preceded him — the cartographer's cartographer."
            ),
        },
    ]


@pytest.fixture()
def default_policy() -> GatekeeperPolicy:
    return GatekeeperPolicy()


@pytest.fixture()
def strict_policy() -> GatekeeperPolicy:
    return GatekeeperPolicy(
        require_spec_lock=True,
        require_qa_pass=True,
        max_auto_decisions=3,
        blocked_categories=["voice"],
        min_confidence_for_auto=0.9,
    )


def test_editorial_intelligence_default_constructor_uses_mock_executor() -> None:
    engine = EditorialIntelligenceEngine()
    assert engine.executor.config.mode == AIMode.mock


# =====================================================================
# Enum / Model tests
# =====================================================================


class TestEnums:
    """Test enum values and membership."""

    def test_editorial_severity_values(self):
        assert EditorialSeverity.critical.value == "critical"
        assert EditorialSeverity.info.value == "info"

    def test_editorial_category_values(self):
        assert EditorialCategory.style_consistency.value == "style_consistency"
        assert EditorialCategory.tension_arc.value == "tension_arc"
        assert EditorialCategory.reader_engagement.value == "reader_engagement"

    def test_decision_type_values(self):
        assert DecisionType.recommendation.value == "recommendation"
        assert DecisionType.auto_applied.value == "auto_applied"
        assert DecisionType.gated.value == "gated"
        assert DecisionType.deferred.value == "deferred"

    def test_gate_verdict_values(self):
        assert GateVerdict.approved.value == "approved"
        assert GateVerdict.blocked.value == "blocked"
        assert GateVerdict.conditional.value == "conditional"


class TestEditorialFinding:
    """Test EditorialFinding model."""

    def test_create_finding(self):
        f = EditorialFinding(
            finding_id="f-001",
            category=EditorialCategory.pacing,
            severity=EditorialSeverity.medium,
            title="Slow middle section",
            description="Chapters 4-6 drag.",
        )
        assert f.finding_id == "f-001"
        assert f.category == EditorialCategory.pacing
        assert f.severity == EditorialSeverity.medium

    def test_finding_defaults(self):
        f = EditorialFinding(
            finding_id="f-002",
            category=EditorialCategory.voice,
            severity=EditorialSeverity.low,
            title="Minor voice inconsistency",
            description="Slight shift in narrative distance.",
        )
        assert f.evidence == ""
        assert f.location == ""
        assert f.recommendation == ""


class TestStyleConsistencyScore:
    """Test StyleConsistencyScore model."""

    def test_create_score(self):
        s = StyleConsistencyScore(
            target_id="manuscript",
            overall_score=0.85,
            voice_consistency=0.90,
            tone_consistency=0.80,
            pacing_consistency=0.82,
            diction_consistency=0.88,
        )
        assert s.overall_score == 0.85
        assert s.voice_consistency == 0.90
        assert len(s.findings) == 0

    def test_score_with_findings(self):
        f = EditorialFinding(
            finding_id="s-001",
            category=EditorialCategory.style_consistency,
            severity=EditorialSeverity.low,
            title="Test",
            description="Test finding",
        )
        s = StyleConsistencyScore(
            target_id="ch-1",
            overall_score=0.75,
            voice_consistency=0.70,
            tone_consistency=0.80,
            pacing_consistency=0.75,
            diction_consistency=0.75,
            findings=[f],
        )
        assert len(s.findings) == 1
        assert s.findings[0].finding_id == "s-001"


class TestEditorialBrief:
    """Test EditorialBrief model."""

    def test_create_brief(self):
        b = EditorialBrief(
            brief_id="brief-001",
            run_id="run-001",
            overall_quality_score=0.82,
            strengths=["Good pacing"],
            weaknesses=["Flat characters"],
            recommendations=["Add depth to secondary cast"],
        )
        assert b.brief_id == "brief-001"
        assert b.overall_quality_score == 0.82
        assert len(b.strengths) == 1
        assert len(b.recommendations) == 1

    def test_brief_serialization(self):
        b = EditorialBrief(
            brief_id="brief-002",
            run_id="run-002",
            overall_quality_score=0.75,
        )
        data = json.loads(b.model_dump_json())
        assert data["brief_id"] == "brief-002"
        assert "generated_at" in data


class TestNarrativeIntelligenceReport:
    """Test NarrativeIntelligenceReport model."""

    def test_create_report(self):
        r = NarrativeIntelligenceReport(
            report_id="narr-001",
            run_id="run-001",
            narrative_health_score=0.80,
            continuity_score=0.85,
            engagement_score=0.78,
            structure_score=0.82,
            character_depth_score=0.75,
        )
        assert r.narrative_health_score == 0.80
        assert r.continuity_score == 0.85


# =====================================================================
# GatekeeperPolicy tests
# =====================================================================


class TestGatekeeperPolicy:
    """Test GatekeeperPolicy model."""

    def test_default_policy(self, default_policy: GatekeeperPolicy):
        assert default_policy.require_spec_lock is True
        assert default_policy.require_qa_pass is False
        assert default_policy.max_auto_decisions == 10
        assert default_policy.min_confidence_for_auto == 0.8

    def test_strict_policy(self, strict_policy: GatekeeperPolicy):
        assert strict_policy.require_qa_pass is True
        assert strict_policy.max_auto_decisions == 3
        assert "voice" in strict_policy.blocked_categories


# =====================================================================
# EditorialGatekeeper tests
# =====================================================================


class TestEditorialGatekeeper:
    """Test EditorialGatekeeper policy enforcement."""

    def test_approved_preconditions(self):
        gk = EditorialGatekeeper()
        verdict, reason = gk.check_preconditions(spec_locked=True)
        assert verdict == GateVerdict.approved
        assert "met" in reason.lower()

    def test_blocked_without_spec_lock(self):
        gk = EditorialGatekeeper()
        verdict, reason = gk.check_preconditions(spec_locked=False)
        assert verdict == GateVerdict.blocked
        assert "spec" in reason.lower()

    def test_blocked_without_qa_pass(self):
        policy = GatekeeperPolicy(require_qa_pass=True)
        gk = EditorialGatekeeper(policy)
        verdict, reason = gk.check_preconditions(spec_locked=True, qa_passed=False)
        assert verdict == GateVerdict.blocked
        assert "QA" in reason

    def test_conditional_on_auto_limit(self):
        policy = GatekeeperPolicy(max_auto_decisions=5)
        gk = EditorialGatekeeper(policy)
        verdict, reason = gk.check_preconditions(spec_locked=True, auto_count=5)
        assert verdict == GateVerdict.conditional
        assert "limit" in reason.lower()

    def test_evaluate_decision_auto_approved(self):
        gk = EditorialGatekeeper()
        dt, verdict, rationale = gk.evaluate_decision(
            category=EditorialCategory.pacing,
            confidence=0.9,
            spec_locked=True,
        )
        assert dt == DecisionType.auto_applied
        assert verdict == GateVerdict.approved

    def test_evaluate_decision_low_confidence(self):
        gk = EditorialGatekeeper()
        dt, verdict, rationale = gk.evaluate_decision(
            category=EditorialCategory.pacing,
            confidence=0.5,
            spec_locked=True,
        )
        assert dt == DecisionType.recommendation
        assert verdict == GateVerdict.conditional
        assert "confidence" in rationale.lower() or "threshold" in rationale.lower()

    def test_evaluate_decision_blocked_category(self):
        policy = GatekeeperPolicy(blocked_categories=["voice"])
        gk = EditorialGatekeeper(policy)
        dt, verdict, rationale = gk.evaluate_decision(
            category=EditorialCategory.voice,
            confidence=0.95,
            spec_locked=True,
        )
        assert dt == DecisionType.recommendation
        assert "restricted" in rationale.lower()

    def test_evaluate_decision_no_spec_lock(self):
        gk = EditorialGatekeeper()
        dt, verdict, rationale = gk.evaluate_decision(
            category=EditorialCategory.structure,
            confidence=0.9,
            spec_locked=False,
        )
        assert dt == DecisionType.gated
        assert verdict == GateVerdict.blocked

    def test_evaluate_decision_auto_limit_reached(self):
        policy = GatekeeperPolicy(max_auto_decisions=2)
        gk = EditorialGatekeeper(policy)
        dt, verdict, rationale = gk.evaluate_decision(
            category=EditorialCategory.pacing,
            confidence=0.9,
            spec_locked=True,
            current_auto_count=2,
        )
        assert dt == DecisionType.deferred
        assert verdict == GateVerdict.conditional


# =====================================================================
# EditorialDecisionLog tests
# =====================================================================


class TestEditorialDecisionLog:
    """Test EditorialDecisionLog traceability."""

    def _make_decision(
        self,
        run_id: str = "run-001",
        decision_type: DecisionType = DecisionType.recommendation,
        category: EditorialCategory = EditorialCategory.pacing,
    ) -> EditorialDecision:
        return EditorialDecision(
            decision_id=f"dec-{run_id}-{category.value}",
            run_id=run_id,
            decision_type=decision_type,
            category=category,
            action="Test action",
            rationale="Test rationale",
        )

    def test_log_and_retrieve(self):
        log = EditorialDecisionLog()
        d = self._make_decision()
        log.log(d)
        assert len(log.decisions) == 1
        assert log.decisions[0].decision_id == d.decision_id

    def test_get_by_run(self):
        log = EditorialDecisionLog()
        log.log(self._make_decision(run_id="run-001"))
        log.log(self._make_decision(run_id="run-002"))
        log.log(self._make_decision(run_id="run-001"))
        assert len(log.get_by_run("run-001")) == 2
        assert len(log.get_by_run("run-002")) == 1

    def test_get_by_category(self):
        log = EditorialDecisionLog()
        log.log(self._make_decision(category=EditorialCategory.pacing))
        log.log(self._make_decision(category=EditorialCategory.voice))
        log.log(self._make_decision(category=EditorialCategory.pacing))
        assert len(log.get_by_category(EditorialCategory.pacing)) == 2
        assert len(log.get_by_category(EditorialCategory.voice)) == 1

    def test_get_auto_applied(self):
        log = EditorialDecisionLog()
        log.log(self._make_decision(decision_type=DecisionType.auto_applied))
        log.log(self._make_decision(decision_type=DecisionType.recommendation))
        log.log(self._make_decision(decision_type=DecisionType.auto_applied))
        assert len(log.get_auto_applied()) == 2
        assert log.count_auto_applied("run-001") == 2

    def test_to_dict_list(self):
        log = EditorialDecisionLog()
        log.log(self._make_decision())
        result = log.to_dict_list()
        assert isinstance(result, list)
        assert len(result) == 1
        assert "decision_id" in result[0]

    def test_persist(self, tmp_path: Path):
        log = EditorialDecisionLog()
        log.log(self._make_decision())
        log.log(self._make_decision(run_id="run-002"))
        path = log.persist(tmp_path / "decisions.json")
        assert path.exists()
        data = json.loads(path.read_text())
        assert len(data) == 2

    def test_empty_log(self):
        log = EditorialDecisionLog()
        assert log.decisions == []
        assert log.get_by_run("any") == []
        assert log.count_auto_applied("any") == 0


# =====================================================================
# StyleConsistencyAnalyzer tests
# =====================================================================


class TestStyleConsistencyAnalyzer:
    """Test StyleConsistencyAnalyzer with mock executor."""

    def test_analyze_chapters(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        analyzer = StyleConsistencyAnalyzer(mock_executor)
        score = analyzer.analyze_chapters(sample_chapters, "Literary fiction style")
        assert isinstance(score, StyleConsistencyScore)
        assert 0.0 <= score.overall_score <= 1.0
        assert 0.0 <= score.voice_consistency <= 1.0
        assert 0.0 <= score.tone_consistency <= 1.0
        assert 0.0 <= score.pacing_consistency <= 1.0
        assert 0.0 <= score.diction_consistency <= 1.0

    def test_analyze_empty_chapters(self, mock_executor: AIExecutor):
        analyzer = StyleConsistencyAnalyzer(mock_executor)
        score = analyzer.analyze_chapters([])
        assert score.overall_score == 0.0
        assert score.voice_consistency == 0.0

    def test_analyze_with_run_id(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        analyzer = StyleConsistencyAnalyzer(mock_executor)
        score = analyzer.analyze_chapters(sample_chapters, run_id="run-test")
        assert isinstance(score, StyleConsistencyScore)
        # Verify executor recorded the call with correct run_id
        records = mock_executor.records
        assert len(records) == 1
        assert records[-1].run_id == "run-test"

    def test_analyze_produces_findings(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        analyzer = StyleConsistencyAnalyzer(mock_executor)
        score = analyzer.analyze_chapters(sample_chapters)
        # Mock produces findings from editorial_style_analysis stage
        assert isinstance(score.findings, list)


# =====================================================================
# EditorialIntelligenceEngine tests
# =====================================================================


class TestEditorialIntelligenceEngine:
    """Test the main EditorialIntelligenceEngine orchestrator."""

    def test_generate_brief(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        brief = engine.generate_brief(
            run_id="run-001",
            chapters=sample_chapters,
            spec_locked=True,
            manuscript_title="Paper Territories",
        )
        assert isinstance(brief, EditorialBrief)
        assert brief.run_id == "run-001"
        assert brief.manuscript_title == "Paper Territories"
        assert 0.0 <= brief.overall_quality_score <= 1.0
        assert brief.chapter_count == 3
        assert brief.word_count > 0

    def test_generate_brief_blocked_without_spec_lock(self, mock_executor: AIExecutor):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        brief = engine.generate_brief(
            run_id="run-blocked",
            spec_locked=False,
        )
        assert brief.overall_quality_score == 0.0
        assert brief.governance_metadata["gate_verdict"] == "blocked"
        assert "spec" in brief.governance_metadata["gate_reason"].lower()

    def test_generate_brief_with_qa_results(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        qa = {"overall_status": "pass", "checks_passed": 5, "checks_total": 5}
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        brief = engine.generate_brief(
            run_id="run-qa",
            chapters=sample_chapters,
            spec_locked=True,
            qa_results=qa,
        )
        assert brief.qa_summary == qa

    def test_generate_brief_with_revision_results(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        rev = {"cycles": 2, "issues_fixed": 3}
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        brief = engine.generate_brief(
            run_id="run-rev",
            chapters=sample_chapters,
            spec_locked=True,
            revision_results=rev,
        )
        assert brief.revision_summary == rev

    def test_brief_governance_metadata(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        brief = engine.generate_brief(
            run_id="run-gov",
            chapters=sample_chapters,
            spec_locked=True,
        )
        gm = brief.governance_metadata
        assert gm["gate_verdict"] == "approved"
        assert gm["spec_locked"] is True
        assert gm["generated_by"] == "EditorialIntelligenceEngine"
        assert gm["version"] == "1.0.0"

    def test_brief_tracks_in_engine(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        engine.generate_brief(run_id="run-a", chapters=sample_chapters, spec_locked=True)
        engine.generate_brief(run_id="run-b", chapters=sample_chapters, spec_locked=True)
        assert len(engine.briefs) == 2

    def test_generate_narrative_report(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        report = engine.generate_narrative_report(
            run_id="run-narr",
            chapters=sample_chapters,
            spec_locked=True,
        )
        assert isinstance(report, NarrativeIntelligenceReport)
        assert 0.0 <= report.narrative_health_score <= 1.0
        assert 0.0 <= report.continuity_score <= 1.0
        assert 0.0 <= report.engagement_score <= 1.0
        assert 0.0 <= report.structure_score <= 1.0
        assert 0.0 <= report.character_depth_score <= 1.0

    def test_narrative_report_blocked_without_spec(self, mock_executor: AIExecutor):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        report = engine.generate_narrative_report(
            run_id="run-blocked",
            spec_locked=False,
        )
        assert report.narrative_health_score == 0.0
        assert report.continuity_score == 0.0

    def test_decisions_logged(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        engine.generate_brief(
            run_id="run-dec",
            chapters=sample_chapters,
            spec_locked=True,
        )
        decisions = engine.decision_log.get_by_run("run-dec")
        assert isinstance(decisions, list)
        # Decisions are generated from findings
        for d in decisions:
            assert isinstance(d, EditorialDecision)
            assert d.run_id == "run-dec"

    def test_persist_brief(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
        tmp_path: Path,
    ):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        brief = engine.generate_brief(
            run_id="run-persist",
            chapters=sample_chapters,
            spec_locked=True,
        )
        path = engine.persist_brief(brief, tmp_path / "briefs")
        assert path.exists()
        data = json.loads(path.read_text())
        assert data["run_id"] == "run-persist"

    def test_persist_report(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
        tmp_path: Path,
    ):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        report = engine.generate_narrative_report(
            run_id="run-persist-r",
            chapters=sample_chapters,
            spec_locked=True,
        )
        path = engine.persist_report(report, tmp_path / "reports")
        assert path.exists()
        data = json.loads(path.read_text())
        assert data["run_id"] == "run-persist-r"

    def test_custom_policy(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
    ):
        policy = GatekeeperPolicy(
            max_auto_decisions=1,
            min_confidence_for_auto=0.99,
        )
        engine = EditorialIntelligenceEngine(executor=mock_executor, policy=policy)
        brief = engine.generate_brief(
            run_id="run-strict",
            chapters=sample_chapters,
            spec_locked=True,
        )
        assert isinstance(brief, EditorialBrief)
        # With high confidence threshold, most decisions should be recommendations
        decisions = engine.decision_log.get_by_run("run-strict")
        auto = [d for d in decisions if d.decision_type == DecisionType.auto_applied]
        # At most 1 auto-applied due to limit
        assert len(auto) <= 1

    def test_engine_default_construction(self):
        engine = EditorialIntelligenceEngine()
        assert engine.executor is not None
        assert engine.gatekeeper is not None
        assert engine.decision_log is not None

    def test_brief_no_chapters(self, mock_executor: AIExecutor):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        brief = engine.generate_brief(
            run_id="run-empty",
            spec_locked=True,
        )
        assert brief.word_count == 0
        assert brief.chapter_count == 0

    def test_generate_brief_auto_assigns_run_id(self, mock_executor: AIExecutor):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        brief = engine.generate_brief(spec_locked=True)
        assert brief.run_id.startswith("run-")

    def test_decision_log_persist(
        self,
        mock_executor: AIExecutor,
        sample_chapters: list[dict[str, str]],
        tmp_path: Path,
    ):
        engine = EditorialIntelligenceEngine(executor=mock_executor)
        engine.generate_brief(
            run_id="run-log",
            chapters=sample_chapters,
            spec_locked=True,
        )
        path = engine.decision_log.persist(tmp_path / "log.json")
        assert path.exists()
        data = json.loads(path.read_text())
        assert isinstance(data, list)
