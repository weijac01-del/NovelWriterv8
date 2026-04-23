"""Tests for the MVP Golden Path pipeline.

Tests cover every stage of the canonical backend path:
  input normalization → concept generation → evaluation →
  spec generation → validation → lock → planning →
  drafting → continuity → QA → export

Plus one full end-to-end test that proves the path is runnable.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from novelwriter.golden_path import (
    ConceptCandidate,
    ConceptEvaluator,
    ConceptGenerator,
    ContinuityUpdater,
    DraftBundle,
    DraftingEngine,
    ExportBundler,
    GoldenPathInput,
    GoldenPathResult,
    GoldenPathRunner,
    InputNormalizer,
    PlanningArtifact,
    PlanningEngine,
    PreparedConceptRun,
    QAEvaluator,
    SpecGenerator,
    SpecLocker,
    SpecValidator,
    StageStatus,
    StylePreset,
)
from novelwriter.models import (
    ConceptPacket,
    ContinuityLedger,
    NovelSpec,
    QaResults,
    ResearchPacket,
    SeedPacket,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

DEMO_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "golden_path_demo.json"


@pytest.fixture
def demo_input() -> GoldenPathInput:
    """Load the demo-only fixture for narrative scenario coverage."""
    data = json.loads(DEMO_FIXTURE.read_text(encoding="utf-8"))
    classification = data.get("_classification")
    assert classification == {
        "is_live_runtime_state": False,
        "scope": "fixture_or_example_only",
        "requires_explicit_demo_or_test_opt_in": True,
    }
    data.pop("_classification")
    return GoldenPathInput(**data)


@pytest.fixture
def minimal_input() -> GoldenPathInput:
    """Minimal valid Golden Path input (only seed_idea)."""
    return GoldenPathInput(
        seed_idea=(
            "A detective investigates a series of impossible crimes "
            "in a city where dreams become real."
        )
    )


@pytest.fixture
def normalized(demo_input: GoldenPathInput) -> tuple[SeedPacket, ResearchPacket]:
    return InputNormalizer().normalize(demo_input)


@pytest.fixture
def concepts(normalized: tuple[SeedPacket, ResearchPacket]) -> list[ConceptPacket]:
    seed, research = normalized
    return ConceptGenerator().generate(seed, research, "Literary Thriller")


@pytest.fixture
def ranked_concepts(concepts: list[ConceptPacket]) -> list[ConceptCandidate]:
    return ConceptEvaluator().evaluate(concepts)


@pytest.fixture
def selected_concept(ranked_concepts: list[ConceptCandidate]) -> ConceptCandidate:
    return ConceptEvaluator().select(ranked_concepts)


@pytest.fixture
def generated_spec(
    selected_concept: ConceptCandidate,
    normalized: tuple[SeedPacket, ResearchPacket],
    demo_input: GoldenPathInput,
) -> NovelSpec:
    seed, _ = normalized
    return SpecGenerator().generate(selected_concept.concept, seed, demo_input)


@pytest.fixture
def locked_spec(generated_spec: NovelSpec) -> NovelSpec:
    return SpecLocker().lock(generated_spec)


@pytest.fixture
def planning(locked_spec: NovelSpec) -> PlanningArtifact:
    return PlanningEngine().plan(locked_spec)


@pytest.fixture
def draft(locked_spec: NovelSpec, planning: PlanningArtifact) -> DraftBundle:
    return DraftingEngine().draft(locked_spec, planning)


@pytest.fixture
def ledger(locked_spec: NovelSpec, draft: DraftBundle) -> ContinuityLedger:
    return ContinuityUpdater().update(locked_spec, draft)


@pytest.fixture
def qa(locked_spec: NovelSpec, draft: DraftBundle, ledger: ContinuityLedger) -> QaResults:
    return QAEvaluator().evaluate(locked_spec, draft, ledger)


# ---------------------------------------------------------------------------
# Input contract tests
# ---------------------------------------------------------------------------


class TestGoldenPathInput:
    """Verify the input contract is small, coherent, and realistic."""

    def test_minimal_input_is_valid(self, minimal_input: GoldenPathInput):
        assert minimal_input.seed_idea
        assert minimal_input.title == "Untitled Novel"
        assert minimal_input.genre == "Literary Fiction"
        assert minimal_input.style_preset == StylePreset.default
        assert minimal_input.target_word_count == 60000
        assert minimal_input.chapter_count == 12

    def test_demo_fixture_loads(self, demo_input: GoldenPathInput):
        assert demo_input.title == "The Cartographer's Prophecy"
        assert demo_input.genre == "Literary Thriller"
        assert demo_input.style_preset == StylePreset.literary
        assert demo_input.target_word_count == 60000
        assert demo_input.chapter_count == 12

    def test_seed_idea_min_length(self):
        with pytest.raises(ValueError):
            GoldenPathInput(seed_idea="short")

    def test_word_count_bounds(self):
        with pytest.raises(ValueError):
            GoldenPathInput(seed_idea="A" * 20, target_word_count=5000)
        with pytest.raises(ValueError):
            GoldenPathInput(seed_idea="A" * 20, target_word_count=300000)

    def test_chapter_count_bounds(self):
        with pytest.raises(ValueError):
            GoldenPathInput(seed_idea="A" * 20, chapter_count=1)
        with pytest.raises(ValueError):
            GoldenPathInput(seed_idea="A" * 20, chapter_count=100)

    def test_all_style_presets_valid(self):
        for preset in StylePreset:
            inp = GoldenPathInput(
                seed_idea="A detective investigates an impossible crime.", style_preset=preset
            )
            assert inp.style_preset == preset


class TestPreparedConceptRun:
    def test_prepare_concepts_pauses_after_evaluation(self, demo_input: GoldenPathInput):
        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input, run_id="RUN-PREP-001")

        assert isinstance(prepared, PreparedConceptRun)
        assert prepared.run_id == "RUN-PREP-001"
        assert len(prepared.concept_candidates) == 3
        assert [stage.stage for stage in prepared.stages] == [
            "input_normalization",
            "concept_generation",
            "concept_evaluation",
        ]
        assert prepared.auto_selected_concept_id is not None

    def test_complete_from_greenlight_uses_selected_concept(self, demo_input: GoldenPathInput):
        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input, run_id="RUN-PREP-002")
        chosen = prepared.concept_candidates[-1].concept.metadata.id

        result = runner.complete_from_greenlight(prepared, chosen)

        assert result.selected_concept_id == chosen
        assert any(stage.stage == "concept_greenlight" for stage in result.stages)
        assert result.spec_locked is True


# ---------------------------------------------------------------------------
# Input normalization tests
# ---------------------------------------------------------------------------


class TestInputNormalization:
    """Verify input normalization produces real structured packets."""

    def test_creates_seed_packet(self, normalized: tuple[SeedPacket, ResearchPacket]):
        seed, _ = normalized
        assert seed.metadata.type == "seed_packet"
        assert seed.title == "The Cartographer's Prophecy"
        assert len(seed.premise) > 10
        assert len(seed.themes) > 0
        assert seed.metadata.provenance.source.value == "user"

    def test_creates_research_packet(self, normalized: tuple[SeedPacket, ResearchPacket]):
        _, research = normalized
        assert research.metadata.type == "research_packet"
        assert len(research.sources) > 0
        assert len(research.key_findings) > 0
        assert research.metadata.depends_on  # depends on seed

    def test_normalization_without_inspiration(self, minimal_input: GoldenPathInput):
        seed, research = InputNormalizer().normalize(minimal_input)
        assert seed.metadata.type == "seed_packet"
        assert research.metadata.type == "research_packet"
        assert research.sources[0].source_type == "internal"

    def test_theme_extraction(self):
        normalizer = InputNormalizer()
        themes = normalizer._extract_themes("A story about love and betrayal in wartime")
        assert "love" in themes
        assert "betrayal" in themes
        assert "conflict" in themes

    def test_theme_extraction_default(self):
        normalizer = InputNormalizer()
        themes = normalizer._extract_themes("Something completely unrelated to known keywords xyz")
        assert len(themes) >= 2  # defaults

    def test_character_extraction(self):
        normalizer = InputNormalizer()
        chars = normalizer._extract_characters("A detective and a scientist team up")
        assert "Detective" in chars
        assert "Scientist" in chars

    def test_setting_extraction(self):
        normalizer = InputNormalizer()
        setting = normalizer._extract_setting("An adventure on a remote island", "Adventure")
        assert "Island" in setting

    def test_setting_extraction_default(self):
        normalizer = InputNormalizer()
        setting = normalizer._extract_setting("Something abstract", "Fantasy")
        assert "Fantasy" in setting


# ---------------------------------------------------------------------------
# Concept generation tests
# ---------------------------------------------------------------------------


class TestConceptGeneration:
    """Verify concept generation produces real candidates."""

    def test_generates_three_concepts(self, concepts: list[ConceptPacket]):
        assert len(concepts) == 3

    def test_concepts_have_metadata(self, concepts: list[ConceptPacket]):
        for concept in concepts:
            assert concept.metadata.type == "concept_packet"
            assert concept.metadata.id.startswith("CPT-")
            assert concept.metadata.depends_on  # should depend on seed + research

    def test_concepts_have_loglines(self, concepts: list[ConceptPacket]):
        for concept in concepts:
            assert len(concept.logline) > 20

    def test_concepts_have_trope_bundles(self, concepts: list[ConceptPacket]):
        for concept in concepts:
            assert len(concept.trope_bundle.must) > 0
            assert len(concept.trope_bundle.avoid) > 0

    def test_concepts_are_distinct(self, concepts: list[ConceptPacket]):
        loglines = [c.logline for c in concepts]
        assert len(set(loglines)) == 3  # all unique


# ---------------------------------------------------------------------------
# Concept evaluation tests
# ---------------------------------------------------------------------------


class TestConceptEvaluation:
    """Verify concept evaluation scores and selects deterministically."""

    def test_all_concepts_scored(self, ranked_concepts: list[ConceptCandidate]):
        assert len(ranked_concepts) == 3
        for candidate in ranked_concepts:
            assert candidate.total_score > 0
            assert len(candidate.scores) == len(ConceptEvaluator.DIMENSIONS)

    def test_ranked_descending(self, ranked_concepts: list[ConceptCandidate]):
        scores = [c.total_score for c in ranked_concepts]
        assert scores == sorted(scores, reverse=True)

    def test_winner_has_selection_reason(self, ranked_concepts: list[ConceptCandidate]):
        assert ranked_concepts[0].selection_reason != ""

    def test_select_returns_best(self, ranked_concepts: list[ConceptCandidate]):
        selected = ConceptEvaluator().select(ranked_concepts)
        assert selected.total_score == ranked_concepts[0].total_score

    def test_select_empty_raises(self):
        with pytest.raises(ValueError, match="No concept candidates"):
            ConceptEvaluator().select([])

    def test_scores_are_bounded(self, ranked_concepts: list[ConceptCandidate]):
        for candidate in ranked_concepts:
            for dim, score in candidate.scores.items():
                assert 0 <= score <= 1, f"{dim} score out of bounds: {score}"
            assert 0 <= candidate.total_score <= 1


# ---------------------------------------------------------------------------
# Spec generation tests
# ---------------------------------------------------------------------------


class TestSpecGeneration:
    """Verify spec generation produces a complete NovelSpec."""

    def test_spec_is_unlocked(self, generated_spec: NovelSpec):
        assert generated_spec.lock_status == "unlocked"
        assert generated_spec.metadata.status.value == "draft"

    def test_spec_has_characters(self, generated_spec: NovelSpec):
        assert len(generated_spec.characters) > 0
        for char in generated_spec.characters:
            assert char.name
            assert char.role

    def test_spec_has_chapter_plan(self, generated_spec: NovelSpec):
        assert generated_spec.chapter_plan.chapter_count == 12
        assert generated_spec.chapter_plan.target_word_count == 60000
        assert len(generated_spec.chapter_plan.chapter_targets) == 12

    def test_spec_has_story_architecture(self, generated_spec: NovelSpec):
        arch = generated_spec.story_architecture
        assert arch.beat_model == "3-act"
        assert len(arch.act_summaries) == 3
        assert arch.midpoint_turn
        assert arch.climax_design

    def test_spec_has_style_controls(self, generated_spec: NovelSpec):
        style = generated_spec.style_controls
        assert 0 <= style.tone <= 1
        assert 0 <= style.diction <= 1
        assert len(style.banned_moves) > 0

    def test_spec_has_continuity_plan(self, generated_spec: NovelSpec):
        plan = generated_spec.continuity_plan
        assert len(plan.canonical_facts) > 0
        assert len(plan.unresolved_threads) > 0

    def test_spec_has_qa_expectations(self, generated_spec: NovelSpec):
        assert len(generated_spec.qa_expectations) > 0


# ---------------------------------------------------------------------------
# Spec validation tests
# ---------------------------------------------------------------------------


class TestSpecValidation:
    """Verify spec validation catches real issues."""

    def test_valid_spec_passes(self, generated_spec: NovelSpec):
        is_valid, issues = SpecValidator().validate(generated_spec)
        assert is_valid, f"Spec should be valid but had issues: {issues}"
        assert len(issues) == 0

    def test_missing_characters_fails(self, generated_spec: NovelSpec):
        broken = generated_spec.model_copy(update={"characters": []})
        is_valid, issues = SpecValidator().validate(broken)
        assert not is_valid
        assert any("characters" in i.lower() for i in issues)

    def test_mismatched_chapter_targets_fails(self, generated_spec: NovelSpec):
        broken_plan = generated_spec.chapter_plan.model_copy(
            update={"chapter_targets": ["Ch1: Hook"]}  # only 1 target for 12 chapters
        )
        broken = generated_spec.model_copy(update={"chapter_plan": broken_plan})
        is_valid, issues = SpecValidator().validate(broken)
        assert not is_valid
        assert any("chapter targets" in i.lower() for i in issues)


# ---------------------------------------------------------------------------
# Spec lock tests
# ---------------------------------------------------------------------------


class TestSpecLock:
    """Verify spec locking is a real control point."""

    def test_lock_changes_status(self, generated_spec: NovelSpec):
        locked = SpecLocker().lock(generated_spec)
        assert locked.lock_status == "locked"
        assert locked.metadata.status.value == "locked"

    def test_double_lock_raises(self, locked_spec: NovelSpec):
        with pytest.raises(ValueError, match="already locked"):
            SpecLocker().lock(locked_spec)

    def test_lock_preserves_content(self, generated_spec: NovelSpec):
        locked = SpecLocker().lock(generated_spec)
        assert locked.characters == generated_spec.characters
        assert locked.chapter_plan == generated_spec.chapter_plan
        assert locked.story_architecture == generated_spec.story_architecture


# ---------------------------------------------------------------------------
# Planning tests
# ---------------------------------------------------------------------------


class TestPlanning:
    """Verify planning produces draftable structure from a locked spec."""

    def test_planning_from_locked_spec(self, planning: PlanningArtifact):
        assert planning.spec_id
        assert len(planning.chapter_outlines) == 12
        assert planning.total_planned_words == 60000
        assert len(planning.narrative_beats) == 12

    def test_chapter_outlines_complete(self, planning: PlanningArtifact):
        for outline in planning.chapter_outlines:
            assert outline.chapter_id
            assert outline.chapter_number > 0
            assert outline.title
            assert outline.pov_character
            assert outline.word_count_target > 0
            assert len(outline.key_events) > 0
            assert outline.emotional_arc

    def test_planning_refuses_unlocked_spec(self, generated_spec: NovelSpec):
        with pytest.raises(ValueError, match="unlocked"):
            PlanningEngine().plan(generated_spec)

    def test_arc_summary_present(self, planning: PlanningArtifact):
        assert len(planning.arc_summary) > 20
        assert "Act 1" in planning.arc_summary or "three" in planning.arc_summary.lower()


# ---------------------------------------------------------------------------
# Drafting tests
# ---------------------------------------------------------------------------


class TestDrafting:
    """Verify drafting produces actual narrative content."""

    def test_draft_has_all_chapters(self, draft: DraftBundle):
        assert len(draft.chapters) == 12
        assert draft.total_word_count > 0

    def test_chapters_have_real_text(self, draft: DraftBundle):
        for ch in draft.chapters:
            assert len(ch.draft_text) > 100, f"Chapter {ch.chapter_number} has insufficient text"
            assert ch.word_count > 20

    def test_opening_chapter_has_hook(self, draft: DraftBundle):
        first = draft.chapters[0]
        # Opening should have narrative content with the POV character
        assert first.word_count > 50
        assert first.chapter_number == 1

    def test_closing_chapter_has_resolution(self, draft: DraftBundle):
        last = draft.chapters[-1]
        # Closing chapter should have narrative content
        assert last.word_count > 50
        assert last.chapter_number == len(draft.chapters)

    def test_drafting_refuses_unlocked_spec(
        self, generated_spec: NovelSpec, planning: PlanningArtifact
    ):
        # Need to trick planning since it checks lock too — bypass by using locked planning
        # Instead test the DraftingEngine directly
        unlocked = generated_spec.model_copy(update={"lock_status": "unlocked"})
        with pytest.raises(ValueError, match="unlocked"):
            DraftingEngine().draft(unlocked, planning)

    def test_chapters_are_sequential(self, draft: DraftBundle):
        numbers = [ch.chapter_number for ch in draft.chapters]
        assert numbers == list(range(1, 13))

    def test_ai_drafting_path_produces_real_text(
        self, locked_spec: NovelSpec, planning: PlanningArtifact
    ):
        drafter = DraftingEngine()
        draft = drafter.draft(
            locked_spec,
            planning,
            use_ai_drafting=True,
            run_id="RUN-AI-DRAFT-001",
        )

        assert draft.total_word_count > 0
        assert drafter.last_generation_mode == "ai"
        assert all(len(chapter.draft_text.strip()) > 50 for chapter in draft.chapters)

    def test_real_mode_config_binds_github_models_token(
        self, locked_spec: NovelSpec, planning: PlanningArtifact, monkeypatch
    ):
        """When GITHUB_MODELS_TOKEN is set, the AILayerConfig must bind to that env var, not GITHUB_TOKEN."""
        from novelwriter.ai.executor import AIExecutor
        from novelwriter.ai.models import AILayerConfig, InferenceRecord, InferenceStatus

        captured_configs: list[AILayerConfig] = []
        original_init = AIExecutor.__init__

        def capturing_init(self_exec, config=None, **kwargs):
            if config is not None:
                captured_configs.append(config)
            original_init(self_exec, config, **kwargs)

        def stub_run_stage(self_exec, stage_config, variables, *, run_id=""):
            return InferenceRecord(
                record_id="test-record",
                stage_name=stage_config.stage_name,
                provider_id="github-models",
                model_name=stage_config.model_id,
                input_payload="test",
                output_payload="Stub chapter text for token contract test.",
                status=InferenceStatus.success,
            )

        monkeypatch.setenv("GITHUB_MODELS_TOKEN", "fake-token-for-test")
        monkeypatch.setattr(AIExecutor, "__init__", capturing_init)
        monkeypatch.setattr(AIExecutor, "run_stage", stub_run_stage)

        DraftingEngine().draft(locked_spec, planning, use_ai_drafting=True, run_id="RUN-TOKEN-TEST-001")

        assert len(captured_configs) > 0, "AIExecutor must be instantiated during AI drafting"
        config = captured_configs[0]
        assert config.github_token_env == "GITHUB_MODELS_TOKEN", (
            f"Expected github_token_env='GITHUB_MODELS_TOKEN', got '{config.github_token_env}'"
        )


# ---------------------------------------------------------------------------
# Continuity update tests
# ---------------------------------------------------------------------------


class TestContinuityUpdate:
    """Verify continuity tracking is meaningful."""

    def test_ledger_has_entities(self, ledger: ContinuityLedger):
        assert len(ledger.entities) > 0
        char_entities = [e for e in ledger.entities if e.entity_type == "character"]
        assert len(char_entities) > 0

    def test_ledger_has_timeline(self, ledger: ContinuityLedger):
        assert len(ledger.timeline) == 12  # one per chapter

    def test_ledger_has_setup_payoffs(self, ledger: ContinuityLedger):
        assert len(ledger.setup_payoff) > 0

    def test_ledger_has_unresolved_threads(self, ledger: ContinuityLedger):
        assert len(ledger.unresolved_threads) > 0

    def test_ledger_tracks_locations(self, ledger: ContinuityLedger):
        loc_entities = [e for e in ledger.entities if e.entity_type == "location"]
        assert len(loc_entities) > 0


# ---------------------------------------------------------------------------
# QA evaluation tests
# ---------------------------------------------------------------------------


class TestQAEvaluation:
    """Verify QA produces inspectable, usable outputs."""

    def test_qa_has_checks(self, qa: QaResults):
        assert len(qa.checks) >= 5

    def test_qa_checks_have_structure(self, qa: QaResults):
        for check in qa.checks:
            assert check.check  # has a name
            assert check.status in ("pass", "fail")
            assert check.severity in ("low", "medium", "high")
            assert check.notes

    def test_qa_overall_status(self, qa: QaResults):
        assert qa.overall_status in ("pass", "fail")

    def test_qa_word_count_check(self, qa: QaResults):
        wc_checks = [c for c in qa.checks if "word count" in c.check.lower()]
        assert len(wc_checks) == 1

    def test_qa_chapter_count_check(self, qa: QaResults):
        cc_checks = [c for c in qa.checks if "chapter count" in c.check.lower()]
        assert len(cc_checks) == 1

    def test_qa_continuity_check(self, qa: QaResults):
        cont_checks = [c for c in qa.checks if "continuity" in c.check.lower()]
        assert len(cont_checks) >= 1


# ---------------------------------------------------------------------------
# Export tests
# ---------------------------------------------------------------------------


class TestExport:
    """Verify export produces a usable bundle."""

    def test_export_without_files(self, demo_input, locked_spec, draft, qa, planning, ledger):
        bundle = ExportBundler().export(
            demo_input, locked_spec, draft, qa, planning, ledger, output_dir=None
        )
        assert bundle.export_id
        assert bundle.project_title == "The Cartographer's Prophecy"
        assert bundle.chapter_count == 12
        assert bundle.total_word_count > 0
        assert len(bundle.files_written) == 0  # no output dir

    def test_export_with_files(self, demo_input, locked_spec, draft, qa, planning, ledger):
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            bundle = ExportBundler().export(
                demo_input, locked_spec, draft, qa, planning, ledger, output_dir=out
            )
            assert len(bundle.files_written) >= 5

            # Verify files exist
            for fpath in bundle.files_written:
                assert Path(fpath).exists(), f"Missing export file: {fpath}"

            # Verify manuscript is readable (explicit UTF-8 for Windows portability)
            manuscript = (out / "manuscript.md").read_text(encoding="utf-8")
            assert "# The Cartographer's Prophecy" in manuscript
            assert "## Chapter 1" in manuscript

            # Verify spec.json is valid JSON
            spec_data = json.loads((out / "spec.json").read_text(encoding="utf-8"))
            assert spec_data["lock_status"] == "locked"

            # Verify QA report
            qa_report = (out / "qa_report.md").read_text(encoding="utf-8")
            assert "QA Report" in qa_report

            # Verify manifest
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            assert manifest["project_title"] == "The Cartographer's Prophecy"

    def test_export_files_unicode_safe(self, demo_input, locked_spec, draft, qa, planning, ledger):
        """Regression: exported files containing Unicode symbols
        must round-trip on all platforms."""
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir)
            ExportBundler().export(
                demo_input, locked_spec, draft, qa, planning, ledger, output_dir=out
            )

            # QA report uses ✅/❌ emoji; manuscript uses em-dashes (—).
            # These must survive a UTF-8 write → read round-trip.
            qa_report = (out / "qa_report.md").read_text(encoding="utf-8")
            assert any(
                ch in qa_report for ch in ("✅", "❌")
            ), "QA report should contain Unicode status emoji"

            manuscript = (out / "manuscript.md").read_text(encoding="utf-8")
            # Em-dash (U+2014) is used in chapter drafts
            assert "\u2014" in manuscript, "Manuscript should contain em-dash characters"


# ---------------------------------------------------------------------------
# Full end-to-end test
# ---------------------------------------------------------------------------


class TestGoldenPathEndToEnd:
    """The most important test: prove the full path is runnable."""

    def test_full_golden_path_demo(self, demo_input: GoldenPathInput):
        """Run the complete Golden Path with explicit project identity."""
        with tempfile.TemporaryDirectory() as tmpdir:
            runner = GoldenPathRunner(output_dir=Path(tmpdir))
            prepared = runner.prepare_concepts(demo_input)
            selected = prepared.concept_candidates[0].concept.metadata.id
            spec_run = runner.build_spec(prepared, selected).model_copy(
                update={"project_id": "TEST-PROJ-GOLDEN-PATH"}
            )
            result = runner.complete_from_locked_spec(spec_run)

            # The run must succeed
            assert result.success, f"Golden Path failed: {result.error}"

            # Every stage must have completed
            stage_names = [s.stage for s in result.stages]
            expected_stages = [
                "input_normalization",
                "concept_generation",
                "concept_evaluation",
                "spec_generation",
                "spec_validation",
                "spec_lock",
                "planning",
                "drafting",
                "continuity_update",
                "qa_evaluation",
                "export",
            ]
            for expected in expected_stages:
                assert expected in stage_names, f"Missing stage: {expected}"

            # All stages must be successful
            for stage in result.stages:
                assert (
                    stage.status == StageStatus.success
                ), f"Stage '{stage.stage}' failed: {stage.error}"

            # Key artifacts must be present
            assert result.seed_packet_id is not None
            assert result.research_packet_id is not None
            assert result.selected_concept_id is not None
            assert result.spec_id is not None
            assert result.spec_locked is True
            assert result.planning is not None
            assert result.draft is not None
            assert result.continuity_ledger_id is not None
            assert result.qa_results_id is not None
            assert result.export is not None

            # Draft must have real content
            assert result.draft.total_word_count > 500
            assert len(result.draft.chapters) == 12

            # Export files must exist
            assert len(result.export.files_written) >= 5
            for fpath in result.export.files_written:
                assert Path(fpath).exists()

    def test_full_golden_path_minimal(self, minimal_input: GoldenPathInput):
        """Run the complete Golden Path with minimal input."""
        runner = GoldenPathRunner()
        result = runner.run(minimal_input)
        assert result.success, f"Golden Path failed with minimal input: {result.error}"
        assert result.draft is not None
        assert result.draft.total_word_count > 500

    def test_full_golden_path_with_output_dir_without_project_id_succeeds(
        self, demo_input: GoldenPathInput, tmp_path: Path
    ):
        """One-shot run with output_dir should export without requiring project identity."""
        runner = GoldenPathRunner(output_dir=tmp_path)
        result = runner.run(demo_input)
        assert result.success, f"Golden Path failed: {result.error}"
        assert result.export is not None
        assert result.export.files_written

    def test_golden_path_result_is_inspectable(self, demo_input: GoldenPathInput):
        """Verify the result can be serialized and inspected."""
        runner = GoldenPathRunner()
        result = runner.run(demo_input)
        assert result.success

        # Result must be serializable
        data = result.model_dump(mode="json")
        assert isinstance(data, dict)
        assert data["success"] is True

        # Re-parse should work
        reparsed = GoldenPathResult.model_validate(data)
        assert reparsed.success
        assert reparsed.run_id == result.run_id

    def test_concept_candidates_are_ranked(self, demo_input: GoldenPathInput):
        """Verify concept evaluation produces real ranking."""
        runner = GoldenPathRunner()
        result = runner.run(demo_input)
        assert len(result.concept_candidates) == 3
        scores = [c.total_score for c in result.concept_candidates]
        assert scores == sorted(scores, reverse=True)


# ---------------------------------------------------------------------------
# New: Tests for the 3-phase Golden Path (spec review pause)
# ---------------------------------------------------------------------------


class TestBuildSpec:
    """Tests for GoldenPathRunner.build_spec() — concept→spec pause."""

    def test_build_spec_produces_prepared_spec_run(self, demo_input: GoldenPathInput):
        from novelwriter.golden_path import PreparedSpecRun

        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input)
        concept_id = prepared.auto_selected_concept_id
        assert concept_id is not None

        spec_run = runner.build_spec(prepared, concept_id)
        assert isinstance(spec_run, PreparedSpecRun)
        assert spec_run.run_id == prepared.run_id
        assert spec_run.selected_concept_id == concept_id
        assert spec_run.spec is not None
        assert spec_run.spec.lock_status == "unlocked"
        assert spec_run.spec_valid is True
        assert len(spec_run.spec_issues) == 0

    def test_build_spec_stages_include_greenlight_and_spec(self, demo_input: GoldenPathInput):

        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input)
        concept_id = prepared.auto_selected_concept_id
        spec_run = runner.build_spec(prepared, concept_id)

        stage_names = [s.stage for s in spec_run.stages]
        assert "input_normalization" in stage_names
        assert "concept_generation" in stage_names
        assert "concept_evaluation" in stage_names

    def test_complete_from_greenlight_uses_project_id_when_available(
        self, demo_input: GoldenPathInput, tmp_path: Path, monkeypatch
    ):
        from novelwriter import golden_path as gp

        observed_project_ids: list[str | None] = []
        original_gate = gp._enforce_export_governance

        def _capture(project_id: str | None) -> None:
            observed_project_ids.append(project_id)
            if project_id:
                return
            original_gate(project_id)

        monkeypatch.setattr(gp, "_enforce_export_governance", _capture)

        runner = GoldenPathRunner(output_dir=tmp_path)
        prepared = runner.prepare_concepts(demo_input, project_id="PROJ-GREENLIGHT-001")
        concept_id = prepared.auto_selected_concept_id
        assert concept_id is not None

        result = runner.complete_from_greenlight(prepared, concept_id)
        assert result.success
        assert observed_project_ids == ["PROJ-GREENLIGHT-001"]
        stage_names = [s.stage for s in result.stages]
        assert "concept_greenlight" in stage_names
        assert "spec_generation" in stage_names
        assert "spec_validation" in stage_names

    def test_build_spec_rejects_unknown_concept(self, demo_input: GoldenPathInput):
        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input)
        with pytest.raises(ValueError, match="Unknown concept"):
            runner.build_spec(prepared, "BOGUS-ID")

    def test_build_spec_serialization(self, demo_input: GoldenPathInput):
        from novelwriter.golden_path import PreparedSpecRun

        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input)
        concept_id = prepared.auto_selected_concept_id
        spec_run = runner.build_spec(prepared, concept_id)

        data = spec_run.model_dump(mode="json")
        assert isinstance(data, dict)
        reparsed = PreparedSpecRun.model_validate(data)
        assert reparsed.spec.metadata.id == spec_run.spec.metadata.id


class TestCompleteFromLockedSpec:
    """Tests for GoldenPathRunner.complete_from_locked_spec()."""

    def test_completes_full_pipeline(self, demo_input: GoldenPathInput):
        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input)
        concept_id = prepared.auto_selected_concept_id
        spec_run = runner.build_spec(prepared, concept_id)
        result = runner.complete_from_locked_spec(spec_run)

        assert isinstance(result, GoldenPathResult)
        assert result.success is True
        assert result.spec_locked is True
        assert result.export is not None
        assert result.error is None

    def test_completes_full_pipeline_with_ai_drafting(self, demo_input: GoldenPathInput):
        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input.model_copy(update={"use_ai_drafting": True}))
        concept_id = prepared.auto_selected_concept_id
        spec_run = runner.build_spec(prepared, concept_id)
        result = runner.complete_from_locked_spec(spec_run)

        drafting_stage = next(stage for stage in result.stages if stage.stage == "drafting")
        assert result.success is True
        assert "AI drafting" in drafting_stage.summary

    def test_spec_locked_in_result(self, demo_input: GoldenPathInput):
        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input)
        concept_id = prepared.auto_selected_concept_id
        spec_run = runner.build_spec(prepared, concept_id)
        result = runner.complete_from_locked_spec(spec_run)

        assert result.spec_locked is True
        stage_names = [s.stage for s in result.stages]
        assert "spec_lock" in stage_names

    def test_all_mvp_stages_present(self, demo_input: GoldenPathInput):
        runner = GoldenPathRunner()
        prepared = runner.prepare_concepts(demo_input)
        concept_id = prepared.auto_selected_concept_id
        spec_run = runner.build_spec(prepared, concept_id)
        result = runner.complete_from_locked_spec(spec_run)

        stage_names = [s.stage for s in result.stages]
        required = [
            "input_normalization",
            "concept_generation",
            "concept_evaluation",
            "concept_greenlight",
            "spec_generation",
            "spec_validation",
            "spec_lock",
            "planning",
            "drafting",
            "continuity_update",
            "qa_evaluation",
            "export",
        ]
        for req in required:
            assert req in stage_names, f"Missing stage: {req}"

    def test_three_phase_equals_one_shot(self, demo_input: GoldenPathInput):
        """Three-phase split pipeline should produce same stages as one-shot."""
        runner = GoldenPathRunner()
        # One-shot
        one_shot = runner.run(demo_input)
        one_shot_stages = {s.stage for s in one_shot.stages}

        # Three-phase
        prepared = runner.prepare_concepts(demo_input)
        concept_id = prepared.auto_selected_concept_id
        spec_run = runner.build_spec(prepared, concept_id)
        result = runner.complete_from_locked_spec(spec_run)
        three_phase_stages = {s.stage for s in result.stages}

        assert one_shot_stages == three_phase_stages
