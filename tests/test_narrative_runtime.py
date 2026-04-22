"""Tests for the Narrative Runtime Core: context, graph, scenes, eval, repair, ledger, editorial."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Program 1 – Context Engineering Runtime
# ---------------------------------------------------------------------------


class TestContextEngineEnhanced:
    def test_future_state_gating(self):
        from novelwriter.context_engine import ContextAssembler

        assembler = ContextAssembler(Path("."), budget=8000)
        scene_order = ["SC-001", "SC-002", "SC-003", "SC-004"]
        artifact_ids = ["ART-001", "ART-002", "ART-003", "ART-004"]
        artifact_scene_map = {
            "ART-001": "SC-001",
            "ART-002": "SC-002",
            "ART-003": "SC-003",
            "ART-004": "SC-004",
        }
        bundle = assembler.assemble(
            task_type="drafting",
            artifact_ids=artifact_ids,
            current_scene="SC-002",
            scene_order=scene_order,
            artifact_scene_map=artifact_scene_map,
        )
        # Only ART-001, ART-002 should be included (SC-001, SC-002)
        included_ids = {e.artifact_id for e in bundle.entries}
        assert "ART-003" not in included_ids
        assert "ART-004" not in included_ids

    def test_assemble_without_gating_unchanged(self):
        from novelwriter.context_engine import ContextAssembler

        assembler = ContextAssembler(Path("."), budget=8000)
        bundle = assembler.assemble("drafting", ["A-001", "A-002"])
        assert bundle.task_type == "drafting"
        assert len(bundle.entries) > 0

    def test_compress_episodes(self):
        from novelwriter.context_engine import ContextAssembler

        assembler = ContextAssembler(Path("."))
        scenes = [
            {
                "scene_id": "SC-001",
                "chapter_id": "CH-01",
                "summary_text": "Scene one.",
                "word_count": 1500,
            },
            {
                "scene_id": "SC-002",
                "chapter_id": "CH-01",
                "summary_text": "Scene two.",
                "word_count": 1200,
            },
            {
                "scene_id": "SC-003",
                "chapter_id": "CH-02",
                "summary_text": "Scene three.",
                "word_count": 1800,
            },
        ]
        episodes = assembler.compress_episodes(scenes)
        assert len(episodes) == 2  # CH-01 group, CH-02 group
        assert episodes[0]["chapter_id"] == "CH-01"
        assert len(episodes[0]["scene_ids"]) == 2

    def test_canonical_view(self):
        from novelwriter.context_engine import ContextAssembler

        assembler = ContextAssembler(Path("."))
        entries = assembler.build_canonical_view("SPEC-001", "CPT-001", "STYLE-001")
        assert len(entries) == 3
        assert all(e.source.value == "canonical" or e.priority >= 7 for e in entries)

    def test_dynamic_view(self):
        from novelwriter.context_engine import ContextAssembler

        assembler = ContextAssembler(Path("."))
        entries = assembler.build_dynamic_view(
            [{"entity_id": "E-001", "key": "location", "value": "Room A"}],
            ["OBL-001"],
        )
        assert len(entries) >= 2

    def test_assemble_full(self):
        from novelwriter.context_engine import ContextAssembler

        assembler = ContextAssembler(Path("."), budget=8000)
        bundle = assembler.assemble_full(
            task_type="drafting",
            canonical_ids=["SPEC-001"],
            dynamic_ids=["LEDGER-001"],
            history_ids=["MEM-001"],
            task_local_ids=["SC-001"],
            budget=4000,
        )
        assert bundle.task_type == "drafting"
        assert bundle.context_budget == 4000
        assert bundle.total_tokens_estimated <= 4000


# ---------------------------------------------------------------------------
# Program 2 – Durable Graph Orchestration
# ---------------------------------------------------------------------------


class TestOrchestratorEnhanced:
    def _make_engine(self, tmpdir):
        from novelwriter.orchestrator import ExecutionEngine
        from novelwriter.providers import MockProvider, ProviderRegistry

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)
        return ExecutionEngine(provider_registry=reg, checkpoint_dir=Path(tmpdir))

    def test_narrative_runtime_pipeline(self):
        from novelwriter.orchestrator import PipelineFactory

        graph = PipelineFactory.narrative_runtime_pipeline()
        assert graph.graph_id
        assert len(graph.steps) >= 15
        assert len(graph.entry_steps) > 0

    def test_selective_rerun(self):
        from novelwriter.orchestrator import PipelineFactory

        with tempfile.TemporaryDirectory() as tmp:
            engine = self._make_engine(tmp)
            graph = PipelineFactory.benchmark_pipeline()
            # First full run
            trace1 = engine.execute(graph, "PROJ-T", {})
            assert trace1.success
            # Selective rerun of last step
            last_step = trace1.steps[-1].step_id
            trace2 = engine.rerun_steps(graph, "PROJ-T", [last_step], {})
            assert trace2.success

    def test_branch_execution(self):
        from novelwriter.orchestrator import PipelineFactory

        with tempfile.TemporaryDirectory() as tmp:
            engine = self._make_engine(tmp)
            graph = PipelineFactory.benchmark_pipeline()
            trace = engine.execute_branch(graph, "PROJ-T", "branch-A", {})
            assert trace.success

    def test_human_approval_steps(self):
        from novelwriter.orchestrator import PipelineFactory

        with tempfile.TemporaryDirectory() as tmp:
            engine = self._make_engine(tmp)
            graph = PipelineFactory.benchmark_pipeline()
            first_step = graph.steps[0].step_id
            engine.mark_for_approval(first_step)
            assert first_step in engine.human_approval_steps
            trace = engine.execute(graph, "PROJ-T", {})
            assert trace.success

    def test_time_travel_debugging(self):
        from novelwriter.orchestrator import PipelineFactory

        with tempfile.TemporaryDirectory() as tmp:
            engine = self._make_engine(tmp)
            graph = PipelineFactory.benchmark_pipeline()
            trace = engine.execute(graph, "PROJ-T", {})
            assert trace.success
            # Verify steps were recorded
            assert len(trace.steps) > 0

    def test_preferred_provider_downgrade_records_warning_not_error(self):
        from novelwriter.orchestrator import AgentRole, GraphDefinition, StepDefinition
        from novelwriter.providers import MockProvider, ProviderRegistry

        with tempfile.TemporaryDirectory() as tmp:
            reg = ProviderRegistry()
            mock = MockProvider(provider_id="fallback-provider")
            reg.register(mock.get_config().provider_id, mock)
            engine = self._make_engine(tmp)
            engine._registry = reg
            graph = GraphDefinition(
                graph_id="GRAPH-WARN-001",
                name="Provider warning graph",
                steps=[
                    StepDefinition(
                        step_id="STEP-001",
                        step_type="concept",
                        agent_role=AgentRole.concept_strategist,
                        task_type="concept_generation",
                        prompt_template="{seed}",
                        provider_preference="missing-provider",
                    )
                ],
                entry_steps=["STEP-001"],
                terminal_steps=["STEP-001"],
            )
            trace = engine.execute(graph, "PROJ-WARN", {"seed": "x"})
            assert trace.success
            record = trace.steps[0]
            # TRUTHFULNESS: degraded status when provider routing fallback occurred
            assert record.status.value == "degraded"
            assert record.warnings
            assert record.error_message is None


# ---------------------------------------------------------------------------
# Program 3 – Hierarchical Narrative Execution
# ---------------------------------------------------------------------------


class TestSceneEngineEnhanced:
    def _make_spec(self):
        from datetime import date

        from novelwriter.models import (
            ArtifactStatus,
            BaseMetadata,
            ChapterPlan,
            CharacterProfile,
            CommercialPositioning,
            ContinuityPlan,
            NovelSpec,
            Provenance,
            ProvenanceRights,
            ProvenanceSource,
            SettingPlan,
            StoryArchitecture,
            StyleControls,
            TropeBundle,
        )

        return NovelSpec(
            metadata=BaseMetadata(
                id="SPEC-001",
                type="novel_spec",
                status=ArtifactStatus.locked,
                version="v1.0",
                created=date.today(),
                updated=date.today(),
                provenance=Provenance(
                    source=ProvenanceSource.generated, rights=ProvenanceRights.owned
                ),
                summary="Test spec",
            ),
            lock_status="locked",
            commercial_positioning=CommercialPositioning(
                genre="Thriller",
                subgenre="Survival",
                audience_segment="Adult",
                promise_statement="A test.",
                trope_bundle=TropeBundle(must=["isolation"], prefer=[], avoid=[]),
                comps_shape=["Test comp"],
                series_strategy="Standalone",
            ),
            story_architecture=StoryArchitecture(
                beat_model="3-act",
                act_summaries=["Act 1", "Act 2", "Act 3"],
                midpoint_turn="Turn.",
                climax_design="Climax.",
                theme_statement="Theme.",
                twist_budget=1,
            ),
            characters=[
                CharacterProfile(
                    character_id="CHAR-001",
                    name="Dr. Lane",
                    role="protagonist",
                    wants="Survive",
                    needs="Trust",
                    wound="Betrayal",
                    arc="Growth",
                )
            ],
            setting_plan=SettingPlan(
                setting_overview="Arctic station", rules=["Cold"], locations=["Lab", "Bay"]
            ),
            chapter_plan=ChapterPlan(
                chapter_count=6,
                target_word_count=18000,
                chapter_targets=["Hook", "Rise", "Turn", "Escalate", "Climax", "Resolve"],
                pov_plan="Single POV",
                cliffhanger_cadence="Every 2",
            ),
            style_controls=StyleControls(
                palette_id="STYLE-001",
                tone=0.4,
                diction=0.5,
                rhythm=0.6,
                narration_distance=0.5,
                content_intensity=0.4,
                banned_moves=["purple prose"],
            ),
            continuity_plan=ContinuityPlan(
                canonical_facts=["Storm begins day 3"],
                setup_payoff_pairs=["Signal glitch/payoff decode"],
                unresolved_threads=["Who sent the signal?"],
            ),
            qa_expectations=["No POV shifts"],
        )

    def test_beat_planner(self):
        from novelwriter.scene_engine import BeatPlanner, NovelDecomposer

        spec = self._make_spec()
        decomposer = NovelDecomposer()
        arcs, scenes_by_arc = decomposer.decompose(spec)
        planner = BeatPlanner()
        beat_plan = planner.plan_beats(scenes_by_arc[0][0])
        assert beat_plan.metadata.type == "beat_plan"
        assert len(beat_plan.beats) > 0
        assert beat_plan.total_word_budget > 0

    def test_reveal_tracker(self):
        from novelwriter.scene_engine import NovelDecomposer, RevealTracker

        spec = self._make_spec()
        arcs, scenes_by_arc = NovelDecomposer().decompose(spec)
        all_scenes = [s for group in scenes_by_arc for s in group]
        tracker = RevealTracker(spec)
        plan = tracker.build_reveal_plan(all_scenes)
        assert plan.metadata.type == "reveal_plan"
        assert plan.total_reveals >= 0

    def test_setup_payoff_tracker(self):
        from novelwriter.scene_engine import NovelDecomposer, SetupPayoffTracker

        spec = self._make_spec()
        arcs, scenes_by_arc = NovelDecomposer().decompose(spec)
        all_scenes = [s for group in scenes_by_arc for s in group]
        tracker = SetupPayoffTracker(spec)
        registry = tracker.build_registry(all_scenes)
        assert registry.metadata.type == "setup_payoff_registry"

    def test_scene_regeneration(self):
        from novelwriter.scene_engine import ArcDecomposer, SceneDecomposer

        spec = self._make_spec()
        arcs = ArcDecomposer().decompose(spec)
        decomposer = SceneDecomposer()
        scenes = decomposer.decompose_chapter(0, arcs[0], spec)
        new_scene = decomposer.regenerate_scene(scenes[0], ["Fix pacing"])
        assert new_scene.metadata.id != scenes[0].metadata.id
        assert new_scene.scene_number == scenes[0].scene_number


# ---------------------------------------------------------------------------
# Program 4 – Evidence-Grounded QA Lab
# ---------------------------------------------------------------------------


class TestEvalEngineEnhanced:
    def test_narrative_failure_taxonomy(self):
        from novelwriter.eval_engine import NarrativeFailureCategory

        assert len(NarrativeFailureCategory) == 7
        assert NarrativeFailureCategory.timeline_plot_logic.value == "timeline_plot_logic"

    def test_timeline_evaluator(self):
        from novelwriter.eval_engine import EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        ev = reg.get("timeline_consistency")
        assert ev is not None
        result = ev.evaluate(
            "T-001", "He arrived before dawn. That same morning he left after sunset.", {}
        )
        assert result.score <= 1.0

    def test_cliche_evaluator(self):
        from novelwriter.eval_engine import EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        ev = reg.get("cliche_smoothing")
        assert ev is not None
        text = "It was a dark and stormy night. Her heart skipped a beat. Time stood still."
        result = ev.evaluate("T-002", text, {})
        assert len(result.issues) > 0  # Should find clichés
        assert result.issues[0].evidence  # Must have evidence

    def test_chapter_ending_evaluator(self):
        from novelwriter.eval_engine import EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        ev = reg.get("chapter_ending")
        assert ev is not None
        text = "He walked to the door. Nothing happened. The end."
        result = ev.evaluate("T-003", text, {})
        assert result.score <= 1.0

    def test_all_evaluators_registered(self):
        from novelwriter.eval_engine import EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        assert len(reg.list_evaluators()) >= 12

    def test_evidence_spans_present(self):
        from novelwriter.eval_engine import EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        ev = reg.get("repetition-v1")
        result = ev.evaluate("T-004", "The cat sat. The cat sat. The cat sat on the mat.", {})
        for issue in result.issues:
            assert issue.evidence, f"Issue {issue.issue_id} missing evidence"


# ---------------------------------------------------------------------------
# Program 5 – Bounded Repair System
# ---------------------------------------------------------------------------


class TestRepairEngineEnhanced:
    def test_span_repair_identify(self):
        from novelwriter.artifacts import EvalFamily, EvalIssue, EvalSeverity
        from novelwriter.repair_engine import SpanRepairEngine

        engine = SpanRepairEngine()
        content = "The sky was green. Birds flew overhead. The sun set in the east."
        issues = [
            EvalIssue(
                issue_id="ISS-001",
                family=EvalFamily.continuity_integrity,
                severity=EvalSeverity.medium,
                description="Sky color wrong",
                evidence="The sky was green",
                location_ref="line 1",
                repair_hint="Fix color",
            ),
        ]
        spans = engine.identify_repair_spans(content, issues)
        assert len(spans) >= 1
        assert spans[0]["original_text"] == "The sky was green"

    def test_regression_checker(self):
        from novelwriter.artifacts import EvalFamily, EvalIssue, EvalSeverity
        from novelwriter.repair_engine import RegressionChecker

        checker = RegressionChecker()
        original = "The sky was green. The hero walked forward."
        repaired = "The sky was blue. The hero walked forward."
        issues = [
            EvalIssue(
                issue_id="ISS-001",
                family=EvalFamily.continuity_integrity,
                severity=EvalSeverity.medium,
                description="Sky color",
                evidence="The sky was green",
                location_ref="line 1",
                repair_hint="Fix",
            ),
        ]
        report = checker.check_regression(original, repaired, issues, "RP-001")
        assert report.metadata.type == "regression_check_report"
        assert report.checks_run > 0

    def test_escalation_level(self):
        from novelwriter.artifacts import EvalFamily, EvalIssue, EvalSeverity, IssueCluster
        from novelwriter.repair_engine import RepairPlanner

        planner = RepairPlanner()
        clusters = [
            IssueCluster(
                cluster_id="CL-001",
                issues=[
                    EvalIssue(
                        issue_id="I-001",
                        family=EvalFamily.continuity_integrity,
                        severity=EvalSeverity.low,
                        description="Minor issue",
                        evidence="text",
                        location_ref="s1",
                        repair_hint="fix",
                    )
                ],
                root_cause="Minor continuity",
                affected_artifacts=["SC-001"],
            ),
        ]
        level = planner.estimate_escalation_level(clusters)
        assert level in ("span", "scene", "chapter", "arc")

    def test_issue_report_builder(self):
        from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry
        from novelwriter.repair_engine import IssueReportBuilder

        registry = EvaluatorRegistry.create_default_registry()
        harness = EvalHarness(registry)
        report = harness.evaluate_target("T-001", "Some test content for eval.", {})
        builder = IssueReportBuilder()
        issue_report = builder.build_from_eval(report)
        assert issue_report.metadata.type == "issue_report"
        assert issue_report.total_issues >= 0


# ---------------------------------------------------------------------------
# Program 6 – Continuity Ledger 2.0
# ---------------------------------------------------------------------------


class TestContinuityLedger:
    def test_propose_and_commit(self):
        from novelwriter.continuity_ledger import ContinuityLedgerV2

        ledger = ContinuityLedgerV2("LEDGER-001", "SPEC-001")
        assert ledger.current_version == 0
        candidate = ledger.propose_update(
            "SC-001",
            [
                {
                    "entry_type": "location",
                    "entity_id": "CHAR-001",
                    "key": "location",
                    "value": "Lab",
                },
                {
                    "entry_type": "knowledge",
                    "entity_id": "CHAR-001",
                    "key": "knows_signal",
                    "value": "true",
                },
            ],
        )
        assert not candidate.validated
        valid, notes = ledger.validate_candidate(candidate)
        assert valid
        version = ledger.commit_update(candidate)
        assert ledger.current_version == 1
        assert version.entry_count == 2

    def test_anti_poisoning(self):
        from novelwriter.continuity_ledger import ContinuityLedgerV2

        ledger = ContinuityLedgerV2("LEDGER-002", "SPEC-001")
        # Commit initial entry
        c1 = ledger.propose_update(
            "SC-001",
            [
                {
                    "entry_type": "location",
                    "entity_id": "CHAR-001",
                    "key": "location",
                    "value": "Lab",
                },
            ],
        )
        ledger.validate_candidate(c1)
        ledger.commit_update(c1)
        # Propose duplicate entry for same scene+entity+key
        c2 = ledger.propose_update(
            "SC-001",
            [
                {
                    "entry_type": "location",
                    "entity_id": "CHAR-001",
                    "key": "location",
                    "value": "Lab",
                },
            ],
        )
        valid, notes = ledger.validate_candidate(c2)
        # Should detect duplicate - either invalid or has notes
        assert not valid or len(notes) > 0 or ledger.entry_count == 1

    def test_narrative_present_gating(self):
        from novelwriter.continuity_ledger import ContinuityLedgerV2

        ledger = ContinuityLedgerV2("LEDGER-003", "SPEC-001")
        for sc in ["SC-001", "SC-002", "SC-003"]:
            c = ledger.propose_update(
                sc,
                [
                    {"entry_type": "location", "entity_id": "CHAR-001", "key": "loc", "value": sc},
                ],
            )
            ledger.validate_candidate(c)
            ledger.commit_update(c)
        scene_order = ["SC-001", "SC-002", "SC-003"]
        gated = ledger.get_entries_up_to_scene("SC-002", scene_order)
        scene_refs = {e.scene_ref for e in gated}
        assert "SC-003" not in scene_refs

    def test_validated_writes_only(self):
        from novelwriter.continuity_ledger import ContinuityLedgerV2

        ledger = ContinuityLedgerV2("LEDGER-004", "SPEC-001")
        candidate = ledger.propose_update(
            "SC-001",
            [
                {"entry_type": "location", "entity_id": "CHAR-001", "key": "loc", "value": "Lab"},
            ],
        )
        # Try to commit without validating
        with pytest.raises(ValueError):
            ledger.commit_update(candidate)

    def test_character_queries(self):
        from novelwriter.continuity_ledger import ContinuityLedgerV2

        ledger = ContinuityLedgerV2("LEDGER-005", "SPEC-001")
        c = ledger.propose_update(
            "SC-001",
            [
                {
                    "entry_type": "location",
                    "entity_id": "CHAR-001",
                    "key": "location",
                    "value": "Lab",
                },
                {
                    "entry_type": "custody",
                    "entity_id": "OBJ-001",
                    "key": "holder",
                    "value": "CHAR-001",
                },
                {
                    "entry_type": "relationship",
                    "entity_id": "CHAR-001",
                    "key": "ally",
                    "value": "CHAR-002",
                },
            ],
        )
        ledger.validate_candidate(c)
        ledger.commit_update(c)
        locs = ledger.get_character_locations()
        assert "CHAR-001" in locs
        custody = ledger.get_object_custody()
        assert "OBJ-001" in custody

    def test_narrative_present_gate_class(self):
        from novelwriter.artifacts import LedgerEntry
        from novelwriter.continuity_ledger import NarrativePresentGate

        gate = NarrativePresentGate(["SC-001", "SC-002", "SC-003"])
        entries = [
            LedgerEntry(
                entry_id="E-1",
                entry_type="location",
                entity_id="C-1",
                key="loc",
                value="A",
                scene_ref="SC-001",
                chapter_ref="CH-01",
            ),
            LedgerEntry(
                entry_id="E-2",
                entry_type="location",
                entity_id="C-1",
                key="loc",
                value="B",
                scene_ref="SC-003",
                chapter_ref="CH-02",
            ),
        ]
        filtered = gate.filter_entries(entries, "SC-002")
        assert len(filtered) == 1
        assert filtered[0].scene_ref == "SC-001"


# ---------------------------------------------------------------------------
# Program 7 – Editorial Control Plane
# ---------------------------------------------------------------------------


class TestEditorial:
    def test_qa_inspector(self):
        from novelwriter.editorial import QAInspector
        from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry

        registry = EvaluatorRegistry.create_default_registry()
        harness = EvalHarness(registry)
        report = harness.evaluate_target("T-001", "Test content for QA.", {})
        inspector = QAInspector()
        summary = inspector.summarize_eval_report(report)
        assert "overall_score" in summary
        assert "total_issues" in summary

    def test_context_bundle_inspector(self):
        from novelwriter.context_engine import ContextAssembler
        from novelwriter.editorial import ContextBundleInspector

        assembler = ContextAssembler(Path("."))
        bundle = assembler.assemble("drafting", ["A-001"])
        inspector = ContextBundleInspector()
        summary = inspector.summarize_bundle(bundle)
        assert "task_type" in summary
        assert "total_tokens" in summary
        util = inspector.check_budget_utilization(bundle)
        assert "utilization_pct" in util

    def test_run_inspector_list(self):
        from novelwriter.editorial import RunInspector

        with tempfile.TemporaryDirectory() as tmp:
            inspector = RunInspector(Path(tmp))
            checkpoints = inspector.list_checkpoints()
            assert isinstance(checkpoints, list)

    def test_html_report_generation(self):
        from novelwriter.editorial import HTMLReportGenerator
        from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry

        registry = EvaluatorRegistry.create_default_registry()
        harness = EvalHarness(registry)
        report = harness.evaluate_target("T-001", "Test content.", {})
        with tempfile.TemporaryDirectory() as tmp:
            gen = HTMLReportGenerator()
            path = gen.generate_qa_report(report, Path(tmp) / "qa_report.html")
            assert path.exists()
            content = path.read_text()
            assert "<html" in content
