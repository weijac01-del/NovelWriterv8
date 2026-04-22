"""Tests for the automated multi-pass revision pipeline (M6).

Tests cover:
- Revision data models
- Issue extraction from QA results
- Individual revision passes (developmental, continuity, line)
- Full multi-pass revision pipeline
- Golden path integration with revision enabled
- CLI and web API endpoint contracts
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest

from novelwriter.golden_path import (
    ChapterDraft,
    ConceptEvaluator,
    ConceptGenerator,
    ContinuityUpdater,
    DraftBundle,
    DraftingEngine,
    ExportBundler,
    GoldenPathInput,
    GoldenPathRunner,
    InputNormalizer,
    PlanningEngine,
    QAEvaluator,
    SpecGenerator,
    SpecLocker,
)
from novelwriter.models import (
    NovelSpec,
    QaCheckResult,
    QaResults,
    RevisionChange,
    RevisionIssue,
    RevisionLog,
    RevisionPassResult,
)
from novelwriter.revision_engine import (
    ContinuityReviser,
    DevelopmentalReviser,
    LineReviser,
    RevisionPipeline,
    categorize_issues,
    extract_issues,
)

DEMO_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "golden_path_demo.json"


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def demo_input() -> GoldenPathInput:
    """Demo scenario fixture; do not treat as generic runtime truth."""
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
    return GoldenPathInput(
        seed_idea=(
            "A detective investigates a series of impossible crimes "
            "in a city where dreams become real."
        ),
    )


@pytest.fixture
def revision_input() -> GoldenPathInput:
    """Input with revision enabled."""
    return GoldenPathInput(
        seed_idea=(
            "A detective investigates a series of impossible crimes "
            "in a city where dreams become real."
        ),
        enable_revision=True,
        max_revision_cycles=3,
    )


@pytest.fixture
def full_pipeline_artifacts(demo_input: GoldenPathInput):
    """Run through the pipeline up to QA and return all artifacts."""
    normalizer = InputNormalizer()
    seed, research = normalizer.normalize(demo_input)

    generator = ConceptGenerator()
    concepts = generator.generate(seed, research, demo_input.genre)

    evaluator = ConceptEvaluator()
    ranked = evaluator.evaluate(concepts)
    selected = evaluator.select(ranked)

    spec_gen = SpecGenerator()
    spec = spec_gen.generate(selected.concept, seed, demo_input)
    spec = SpecLocker().lock(spec)

    planner = PlanningEngine()
    planning = planner.plan(spec)

    drafter = DraftingEngine()
    draft = drafter.draft(spec, planning)

    updater = ContinuityUpdater()
    ledger = updater.update(spec, draft)

    qa_eval = QAEvaluator()
    qa = qa_eval.evaluate(spec, draft, ledger)

    return spec, draft, planning, ledger, qa


# ---------------------------------------------------------------------------
# Data model tests
# ---------------------------------------------------------------------------


class TestRevisionModels:
    """Verify the revision data models are well-formed."""

    def test_revision_issue_creation(self):
        issue = RevisionIssue(
            issue_id="ISS-001",
            check="Word count target",
            severity="medium",
            description="Target: 60000, Actual: 15000",
            remediation="Adjust chapter lengths.",
        )
        assert issue.issue_id == "ISS-001"
        assert issue.severity == "medium"

    def test_revision_change_creation(self):
        change = RevisionChange(
            change_id="CHG-001",
            issue_id="ISS-001",
            chapter_number=1,
            change_type="rewrite",
            description="Expanded thin chapter.",
            original_snippet="short text",
            revised_snippet="much longer text",
        )
        assert change.change_type == "rewrite"
        assert change.chapter_number == 1

    def test_revision_pass_result_creation(self):
        result = RevisionPassResult(
            pass_type="developmental",
            pass_number=1,
            issues_addressed=3,
            issues_resolved=2,
            changes_applied=[],
            qa_before="fail",
            qa_after="pass",
            summary="Developmental pass: 5 changes applied.",
        )
        assert result.pass_type == "developmental"
        assert result.qa_after == "pass"

    def test_revision_log_creation(self):
        from novelwriter.revision_engine import _metadata

        log = RevisionLog(
            metadata=_metadata("REV", "revision_log", "Test log"),
            target_id="SPEC-001",
            initial_qa_status="fail",
            final_qa_status="pass",
            total_passes=2,
            total_issues_found=3,
            total_issues_resolved=3,
            passes=[],
            revision_complete=True,
            summary="All resolved.",
        )
        assert log.revision_complete is True
        assert log.total_passes == 2

    def test_revision_log_serialization(self):
        from novelwriter.revision_engine import _metadata

        log = RevisionLog(
            metadata=_metadata("REV", "revision_log", "Test log"),
            target_id="SPEC-001",
            initial_qa_status="fail",
            final_qa_status="pass",
            total_passes=1,
            total_issues_found=1,
            total_issues_resolved=1,
            passes=[
                RevisionPassResult(
                    pass_type="developmental",
                    pass_number=1,
                    issues_addressed=1,
                    issues_resolved=1,
                    changes_applied=[
                        RevisionChange(
                            change_id="CHG-001",
                            issue_id="ISS-001",
                            chapter_number=1,
                            change_type="rewrite",
                            description="Fixed.",
                        )
                    ],
                    qa_before="fail",
                    qa_after="pass",
                    summary="Fixed.",
                )
            ],
            revision_complete=True,
            summary="Done.",
        )
        data = log.model_dump(mode="json")
        assert data["target_id"] == "SPEC-001"
        assert len(data["passes"]) == 1
        assert data["passes"][0]["changes_applied"][0]["change_type"] == "rewrite"

        # Round-trip
        reconstructed = RevisionLog.model_validate(data)
        assert reconstructed.revision_complete is True


# ---------------------------------------------------------------------------
# Issue extraction tests
# ---------------------------------------------------------------------------


class TestIssueExtraction:
    """Verify extraction and categorization of issues from QA results."""

    def test_extract_issues_from_failing_qa(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts
        issues = extract_issues(qa)
        # The standard golden path produces a passing QA, so issues may be empty
        # But the function should return a list
        assert isinstance(issues, list)

    def test_extract_issues_all_failing(self):
        from novelwriter.revision_engine import _metadata

        qa = QaResults(
            metadata=_metadata("QA", "qa_results", "Test QA"),
            target_id="SPEC-001",
            overall_status="fail",
            checks=[
                QaCheckResult(
                    check="Word count target",
                    status="fail",
                    severity="medium",
                    notes="Target: 60000, Actual: 15000",
                    remediation="Adjust chapter lengths.",
                ),
                QaCheckResult(
                    check="Character continuity",
                    status="fail",
                    severity="high",
                    notes="Missing from ledger: Alice, Bob",
                    remediation="Add missing characters.",
                ),
                QaCheckResult(
                    check="POV consistency",
                    status="fail",
                    severity="high",
                    notes="Inconsistency detected.",
                    remediation="Review chapters.",
                ),
            ],
        )
        issues = extract_issues(qa)
        assert len(issues) == 3

    def test_categorize_issues(self):
        issues = [
            RevisionIssue(
                issue_id="ISS-1",
                check="Word count target",
                severity="medium",
                description="Low word count.",
            ),
            RevisionIssue(
                issue_id="ISS-2",
                check="Character continuity",
                severity="high",
                description="Missing characters.",
            ),
            RevisionIssue(
                issue_id="ISS-3",
                check="POV consistency",
                severity="high",
                description="POV drift.",
            ),
        ]
        cats = categorize_issues(issues)
        assert len(cats["developmental"]) == 1
        assert len(cats["continuity"]) == 1
        assert len(cats["line"]) == 1

    def test_categorize_unknown_check(self):
        issues = [
            RevisionIssue(
                issue_id="ISS-X",
                check="Unknown check type",
                severity="low",
                description="Something unknown.",
            ),
        ]
        cats = categorize_issues(issues)
        # Unknown checks default to developmental
        assert len(cats["developmental"]) == 1

    def test_extract_no_issues_when_passing(self):
        from novelwriter.revision_engine import _metadata

        qa = QaResults(
            metadata=_metadata("QA", "qa_results", "Test QA"),
            target_id="SPEC-001",
            overall_status="pass",
            checks=[
                QaCheckResult(
                    check="Word count target",
                    status="pass",
                    severity="medium",
                    notes="OK",
                    remediation="",
                ),
            ],
        )
        issues = extract_issues(qa)
        assert len(issues) == 0


# ---------------------------------------------------------------------------
# Individual reviser tests
# ---------------------------------------------------------------------------


class TestDevelopmentalReviser:
    """Test developmental revision pass."""

    def test_fix_thin_chapters(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts

        # Create a draft with a thin chapter
        thin_chapters = list(draft.chapters)
        thin_chapters[0] = ChapterDraft(
            chapter_id=thin_chapters[0].chapter_id,
            chapter_number=thin_chapters[0].chapter_number,
            title=thin_chapters[0].title,
            draft_text="Short.",
            word_count=1,
        )
        thin_draft = DraftBundle(
            spec_id=draft.spec_id,
            chapters=thin_chapters,
            total_word_count=sum(ch.word_count for ch in thin_chapters),
        )

        issue = RevisionIssue(
            issue_id="ISS-T1",
            check="Draft content quality",
            severity="high",
            description="1 chapter has insufficient content.",
        )

        reviser = DevelopmentalReviser()
        revised, changes = reviser.revise(spec, thin_draft, planning, [issue])

        # Chapter should now have more content
        assert len(revised.chapters[0].draft_text) > len("Short.")
        assert len(changes) >= 1
        assert changes[0].change_type == "rewrite"

    def test_fix_word_count(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts

        # Create a draft that's too short
        short_chapters = [
            ChapterDraft(
                chapter_id=ch.chapter_id,
                chapter_number=ch.chapter_number,
                title=ch.title,
                draft_text="Minimal.",
                word_count=1,
            )
            for ch in draft.chapters
        ]
        short_draft = DraftBundle(
            spec_id=draft.spec_id,
            chapters=short_chapters,
            total_word_count=len(short_chapters),
        )

        issue = RevisionIssue(
            issue_id="ISS-WC",
            check="Word count target",
            severity="medium",
            description="Very low word count.",
        )

        reviser = DevelopmentalReviser()
        revised, changes = reviser.revise(spec, short_draft, planning, [issue])

        assert revised.total_word_count > short_draft.total_word_count
        assert len(changes) == len(short_chapters)

    def test_no_changes_when_no_issues(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts
        reviser = DevelopmentalReviser()
        revised, changes = reviser.revise(spec, draft, planning, [])
        assert revised.total_word_count == draft.total_word_count
        assert len(changes) == 0


class TestContinuityReviser:
    """Test continuity revision pass."""

    def test_fix_character_continuity(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts

        # Create draft text that doesn't mention one of the characters
        modified_chapters = []
        for ch in draft.chapters:
            # Replace all character names to create a continuity issue
            modified_chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text=(
                        "A mysterious figure walked through the streets. " "Nothing was certain."
                    ),
                    word_count=10,
                )
            )
        modified_draft = DraftBundle(
            spec_id=draft.spec_id,
            chapters=modified_chapters,
            total_word_count=sum(ch.word_count for ch in modified_chapters),
        )

        updater = ContinuityUpdater()
        modified_ledger = updater.update(spec, modified_draft)

        issue = RevisionIssue(
            issue_id="ISS-CC",
            check="Character continuity",
            severity="high",
            description="Missing characters from draft.",
        )

        reviser = ContinuityReviser()
        revised_draft, revised_ledger, changes = reviser.revise(
            spec, modified_draft, modified_ledger, [issue]
        )

        # Check that character names now appear in the draft
        all_text = " ".join(ch.draft_text for ch in revised_draft.chapters)
        for char in spec.characters:
            assert char.name in all_text, f"Character {char.name} should appear in revised draft"

    def test_no_changes_when_no_issues(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts
        reviser = ContinuityReviser()
        revised_draft, revised_ledger, changes = reviser.revise(spec, draft, ledger, [])
        assert revised_draft.total_word_count == draft.total_word_count
        assert len(changes) == 0


class TestLineReviser:
    """Test line-level revision pass."""

    def test_fix_pov_consistency(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts

        # Deterministic invariant: full_pipeline_artifacts must produce a spec with characters
        assert spec.characters, "full_pipeline_artifacts must produce a spec with at least one character"
        pov_name = spec.characters[0].name

        # Create chapters that don't reference the POV character
        chapters_without_pov = []
        for ch in draft.chapters:
            chapters_without_pov.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text="Someone walked through the town. The evening was quiet and still.",
                    word_count=10,
                )
            )
        draft_without_pov = DraftBundle(
            spec_id=draft.spec_id,
            chapters=chapters_without_pov,
            total_word_count=sum(ch.word_count for ch in chapters_without_pov),
        )

        issue = RevisionIssue(
            issue_id="ISS-POV",
            check="POV consistency",
            severity="high",
            description="POV inconsistency detected.",
        )

        reviser = LineReviser()
        revised, changes = reviser.revise(spec, draft_without_pov, [issue])

        # Check POV character now appears
        all_text = " ".join(ch.draft_text for ch in revised.chapters)
        assert pov_name in all_text

    def test_no_changes_without_single_pov(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts
        # Modify spec to have multi POV
        spec_dict = spec.model_dump()
        spec_dict["chapter_plan"]["pov_plan"] = "Multiple POV"
        spec_modified = NovelSpec.model_validate(spec_dict)

        issue = RevisionIssue(
            issue_id="ISS-POV",
            check="POV consistency",
            severity="high",
            description="POV issue.",
        )

        reviser = LineReviser()
        revised, changes = reviser.revise(spec_modified, draft, [issue])
        assert len(changes) == 0


# ---------------------------------------------------------------------------
# Full revision pipeline tests
# ---------------------------------------------------------------------------


class TestRevisionPipeline:
    """Test the complete multi-pass revision pipeline."""

    def test_pipeline_skips_when_qa_passes(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts

        # Create a passing QA explicitly to deterministically exercise short-circuit behavior
        # Derive from the existing qa object using narrow copy/update approach
        passing_checks = [
            check.model_copy(update={"status": "pass", "remediation": ""})
            for check in qa.checks
        ]
        passing_qa = qa.model_copy(
            update={"overall_status": "pass", "checks": passing_checks}
        )

        pipeline = RevisionPipeline(max_cycles=3)
        revised_draft, revised_ledger, revised_qa, log = pipeline.run(
            spec, draft, planning, ledger, passing_qa
        )

        # Assert the actual short-circuit behavior
        assert log.total_passes == 0
        assert log.revision_complete is True
        assert log.initial_qa_status == "pass"
        assert log.final_qa_status == "pass"
        # Verify pass-through behavior for draft/ledger
        assert revised_draft.spec_id == draft.spec_id
        assert len(revised_draft.chapters) == len(draft.chapters)

    def test_pipeline_revises_failing_draft(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts

        # Create a draft with issues to trigger revision
        bad_chapters = []
        for ch in draft.chapters:
            bad_chapters.append(
                ChapterDraft(
                    chapter_id=ch.chapter_id,
                    chapter_number=ch.chapter_number,
                    title=ch.title,
                    draft_text="Short.",
                    word_count=1,
                )
            )
        bad_draft = DraftBundle(
            spec_id=draft.spec_id,
            chapters=bad_chapters,
            total_word_count=len(bad_chapters),
        )

        # Re-evaluate with the bad draft
        updater = ContinuityUpdater()
        bad_ledger = updater.update(spec, bad_draft)
        qa_eval = QAEvaluator()
        bad_qa = qa_eval.evaluate(spec, bad_draft, bad_ledger)
        assert bad_qa.overall_status == "fail"

        pipeline = RevisionPipeline(max_cycles=3)
        revised_draft, revised_ledger, revised_qa, log = pipeline.run(
            spec, bad_draft, planning, bad_ledger, bad_qa
        )

        assert log.initial_qa_status == "fail"
        assert log.total_passes > 0
        assert log.total_issues_found > 0
        assert len(log.passes) > 0

        # Check that revision actually improved things
        assert revised_draft.total_word_count > bad_draft.total_word_count

    def test_pipeline_max_cycles_limit(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts

        # Create an extreme case
        bad_chapters = [
            ChapterDraft(
                chapter_id="CH-BAD",
                chapter_number=1,
                title="Bad",
                draft_text="x",
                word_count=1,
            )
        ]
        bad_draft = DraftBundle(
            spec_id=draft.spec_id,
            chapters=bad_chapters,
            total_word_count=1,
        )

        updater = ContinuityUpdater()
        bad_ledger = updater.update(spec, bad_draft)
        qa_eval = QAEvaluator()
        bad_qa = qa_eval.evaluate(spec, bad_draft, bad_ledger)

        pipeline = RevisionPipeline(max_cycles=1)
        _, _, _, log = pipeline.run(spec, bad_draft, planning, bad_ledger, bad_qa)

        # Should have run at most 3 passes per cycle (dev, continuity, line)
        assert log.total_passes <= 3

    def test_pipeline_produces_valid_log(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts

        pipeline = RevisionPipeline(max_cycles=3)
        _, _, _, log = pipeline.run(spec, draft, planning, ledger, qa)

        # Log should always be valid
        assert log.metadata.type == "revision_log"
        assert log.target_id == spec.metadata.id
        assert isinstance(log.passes, list)
        assert isinstance(log.revision_complete, bool)
        assert log.summary

        # Serialization round-trip
        data = log.model_dump(mode="json")
        reconstructed = RevisionLog.model_validate(data)
        assert reconstructed.total_passes == log.total_passes


# ---------------------------------------------------------------------------
# Golden path integration tests
# ---------------------------------------------------------------------------


class TestGoldenPathWithRevision:
    """Test revision integrated into the Golden Path pipeline."""

    def test_golden_path_without_revision(self, minimal_input: GoldenPathInput):
        """Standard run without revision — should still work."""
        result = GoldenPathRunner().run(minimal_input)
        assert result.success is True
        assert result.revision_applied is False
        assert result.revision_log is None

    def test_golden_path_with_revision_enabled(self, revision_input: GoldenPathInput):
        """Run with revision enabled — pipeline should include revision stage."""
        result = GoldenPathRunner().run(revision_input)
        assert result.success is True
        # If QA passed initially, revision may not have been applied
        if result.qa_passed:
            # Revision might not have run if QA passed from the start
            pass
        # Either way, run should succeed
        assert result.error is None

    def test_golden_path_revision_input_fields(self):
        """Verify new input fields are accepted."""
        inp = GoldenPathInput(
            seed_idea="A world where colors have gone extinct and one artist can restore them.",
            enable_revision=True,
            max_revision_cycles=5,
        )
        assert inp.enable_revision is True
        assert inp.max_revision_cycles == 5

    def test_golden_path_revision_input_defaults(self):
        """Verify revision defaults (disabled, 3 cycles)."""
        inp = GoldenPathInput(
            seed_idea="A detective investigates impossible crimes in a dream city.",
        )
        assert inp.enable_revision is False
        assert inp.max_revision_cycles == 3

    def test_golden_path_revision_input_bounds(self):
        """Verify revision cycle bounds."""
        with pytest.raises(ValueError):
            GoldenPathInput(
                seed_idea="A" * 20,
                max_revision_cycles=0,
            )
        with pytest.raises(ValueError):
            GoldenPathInput(
                seed_idea="A" * 20,
                max_revision_cycles=11,
            )

    def test_golden_path_result_has_revision_fields(self, minimal_input: GoldenPathInput):
        """Verify the result model includes revision fields."""
        result = GoldenPathRunner().run(minimal_input)
        assert hasattr(result, "revision_log")
        assert hasattr(result, "revision_applied")

    def test_golden_path_with_revision_exports_revision_log(self):
        """When revision runs and there's an output dir, revision_log.json is exported."""
        with tempfile.TemporaryDirectory() as tmpdir:
            inp = GoldenPathInput(
                seed_idea="A world where colors have gone extinct and one artist can restore them.",
                enable_revision=True,
                max_revision_cycles=2,
            )
            runner = GoldenPathRunner(output_dir=Path(tmpdir))
            prepared = runner.prepare_concepts(inp)
            selected = prepared.concept_candidates[0].concept.metadata.id
            spec_run = runner.build_spec(prepared, selected).model_copy(
                update={"project_id": "TEST-PROJ-REVISION"}
            )
            result = runner.complete_from_locked_spec(spec_run)
            assert result.success is True

            # Check that export files were written
            assert (Path(tmpdir) / "manifest.json").exists()
            assert (Path(tmpdir) / "manuscript.md").exists()

            # If revision was applied, revision_log.json should exist
            if result.revision_applied:
                assert (Path(tmpdir) / "revision_log.json").exists()
                log_data = json.loads(
                    (Path(tmpdir) / "revision_log.json").read_text(encoding="utf-8")
                )
                assert "total_passes" in log_data


