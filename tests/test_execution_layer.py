"""Tests for the execution layer: providers, orchestrator, eval,
scenes, repair, export, research."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest
from typer.testing import CliRunner

# ---------------------------------------------------------------------------
# Provider tests (Program G)
# ---------------------------------------------------------------------------


class TestProviders:
    def test_mock_provider_generate(self):
        from novelwriter.providers import MockProvider

        mock = MockProvider()
        resp = mock.generate("test prompt", "concept_generation")
        assert resp.text
        assert resp.tokens_used > 0
        assert resp.provider_id == mock.get_config().provider_id

    def test_mock_provider_deterministic(self):
        from novelwriter.providers import MockProvider

        mock = MockProvider()
        r1 = mock.generate("same prompt", "scene_drafting")
        r2 = mock.generate("same prompt", "scene_drafting")
        assert r1.text == r2.text

    def test_provider_registry(self):
        from novelwriter.providers import MockProvider, ProviderRegistry

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register("mock", mock)
        assert "mock" in reg.list_providers()
        assert reg.get("mock") is mock

    def test_provider_task_routing(self):
        from novelwriter.providers import MockProvider, ProviderRegistry

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)
        reg.set_task_routing({"scene_drafting": mock.get_config().provider_id})
        best = reg.get_best_for_task("scene_drafting")
        assert best is mock

    def test_provider_cost_estimate(self):
        from novelwriter.providers import MockProvider

        mock = MockProvider()
        cost = mock.estimate_cost(1000, 500)
        assert isinstance(cost, float)

    def test_provider_scorecard(self):
        from novelwriter.providers import MockProvider, ProviderBenchmarker, ProviderRegistry

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)
        benchmarker = ProviderBenchmarker(reg)
        results = benchmarker.run_scenario(
            scenario_id="test-scenario",
            prompt="Test prompt",
            task_type="concept_generation",
            providers=[mock.get_config().provider_id],
        )
        assert len(results) == 1
        scorecard = benchmarker.build_scorecard(mock.get_config().provider_id, results)
        assert scorecard.provider_id == mock.get_config().provider_id


class TestEditorialCli:
    def test_editorial_checkpoints_command(self):
        from novelwriter.cli import app

        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmp:
            result = runner.invoke(app, ["editorial-checkpoints", "--checkpoint-dir", tmp])
            assert result.exit_code == 0
            assert result.stdout.strip() == "[]"

    def test_editorial_qa_report_command(self):
        from novelwriter.cli import app
        from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry

        runner = CliRunner()
        registry = EvaluatorRegistry.create_default_registry()
        harness = EvalHarness(registry)
        report = harness.evaluate_target("CLI-TARGET-001", "Test content.", {})

        with tempfile.TemporaryDirectory() as tmp:
            in_file = Path(tmp) / "eval_report.json"
            out_file = Path(tmp) / "qa_report.html"
            in_file.write_text(report.model_dump_json(indent=2), encoding="utf-8")

            result = runner.invoke(
                app,
                [
                    "editorial-qa-report",
                    "--input-file",
                    str(in_file),
                    "--output-path",
                    str(out_file),
                ],
            )

            assert result.exit_code == 0
            assert out_file.exists()
            assert "<html" in out_file.read_text(encoding="utf-8")

    def test_editorial_context_summary_rejects_invalid_file(self):
        from novelwriter.cli import app

        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmp:
            invalid_file = Path(tmp) / "invalid.json"
            invalid_file.write_text('{"not":"a_context_bundle"}', encoding="utf-8")

            result = runner.invoke(
                app,
                ["editorial-context-summary", "--input-file", str(invalid_file)],
            )

            assert result.exit_code == 1
            assert "Failed to parse ContextBundle JSON" in result.stdout


# ---------------------------------------------------------------------------
# Orchestrator tests (Program B)
# ---------------------------------------------------------------------------


class TestOrchestrator:
    def test_pipeline_factory(self):
        from novelwriter.orchestrator import PipelineFactory

        graph = PipelineFactory.full_novel_pipeline()
        assert graph.graph_id
        assert len(graph.steps) > 0
        assert len(graph.entry_steps) > 0

    def test_execution_engine(self):
        from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
        from novelwriter.providers import MockProvider, ProviderRegistry

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)

        with tempfile.TemporaryDirectory() as tmp:
            engine = ExecutionEngine(provider_registry=reg, checkpoint_dir=Path(tmp))
            graph = PipelineFactory.chapter_pipeline("CH-001")
            trace = engine.execute(graph=graph, project_id="TEST-PROJ", initial_context={})
            assert trace.success
            assert len(trace.steps) > 0
            assert trace.total_tokens > 0

    def test_checkpoint_persistence(self):
        from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
        from novelwriter.providers import MockProvider, ProviderRegistry

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)

        with tempfile.TemporaryDirectory() as tmp:
            engine = ExecutionEngine(provider_registry=reg, checkpoint_dir=Path(tmp))
            graph = PipelineFactory.repair_pipeline()
            engine.execute(graph=graph, project_id="TEST-PROJ", initial_context={})
            checkpoint_files = list(Path(tmp).glob("*.json"))
            assert len(checkpoint_files) > 0

    def test_agent_roles(self):
        from novelwriter.orchestrator import AgentRole

        assert AgentRole.drafter == "drafter"
        assert AgentRole.qa_critic == "qa_critic"
        assert len(list(AgentRole)) >= 10


# ---------------------------------------------------------------------------
# Eval tests (Program D)
# ---------------------------------------------------------------------------


class TestEval:
    def test_evaluator_registry(self):
        from novelwriter.eval_engine import EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        assert len(reg.list_evaluators()) >= 5

    def test_pov_evaluator(self):
        from novelwriter.eval_engine import EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        evaluators = reg.get_by_family("pov_consistency")
        assert len(evaluators) > 0
        ev = evaluators[0]
        result = ev.evaluate(
            "TEST-001",
            "I walked to the store. He thought about his future. I was confused.",
            {},
        )
        assert result.score >= 0.0
        assert result.score <= 1.0

    def test_repetition_evaluator(self):
        from novelwriter.eval_engine import EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        evaluators = reg.get_by_family("repetition")
        assert len(evaluators) > 0
        ev = evaluators[0]
        text = "The dark night was dark. The dark night grew darker. The dark night ended."
        result = ev.evaluate("TEST-002", text, {})
        assert result.score <= 1.0

    def test_eval_harness_full(self):
        from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        harness = EvalHarness(reg)
        report = harness.evaluate_target(
            target_id="TEST-003",
            content="She walked into the room. The sun was setting. She felt nervous.",
            context={},
        )
        assert report.overall_score >= 0.0
        assert report.overall_score <= 1.0
        assert isinstance(report.issue_count_by_severity, dict)

    def test_benchmark_fixtures(self):
        from novelwriter.eval_engine import BenchmarkFixtures

        scenarios = BenchmarkFixtures.all_scenarios()
        assert len(scenarios) >= 3

    def test_benchmark_run(self):
        from novelwriter.eval_engine import BenchmarkFixtures, EvalHarness, EvaluatorRegistry

        reg = EvaluatorRegistry.create_default_registry()
        harness = EvalHarness(reg)
        scenarios = BenchmarkFixtures.all_scenarios()
        run = harness.run_benchmark(scenarios=scenarios)
        assert run.aggregate_score >= 0.0


# ---------------------------------------------------------------------------
# Context engine tests (Program A)
# ---------------------------------------------------------------------------


class TestContextEngine:
    def test_assemble_drafting(self):
        from novelwriter.context_engine import ContextAssembler

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            bundle = assembler.assemble("drafting", ["ART-001", "ART-002"])
            assert bundle.task_type == "drafting"
            assert bundle.total_tokens_estimated <= bundle.context_budget
            assert len(bundle.entries) > 0

    def test_assemble_qa(self):
        from novelwriter.context_engine import ContextAssembler

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            bundle = assembler.assemble("qa", ["ART-001"])
            assert bundle.task_type == "qa"

    def test_compress_history(self):
        from novelwriter.context_engine import ContextAssembler

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            summary = assembler.compress_history(["ART-001", "ART-002", "ART-003"])
            assert summary.compression_ratio == 0.25
            assert len(summary.preserved_commitments) > 0

    def test_drift_risk(self):
        from novelwriter.context_engine import ContextAssembler

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            profile = assembler.assess_drift_risk("DRAFT-001", ["SPEC-001", "LEDGER-001"])
            assert profile.overall_risk >= 0.0
            assert profile.overall_risk <= 1.0
            assert "style_drift" in profile.risk_dimensions

    def test_obligation_set(self):
        from novelwriter.context_engine import ContextAssembler

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            obls = assembler.build_obligation_set(
                "SPEC-001",
                [
                    {"type": "setup_payoff", "description": "Signal glitch must be resolved"},
                    {"type": "character_arc", "description": "Dr. Lane learns to trust"},
                ],
            )
            assert len(obls.obligations) == 2
            assert obls.fulfillment_rate == 0.0

    def test_inspect_bundle(self):
        from novelwriter.context_engine import ContextAssembler

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            bundle = assembler.assemble("planning", ["ART-001"])
            report = assembler.inspect_bundle(bundle)
            assert report.tokens_budget == bundle.context_budget


# ---------------------------------------------------------------------------
# Scene engine tests (Program C)
# ---------------------------------------------------------------------------


class TestSceneEngine:
    @pytest.fixture()
    def sample_spec(self):
        from novelwriter.models import NovelSpec

        payload = json.loads(
            (
                Path(__file__).resolve().parents[1]
                / "pipeline"
                / "03_PIPELINE"
                / "schemas"
                / "examples"
                / "novel_spec.json"
            ).read_text(encoding="utf-8")
        )
        if isinstance(payload, dict):
            payload.pop("_classification", None)
        return NovelSpec.model_validate(
            payload
        )

    def test_arc_decomposer(self, sample_spec):
        from novelwriter.scene_engine import ArcDecomposer

        arcs = ArcDecomposer().decompose(sample_spec)
        assert len(arcs) > 0
        total_chapters = sum(len(a.chapter_ids) for a in arcs)
        assert total_chapters == sample_spec.chapter_plan.chapter_count

    def test_scene_decomposer(self, sample_spec):
        from novelwriter.scene_engine import ArcDecomposer, SceneDecomposer

        arcs = ArcDecomposer().decompose(sample_spec)
        scenes = SceneDecomposer().decompose_chapter(0, arcs[0], sample_spec)
        assert len(scenes) >= 2
        for s in scenes:
            assert s.word_count_target > 0

    def test_novel_decomposer(self, sample_spec):
        from novelwriter.scene_engine import NovelDecomposer

        arcs, scene_groups = NovelDecomposer().decompose(sample_spec)
        assert len(arcs) > 0
        assert len(scene_groups) == sample_spec.chapter_plan.chapter_count

    def test_chapter_assembler(self):
        from novelwriter.artifacts import SceneDraft
        from novelwriter.scene_engine import ChapterAssembler

        drafts = []
        for i in range(3):
            drafts.append(
                SceneDraft(
                    metadata={
                        "id": f"SD-{i:03d}",
                        "type": "scene_draft",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": [],
                        "tags": ["draft"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": f"Scene draft {i}",
                    },
                    scene_packet_id=f"SP-{i:03d}",
                    draft_text=f"Scene {i} text. " * 50,
                    word_count=100,
                    provider_used="mock",
                    generation_timestamp="2025-01-28T00:00:00Z",
                    quality_flags=[],
                )
            )
        report = ChapterAssembler().assemble(drafts, "CH-001")
        assert report.total_word_count > 0
        assert report.seam_quality in ("smooth", "rough", "flagged")


# ---------------------------------------------------------------------------
# Repair engine tests (Program F)
# ---------------------------------------------------------------------------


class TestRepairEngine:
    def test_issue_clustering(self):
        from novelwriter.artifacts import EvalFamily, EvalIssue, EvalSeverity
        from novelwriter.repair_engine import IssueClustering

        issues = [
            EvalIssue(
                issue_id="ISS-001",
                family=EvalFamily.pov_consistency,
                severity=EvalSeverity.high,
                description="POV shift detected",
                evidence="Found I and he in same paragraph",
                location_ref="CH-001:S-001",
                repair_hint="Fix POV",
            ),
            EvalIssue(
                issue_id="ISS-002",
                family=EvalFamily.pov_consistency,
                severity=EvalSeverity.medium,
                description="Another POV shift",
                evidence="Mixed pronouns",
                location_ref="CH-001:S-001",
                repair_hint="Unify POV",
            ),
        ]
        clusters = IssueClustering().cluster(issues)
        assert len(clusters) >= 1
        assert len(clusters[0].issues) == 2

    def test_repair_planner(self):
        from novelwriter.artifacts import (
            EvalFamily,
            EvalIssue,
            EvalReport,
            EvalResult,
            EvalSeverity,
        )
        from novelwriter.repair_engine import RepairPlanner

        issue = EvalIssue(
            issue_id="ISS-001",
            family=EvalFamily.contradiction_detection,
            severity=EvalSeverity.high,
            description="Character eye color changes",
            evidence="Blue in ch1, green in ch3",
            location_ref="CH-003:S-002",
            repair_hint="Fix contradiction",
        )
        eval_result = EvalResult(
            metadata={
                "id": "EVAL-001",
                "type": "eval_result",
                "status": "active",
                "version": "v1.0",
                "created": "2025-01-28",
                "updated": "2025-01-28",
                "depends_on": [],
                "tags": ["eval"],
                "provenance": {"source": "generated", "rights": "owned"},
                "summary": "Eval result",
            },
            target_id="CH-003",
            evaluator_id="contradiction-detector",
            family=EvalFamily.contradiction_detection,
            score=0.3,
            pass_threshold=0.7,
            passed=False,
            issues=[issue],
            evaluation_timestamp="2025-01-28T00:00:00Z",
        )
        report = EvalReport(
            metadata={
                "id": "RPT-001",
                "type": "eval_report",
                "status": "active",
                "version": "v1.0",
                "created": "2025-01-28",
                "updated": "2025-01-28",
                "depends_on": [],
                "tags": ["report"],
                "provenance": {"source": "generated", "rights": "owned"},
                "summary": "Eval report",
            },
            run_id="RUN-001",
            target_id="CH-003",
            evaluator_results=[eval_result],
            overall_score=0.3,
            overall_passed=False,
            issue_count_by_severity={"high": 1},
            repair_recommendations=["Fix contradiction"],
        )
        plan = RepairPlanner().plan(report)
        assert len(plan.issue_clusters) >= 1
        assert len(plan.candidate_fixes) >= 1

    def test_repair_executor(self):
        from novelwriter.artifacts import (
            EvalFamily,
            EvalIssue,
            EvalReport,
            EvalResult,
            EvalSeverity,
        )
        from novelwriter.providers import MockProvider, ProviderRegistry
        from novelwriter.repair_engine import RepairExecutor, RepairPlanner

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)

        issue = EvalIssue(
            issue_id="ISS-001",
            family=EvalFamily.pov_consistency,
            severity=EvalSeverity.medium,
            description="POV drift",
            evidence="Mixed pronouns",
            location_ref="CH-001:S-001",
            repair_hint="Fix POV",
        )
        eval_result = EvalResult(
            metadata={
                "id": "EVAL-002",
                "type": "eval_result",
                "status": "active",
                "version": "v1.0",
                "created": "2025-01-28",
                "updated": "2025-01-28",
                "depends_on": [],
                "tags": ["eval"],
                "provenance": {"source": "generated", "rights": "owned"},
                "summary": "Eval result",
            },
            target_id="CH-001",
            evaluator_id="pov-checker",
            family=EvalFamily.pov_consistency,
            score=0.4,
            pass_threshold=0.7,
            passed=False,
            issues=[issue],
            evaluation_timestamp="2025-01-28T00:00:00Z",
        )
        report = EvalReport(
            metadata={
                "id": "RPT-002",
                "type": "eval_report",
                "status": "active",
                "version": "v1.0",
                "created": "2025-01-28",
                "updated": "2025-01-28",
                "depends_on": [],
                "tags": ["report"],
                "provenance": {"source": "generated", "rights": "owned"},
                "summary": "Eval report",
            },
            run_id="RUN-002",
            target_id="CH-001",
            evaluator_results=[eval_result],
            overall_score=0.4,
            overall_passed=False,
            issue_count_by_severity={"medium": 1},
            repair_recommendations=["Fix POV"],
        )
        plan = RepairPlanner().plan(report)
        executor = RepairExecutor(provider_registry=reg)
        exec_report = executor.execute(plan)
        assert exec_report.success or len(exec_report.issues_unresolved) > 0


# ---------------------------------------------------------------------------
# Export tests (Program K)
# ---------------------------------------------------------------------------


class TestExport:
    def test_json_export(self):
        from novelwriter.context_engine import ContextAssembler
        from novelwriter.export_engine import ExportEngine, ExportFormat

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            bundle = assembler.assemble("drafting", ["ART-001"])

            engine = ExportEngine(output_base=Path(tmp))
            manifest = engine.export([bundle], format=ExportFormat.json, project_id="TEST")
            assert len(manifest.files_created) > 0

    def test_markdown_export(self):
        from novelwriter.context_engine import ContextAssembler
        from novelwriter.export_engine import ExportEngine, ExportFormat

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            bundle = assembler.assemble("qa", ["ART-001"])

            engine = ExportEngine(output_base=Path(tmp))
            manifest = engine.export([bundle], format=ExportFormat.markdown, project_id="TEST")
            assert len(manifest.files_created) > 0

    def test_html_export(self):
        from novelwriter.context_engine import ContextAssembler
        from novelwriter.export_engine import ExportEngine, ExportFormat

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            bundle = assembler.assemble("planning", ["ART-001"])

            engine = ExportEngine(output_base=Path(tmp))
            manifest = engine.export([bundle], format=ExportFormat.html, project_id="TEST")
            assert len(manifest.files_created) > 0
            html_file = Path(manifest.files_created[0])
            assert html_file.exists()
            assert "<html" in html_file.read_text(encoding="utf-8").lower()

    def test_export_all_formats(self):
        from novelwriter.context_engine import ContextAssembler
        from novelwriter.export_engine import ExportEngine

        with tempfile.TemporaryDirectory() as tmp:
            assembler = ContextAssembler(project_dir=Path(tmp))
            bundle = assembler.assemble("repair", ["ART-001"])

            engine = ExportEngine(output_base=Path(tmp))
            manifests = engine.export_all_formats([bundle], project_id="TEST")
            assert len(manifests) == 4


# ---------------------------------------------------------------------------
# Research tests (Program L)
# ---------------------------------------------------------------------------


class TestResearch:
    def test_research_runner(self):
        from novelwriter.providers import MockProvider, ProviderRegistry
        from novelwriter.research import ResearchRunner

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)

        with tempfile.TemporaryDirectory() as tmp:
            runner = ResearchRunner(provider_registry=reg, output_dir=Path(tmp))
            result = runner.run_benchmark_suite(provider_ids=[mock.get_config().provider_id])
            assert len(result.benchmark_runs) > 0

    def test_save_and_report(self):
        from novelwriter.providers import MockProvider, ProviderRegistry
        from novelwriter.research import ResearchRunner

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)

        with tempfile.TemporaryDirectory() as tmp:
            runner = ResearchRunner(provider_registry=reg, output_dir=Path(tmp))
            result = runner.run_benchmark_suite(provider_ids=[mock.get_config().provider_id])
            path = runner.save_results(result)
            assert path.exists()

    def test_comparison_analyzer(self):
        from novelwriter.research import ComparisonAnalyzer

        ranked = ComparisonAnalyzer.rank_providers([])
        assert ranked == []


# ---------------------------------------------------------------------------
# Integration test – end-to-end pipeline
# ---------------------------------------------------------------------------


class TestEndToEnd:
    def test_full_pipeline_mock(self):
        """End-to-end: execute pipeline → eval → repair plan → export."""
        from novelwriter.eval_engine import EvalHarness, EvaluatorRegistry
        from novelwriter.export_engine import ExportEngine, ExportFormat
        from novelwriter.orchestrator import ExecutionEngine, PipelineFactory
        from novelwriter.providers import MockProvider, ProviderRegistry
        from novelwriter.repair_engine import RepairPlanner

        reg = ProviderRegistry()
        mock = MockProvider()
        reg.register(mock.get_config().provider_id, mock)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            # 1. Run pipeline
            engine = ExecutionEngine(provider_registry=reg, checkpoint_dir=tmp_path / "checkpoints")
            graph = PipelineFactory.chapter_pipeline("CH-001")
            trace = engine.execute(graph=graph, project_id="E2E-TEST", initial_context={})
            assert trace.success

            # 2. Run eval
            eval_reg = EvaluatorRegistry.create_default_registry()
            harness = EvalHarness(eval_reg)
            report = harness.evaluate_target(
                target_id="CH-001",
                content="She walked into the room. The sun set over the mountains.",
                context={},
            )

            # 3. Plan repairs if needed
            if not report.overall_passed:
                plan = RepairPlanner().plan(report)
                assert plan.metadata.id

            # 4. Export
            export_engine = ExportEngine(output_base=tmp_path / "exports")
            manifest = export_engine.export(
                [trace, report], format=ExportFormat.json, project_id="E2E-TEST"
            )
            assert len(manifest.files_created) > 0
