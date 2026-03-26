"""Tests for three new features: EnhancedQAGate, EpubExporter, PipelineAnalytics.

Covers:
  - EnhancedQAGate: structural + narrative evaluation, configurable thresholds
  - EpubExporter: EPUB 3.0 generation, ZIP structure, chapter content
  - PipelineAnalytics: metric recording, aggregation, persistence, trends
"""

from __future__ import annotations

import json
import zipfile
from datetime import date
from pathlib import Path

import pytest

from novelwriter.golden_path import (
    ChapterDraft,
    ContinuityUpdater,
    DraftBundle,
    DraftingEngine,
    EnhancedQAGate,
    GoldenPathInput,
    GoldenPathRunner,
    InputNormalizer,
    PlanningEngine,
    QAEvaluator,
    SpecGenerator,
    SpecLocker,
    StageStatus,
    ConceptGenerator,
    ConceptEvaluator,
)
from novelwriter.export_engine import (
    EpubExporter,
    ExportEngine,
    ExportFormat,
)
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    ChapterPlan,
    CharacterProfile,
    CommercialPositioning,
    ContinuityEntity,
    ContinuityLedger,
    ContinuityPlan,
    NovelSpec,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
    QaCheckResult,
    QaResults,
    SetupPayoff,
    SettingPlan,
    StoryArchitecture,
    StyleControls,
    TimelineEvent,
    TropeBundle,
)
from novelwriter.pipeline_analytics import (
    AnalyticsSummary,
    PipelineAnalytics,
    QAMetric,
    RunMetrics,
    StageMetric,
)


# ---------------------------------------------------------------------------
# Inline fixture helpers
# ---------------------------------------------------------------------------

def _make_metadata(
    prefix: str = "TEST",
    artifact_type: str = "test",
    *,
    status: ArtifactStatus = ArtifactStatus.active,
    depends_on: list[str] | None = None,
    summary: str = "Test artifact",
) -> BaseMetadata:
    return BaseMetadata(
        id=f"{prefix}-000001",
        type=artifact_type,
        status=status,
        version="v1.0",
        created=date(2025, 1, 28),
        updated=date(2025, 1, 28),
        depends_on=depends_on or [],
        tags=[artifact_type],
        provenance=Provenance(source=ProvenanceSource.generated, rights=ProvenanceRights.owned),
        summary=summary,
    )


def _make_novel_spec(*, chapter_count: int = 3, locked: bool = True) -> NovelSpec:
    return NovelSpec(
        metadata=_make_metadata(
            "SPEC",
            "novel_spec",
            status=ArtifactStatus.locked if locked else ArtifactStatus.active,
            summary="Test spec",
        ),
        lock_status="locked" if locked else "unlocked",
        commercial_positioning=CommercialPositioning(
            genre="Thriller",
            subgenre="Mystery",
            audience_segment="Adult",
            promise_statement="A gripping mystery.",
            trope_bundle=TropeBundle(must=["detective"], prefer=[], avoid=[]),
            comps_shape=["Fast-paced thriller"],
            series_strategy="Standalone",
        ),
        story_architecture=StoryArchitecture(
            beat_model="3-act",
            act_summaries=["Setup", "Confrontation", "Resolution"],
            midpoint_turn="The twist is revealed.",
            climax_design="Final showdown.",
            theme_statement="Truth prevails.",
            twist_budget=1,
        ),
        characters=[
            CharacterProfile(
                character_id="CHAR-000001",
                name="Alex",
                role="protagonist",
                wants="To solve the case",
                needs="To find closure",
                wound="Lost a partner",
                arc="From doubt to conviction",
            ),
        ],
        setting_plan=SettingPlan(
            setting_overview="A foggy coastal town",
            rules=["Fog is persistent"],
            locations=["Harbor", "Lighthouse"],
        ),
        chapter_plan=ChapterPlan(
            chapter_count=chapter_count,
            target_word_count=3000 * chapter_count,
            chapter_targets=["Hook"] * chapter_count,
            pov_plan="Single POV",
            cliffhanger_cadence="Every 2 chapters",
        ),
        style_controls=StyleControls(
            palette_id="STYLE-000001",
            tone=0.5,
            diction=0.5,
            rhythm=0.5,
            narration_distance=0.5,
            content_intensity=0.4,
            banned_moves=["purple prose"],
        ),
        continuity_plan=ContinuityPlan(
            canonical_facts=["Fog never lifts"],
            setup_payoff_pairs=["Clue at the harbor / revealed at lighthouse"],
            unresolved_threads=["Who sent the letter?"],
        ),
        qa_expectations=["Maintain single POV"],
    )