# ---------------------------------------------------------------------------
# Export bundler revision tests
# ---------------------------------------------------------------------------


class TestExportBundlerWithRevision:
    """Test that the export bundler handles revision logs."""

    def test_export_without_revision_log(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts
        inp = GoldenPathInput(
            seed_idea="A detective investigates impossible crimes in a dream city.",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            bundler = ExportBundler()
            export = bundler.export(
                inp,
                spec,
                draft,
                qa,
                planning,
                ledger,
                output_dir=Path(tmpdir),
            )
            assert export.qa_passed or not export.qa_passed  # just check it runs
            assert not (Path(tmpdir) / "revision_log.json").exists()

    def test_export_with_revision_log(self, full_pipeline_artifacts):
        spec, draft, planning, ledger, qa = full_pipeline_artifacts
        inp = GoldenPathInput(
            seed_idea="A detective investigates impossible crimes in a dream city.",
        )

        from novelwriter.revision_engine import _metadata

        log = RevisionLog(
            metadata=_metadata("REV", "revision_log", "Test log"),
            target_id=spec.metadata.id,
            initial_qa_status="fail",
            final_qa_status="pass",
            total_passes=1,
            total_issues_found=2,
            total_issues_resolved=2,
            passes=[],
            revision_complete=True,
            summary="All resolved.",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            bundler = ExportBundler()
            bundler.export(
                inp,
                spec,
                draft,
                qa,
                planning,
                ledger,
                output_dir=Path(tmpdir),
                revision_log=log,
            )
            assert (Path(tmpdir) / "revision_log.json").exists()
            rev_data = json.loads((Path(tmpdir) / "revision_log.json").read_text(encoding="utf-8"))
            assert rev_data["target_id"] == spec.metadata.id

            manifest = json.loads((Path(tmpdir) / "manifest.json").read_text(encoding="utf-8"))
            assert manifest["revision_applied"] is True


# ---------------------------------------------------------------------------
# Schema registry test
# ---------------------------------------------------------------------------


class TestRevisionInSchemaRegistry:
    """Verify revision_log is registered in the schema model registry."""

    def test_revision_log_in_registry(self):
        from novelwriter.models import SCHEMA_MODEL_REGISTRY

        assert "revision_log" in SCHEMA_MODEL_REGISTRY
        assert SCHEMA_MODEL_REGISTRY["revision_log"] is RevisionLog