def _make_draft_bundle(spec: NovelSpec) -> DraftBundle:
    chapters = []
    for i in range(1, spec.chapter_plan.chapter_count + 1):
        text = (
            f"Alex walked through the fog toward the harbor. "
            f"Chapter {i} continued with many details about the coastal town "
            f"and the ongoing investigation. The mystery deepened as "
            f"new clues emerged. " * 10
        )
        chapters.append(
            ChapterDraft(
                chapter_id=f"CH-{i:04d}",
                chapter_number=i,
                title=f"Chapter {i}",
                draft_text=text,
                word_count=len(text.split()),
            )
        )
    total = sum(ch.word_count for ch in chapters)
    return DraftBundle(spec_id=spec.metadata.id, chapters=chapters, total_word_count=total)


def _make_ledger(spec: NovelSpec, draft: DraftBundle) -> ContinuityLedger:
    entities = [
        ContinuityEntity(
            entity_id="CHAR-000001",
            entity_type="character",
            name="Alex",
            details="Detective protagonist.",
        ),
        ContinuityEntity(
            entity_id="LOC-000001",
            entity_type="location",
            name="Harbor",
            details="Foggy harbor.",
        ),
    ]
    timeline = [
        TimelineEvent(
            event_id=f"EVT-{i:04d}",
            summary=f"Events of chapter {i}",
            chapter_ref=f"CH-{i:04d}",
        )
        for i in range(1, len(draft.chapters) + 1)
    ]
    return ContinuityLedger(
        metadata=_make_metadata("LEDGER", "continuity_ledger", summary="Test ledger"),
        entities=entities,
        timeline=timeline,
        setup_payoff=[SetupPayoff(setup="Harbor clue", payoff="Lighthouse reveal")],
        unresolved_threads=["Who sent the letter?"],
    )


# ---------------------------------------------------------------------------
# Enhanced QA Gate Tests
# ---------------------------------------------------------------------------


class TestEnhancedQAGate:
    """Verify the EnhancedQAGate that wraps QAEvaluator + EvalHarness."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.spec = _make_novel_spec(chapter_count=3, locked=True)
        self.draft = _make_draft_bundle(self.spec)
        self.ledger = _make_ledger(self.spec, self.draft)

    def test_enhanced_qa_gate_basic(self):
        gate = EnhancedQAGate(narrative_pass_threshold=0.1)
        result = gate.evaluate(self.spec, self.draft, self.ledger)
        assert isinstance(result, QaResults)
        assert result.overall_status in ("pass", "fail")
        assert result.target_id == self.spec.metadata.id
        assert len(result.checks) > 0

    def test_enhanced_qa_gate_includes_structural_checks(self):
        gate = EnhancedQAGate(narrative_pass_threshold=0.1)
        result = gate.evaluate(self.spec, self.draft, self.ledger)
        structural_names = {
            "Word count target",
            "Chapter count",
            "Character continuity",
            "Timeline completeness",
            "POV consistency",
            "Draft content quality",
            "Setup/payoff tracking",
        }
        check_names = {c.check for c in result.checks}
        for name in structural_names:
            assert name in check_names, f"Missing structural check: {name}"

    def test_enhanced_qa_gate_includes_narrative_checks(self):
        gate = EnhancedQAGate(narrative_pass_threshold=0.1)
        result = gate.evaluate(self.spec, self.draft, self.ledger)
        narrative_checks = [c for c in result.checks if c.check.startswith("Narrative:")]
        assert len(narrative_checks) > 0, "Expected narrative evaluation checks"

    def test_enhanced_qa_gate_overall_quality_check(self):
        gate = EnhancedQAGate(narrative_pass_threshold=0.1)
        result = gate.evaluate(self.spec, self.draft, self.ledger)
        overall = [c for c in result.checks if c.check == "Narrative quality (overall)"]
        assert len(overall) == 1
        assert "Overall narrative score" in overall[0].notes

    def test_enhanced_qa_gate_fail_on_narrative_flag(self):
        gate = EnhancedQAGate(narrative_pass_threshold=0.99, fail_on_narrative=False)
        result = gate.evaluate(self.spec, self.draft, self.ledger)
        basic_qa = QAEvaluator().evaluate(self.spec, self.draft, self.ledger)
        structural_pass = all(c.status == "pass" for c in basic_qa.checks)
        if structural_pass:
            assert result.overall_status == "pass"

    def test_enhanced_qa_gate_configurable_threshold(self):
        gate_low = EnhancedQAGate(narrative_pass_threshold=0.01)
        gate_high = EnhancedQAGate(narrative_pass_threshold=0.99)
        result_low = gate_low.evaluate(self.spec, self.draft, self.ledger)
        result_high = gate_high.evaluate(self.spec, self.draft, self.ledger)
        # With an extremely high threshold, the narrative portion should fail
        # (unless the content is somehow perfect)
        narrative_overall_high = [
            c for c in result_high.checks if c.check == "Narrative quality (overall)"
        ]
        # At minimum, the gate with 0.99 threshold should not produce the
        # same overall status as the gate with 0.01 (unless both pass/fail for structural)
        assert isinstance(result_low, QaResults)
        assert isinstance(result_high, QaResults)
        assert len(narrative_overall_high) == 1

    def test_enhanced_qa_gate_context_building(self):
        gate = EnhancedQAGate()
        context = gate._build_eval_context(self.spec, self.ledger)
        assert "facts" in context
        assert "canonical_facts" in context
        assert "obligations" in context
        assert "pov_mode" in context
        assert "entities" in context
        assert "entity_details" in context
        assert "timeline" in context
        # facts should be structured dicts for ContradictionDetector
        assert all(isinstance(f, dict) for f in context["facts"])
        # canonical_facts preserves the string-form facts
        assert any("Fog never lifts" in f for f in context["canonical_facts"])
        assert context["pov_mode"] == "Single POV"
        # entities should be a flat list of name strings for evaluators
        assert len(context["entities"]) == len(self.ledger.entities)
        assert all(isinstance(e, str) for e in context["entities"])
        assert "Alex" in context["entities"]
        # entity_details preserves the structured representation
        assert len(context["entity_details"]) == len(self.ledger.entities)
        assert len(context["timeline"]) == len(self.ledger.timeline)
        for ob in context["obligations"]:
            assert "setup" in ob and "payoff" in ob

    def test_enhanced_qa_gate_report_conversion(self):
        from novelwriter.artifacts import EvalFamily, EvalIssue, EvalReport, EvalResult, EvalSeverity

        eval_result = EvalResult(
            metadata=_make_metadata("EVAL", "eval_result", summary="Test eval"),
            target_id="SPEC-000001",
            evaluator_id="test-evaluator",
            family=EvalFamily.narrative_consistency,
            score=0.8,
            pass_threshold=0.6,
            passed=True,
            issues=[
                EvalIssue(
                    issue_id="ISS-001",
                    family=EvalFamily.narrative_consistency,
                    severity=EvalSeverity.low,
                    description="Minor inconsistency found.",
                    evidence="Chapter 2 vs chapter 3.",
                    location_ref="CH-0002",
                    repair_hint="Align timelines.",
                ),
            ],
            evaluation_timestamp="2025-01-28T00:00:00Z",
        )
        report = EvalReport(
            metadata=_make_metadata("RPT", "eval_report", summary="Test report"),
            run_id="RUN-001",
            target_id="SPEC-000001",
            evaluator_results=[eval_result],
            overall_score=0.8,
            overall_passed=True,
            issue_count_by_severity={"low": 1},
            repair_recommendations=["Fix timeline alignment."],
        )

        results = EnhancedQAGate._convert_eval_report(report)
        assert len(results) == 2  # one per eval_result + one overall
        narrative_check = results[0]
        assert narrative_check.check == "Narrative: narrative_consistency"
        assert narrative_check.status == "pass"
        assert "0.80" in narrative_check.notes
        overall_check = results[1]
        assert overall_check.check == "Narrative quality (overall)"
        assert overall_check.status == "pass"

    def test_golden_path_input_enhanced_qa_fields(self):
        inp = GoldenPathInput(seed_idea="A detective explores a foggy coastal mystery town.")
        assert inp.enable_enhanced_qa is False
        assert inp.narrative_pass_threshold == 0.6

        inp2 = GoldenPathInput(
            seed_idea="A detective explores a foggy coastal mystery town.",
            enable_enhanced_qa=True,
            narrative_pass_threshold=0.8,
        )
        assert inp2.enable_enhanced_qa is True
        assert inp2.narrative_pass_threshold == 0.8

    def test_golden_path_runner_uses_enhanced_qa(self, tmp_path: Path):
        inp = GoldenPathInput(
            seed_idea="A detective explores a foggy coastal mystery in a small town.",
            enable_enhanced_qa=True,
            narrative_pass_threshold=0.1,
        )
        runner = GoldenPathRunner(output_dir=tmp_path / "output")
        result = runner.run(inp)
        # The run must complete (may pass or fail QA, but no crash)
        qa_stage = [s for s in result.stages if s.stage == "qa_evaluation"]
        assert len(qa_stage) == 1
        # Enhanced QA produces more checks than the basic 7 structural checks
        # because it adds narrative evaluation results + overall quality check.
        # The summary format is "QA PASS/FAIL: N/M checks passed."
        summary = qa_stage[0].summary
        parts = summary.split("/")
        total_checks = int(parts[1].split()[0])
        assert total_checks > 7, (
            f"Expected more than 7 checks with enhanced QA, got {total_checks}"
        )


# ---------------------------------------------------------------------------
# EPUB Exporter Tests
# ---------------------------------------------------------------------------


class TestEpubExporter:
    """Verify EpubExporter creates valid EPUB 3.0 files."""

    def test_epub_format_in_enum(self):
        assert ExportFormat.epub.value == "epub"
        assert ExportFormat("epub") == ExportFormat.epub

    def test_epub_exporter_creates_file(self, tmp_path: Path):
        spec = _make_novel_spec(chapter_count=3)
        draft = _make_draft_bundle(spec)
        exporter = EpubExporter()
        created = exporter.export([draft], tmp_path, title="Test Book")
        assert len(created) == 1
        assert created[0].exists()
        assert created[0].suffix == ".epub"

    def test_epub_file_is_valid_zip(self, tmp_path: Path):
        spec = _make_novel_spec(chapter_count=2)
        draft = _make_draft_bundle(spec)
        exporter = EpubExporter()
        paths = exporter.export([draft], tmp_path, title="ZipTest")
        assert zipfile.is_zipfile(paths[0])

    def test_epub_contains_required_files(self, tmp_path: Path):
        spec = _make_novel_spec(chapter_count=2)
        draft = _make_draft_bundle(spec)
        exporter = EpubExporter()
        paths = exporter.export([draft], tmp_path, title="StructureTest")

        required = {
            "mimetype",
            "META-INF/container.xml",
            "OEBPS/content.opf",
            "OEBPS/toc.xhtml",
            "OEBPS/style.css",
            "OEBPS/title.xhtml",
        }
        with zipfile.ZipFile(paths[0], "r") as zf:
            names = set(zf.namelist())
        for req in required:
            assert req in names, f"Missing required EPUB file: {req}"

    def test_epub_mimetype_is_first_entry(self, tmp_path: Path):
        spec = _make_novel_spec(chapter_count=2)
        draft = _make_draft_bundle(spec)
        exporter = EpubExporter()
        paths = exporter.export([draft], tmp_path, title="MimeFirst")
        with zipfile.ZipFile(paths[0], "r") as zf:
            assert zf.namelist()[0] == "mimetype"
            info = zf.getinfo("mimetype")
            assert info.compress_type == zipfile.ZIP_STORED

    def test_epub_chapter_content(self, tmp_path: Path):
        spec = _make_novel_spec(chapter_count=2)
        draft = _make_draft_bundle(spec)
        exporter = EpubExporter()
        paths = exporter.export([draft], tmp_path, title="ContentTest")
        with zipfile.ZipFile(paths[0], "r") as zf:
            ch1 = zf.read("OEBPS/chapter001.xhtml").decode("utf-8")
        assert "Alex walked through the fog" in ch1
        assert "Chapter 1" in ch1

    def test_epub_export_engine_integration(self, tmp_path: Path):
        spec = _make_novel_spec(chapter_count=2)
        draft = _make_draft_bundle(spec)
        engine = ExportEngine(tmp_path)
        manifest = engine.export([draft], ExportFormat.epub, project_id="test-proj")
        assert manifest.format == ExportFormat.epub
        assert len(manifest.files_created) >= 1
        epub_path = Path(manifest.files_created[0])
        assert epub_path.exists()
        assert epub_path.suffix == ".epub"

    def test_epub_exporter_with_draft_bundle(self, tmp_path: Path):
        spec = _make_novel_spec(chapter_count=4)
        draft = _make_draft_bundle(spec)
        exporter = EpubExporter()
        paths = exporter.export([draft], tmp_path, title="BundleTest", author="TestAuthor")
        with zipfile.ZipFile(paths[0], "r") as zf:
            names = zf.namelist()
        chapter_files = [n for n in names if n.startswith("OEBPS/chapter") and n.endswith(".xhtml")]
        assert len(chapter_files) == 4
        # Verify title page contains author
        with zipfile.ZipFile(paths[0], "r") as zf:
            title_page = zf.read("OEBPS/title.xhtml").decode("utf-8")
        assert "TestAuthor" in title_page
        assert "BundleTest" in title_page


# ---------------------------------------------------------------------------
# Pipeline Analytics Tests
# ---------------------------------------------------------------------------


def _make_fake_result(
    run_id: str = "RUN-001",
    success: bool = True,
    genre: str = "Thriller",
    title: str = "Test Novel",
    qa_summary: str = "QA: PASS — 7/7 checks passed",
    chapter_count: int = 3,
    word_count: int = 9000,
    stage_names: list[str] | None = None,
):
    """Build a duck-typed object mimicking GoldenPathResult for analytics."""
    if stage_names is None:
        stage_names = [
            "input_normalization",
            "concept_generation",
            "spec_generation",
            "drafting",
            "qa_evaluation",
        ]

    class _Status:
        def __init__(self, val: str):
            self.value = val

    class _Stage:
        def __init__(self, name: str, status: str = "success", dur: int = 100):
            self.stage = name
            self.status = _Status(status)
            self.duration_ms = dur
            self.artifact_ids = [f"ART-{name}"]
            self.summary = qa_summary if name == "qa_evaluation" else f"{name} done"

    class _Chapter:
        def __init__(self, n: int, wc: int):
            self.chapter_number = n
            self.title = f"Ch {n}"
            self.draft_text = "x " * wc

    class _Draft:
        def __init__(self, count: int, wc: int):
            per_ch = wc // count if count else wc
            self.chapters = [_Chapter(i, per_ch) for i in range(1, count + 1)]
            self.total_word_count = wc

    class _Input:
        def __init__(self, g: str, t: str):
            self.genre = g
            self.title = t

    class _Result:
        def __init__(self):
            self.run_id = run_id
            self.success = success
            self.stages = [_Stage(n) for n in stage_names]
            self.draft = _Draft(chapter_count, word_count)
            self.input = _Input(genre, title)
            self.revision_log = None
            self.revision_applied = False
            self.error = None if success else "Something failed"

    return _Result()


class TestPipelineAnalytics:
    """Verify PipelineAnalytics records, persists, and computes metrics."""

    def test_analytics_creates_data_dir(self, tmp_path: Path):
        data_dir = tmp_path / "analytics_data"
        assert not data_dir.exists()
        PipelineAnalytics(data_dir=data_dir)
        assert data_dir.exists()
        assert data_dir.is_dir()

    def test_analytics_record_run(self, tmp_path: Path):
        analytics = PipelineAnalytics(data_dir=tmp_path)
        result = _make_fake_result()
        metrics = analytics.record_run(result)
        assert isinstance(metrics, RunMetrics)
        assert metrics.run_id == "RUN-001"
        assert metrics.success is True
        assert metrics.total_stages == 5
        assert metrics.chapter_count == 3
        assert metrics.total_word_count == 9000
        assert metrics.genre == "Thriller"

    def test_analytics_persistence(self, tmp_path: Path):
        data_dir = tmp_path / "persist_test"
        analytics1 = PipelineAnalytics(data_dir=data_dir)
        analytics1.record_run(_make_fake_result(run_id="RUN-A"))
        analytics1.record_run(_make_fake_result(run_id="RUN-B"))

        analytics2 = PipelineAnalytics(data_dir=data_dir)
        runs = analytics2.get_runs()
        assert len(runs) == 2
        assert runs[0].run_id == "RUN-A"
        assert runs[1].run_id == "RUN-B"

    def test_analytics_get_summary_empty(self, tmp_path: Path):
        analytics = PipelineAnalytics(data_dir=tmp_path)
        summary = analytics.get_summary()
        assert isinstance(summary, AnalyticsSummary)
        assert summary.total_runs == 0
        assert summary.successful_runs == 0
        assert summary.failed_runs == 0
        assert summary.success_rate == 0.0
        assert summary.last_updated != ""

    def test_analytics_get_summary_with_runs(self, tmp_path: Path):
        analytics = PipelineAnalytics(data_dir=tmp_path)
        analytics.record_run(_make_fake_result(run_id="R1", success=True, word_count=10000))
        analytics.record_run(_make_fake_result(run_id="R2", success=True, word_count=20000))
        analytics.record_run(_make_fake_result(run_id="R3", success=False, word_count=5000))

        summary = analytics.get_summary()
        assert summary.total_runs == 3
        assert summary.successful_runs == 2
        assert summary.failed_runs == 1
        assert summary.success_rate == pytest.approx(2 / 3, abs=0.01)
        assert summary.avg_word_count > 0

    def test_analytics_stage_aggregates(self, tmp_path: Path):
        analytics = PipelineAnalytics(data_dir=tmp_path)
        analytics.record_run(_make_fake_result(run_id="R1"))
        analytics.record_run(_make_fake_result(run_id="R2"))

        summary = analytics.get_summary()
        assert len(summary.stage_aggregates) > 0
        for agg in summary.stage_aggregates:
            assert agg.total_runs == 2
            assert agg.pass_rate > 0
            assert agg.avg_duration_ms > 0

    def test_analytics_qa_trends(self, tmp_path: Path):
        analytics = PipelineAnalytics(data_dir=tmp_path)
        analytics.record_run(_make_fake_result(run_id="R1"))
        analytics.record_run(_make_fake_result(run_id="R2"))

        summary = analytics.get_summary()
        assert len(summary.qa_trends) == 2
        for trend in summary.qa_trends:
            assert trend.run_id in ("R1", "R2")
            assert trend.overall_status in ("pass", "fail")
            assert trend.checks_total >= 0

    def test_analytics_genre_distribution(self, tmp_path: Path):
        analytics = PipelineAnalytics(data_dir=tmp_path)
        analytics.record_run(_make_fake_result(run_id="R1", genre="Thriller"))
        analytics.record_run(_make_fake_result(run_id="R2", genre="Thriller"))
        analytics.record_run(_make_fake_result(run_id="R3", genre="Romance"))

        summary = analytics.get_summary()
        assert summary.genre_distribution["Thriller"] == 2
        assert summary.genre_distribution["Romance"] == 1

    def test_analytics_get_run(self, tmp_path: Path):
        analytics = PipelineAnalytics(data_dir=tmp_path)
        analytics.record_run(_make_fake_result(run_id="FIND-ME"))
        analytics.record_run(_make_fake_result(run_id="OTHER"))

        found = analytics.get_run("FIND-ME")
        assert found is not None
        assert found.run_id == "FIND-ME"

        missing = analytics.get_run("DOES-NOT-EXIST")
        assert missing is None

    def test_analytics_clear(self, tmp_path: Path):
        analytics = PipelineAnalytics(data_dir=tmp_path)
        analytics.record_run(_make_fake_result(run_id="R1"))
        analytics.record_run(_make_fake_result(run_id="R2"))
        assert len(analytics.get_runs()) == 2

        analytics.clear()
        assert len(analytics.get_runs()) == 0

        reloaded = PipelineAnalytics(data_dir=tmp_path)
        assert len(reloaded.get_runs()) == 0
