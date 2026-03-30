"""Tests for the AI-driven SpecBuilder.

Covers:
- Procedural fallback generation (no AI)
- AI output → NovelSpec mapping
- Character extraction and fallback
- Style resolution
- Integration with the golden path
- Validation of generated specs
"""

from __future__ import annotations

import json
from unittest.mock import Mock

import pytest

from novelwriter.ai import (
    AIExecutor,
    InferenceRecord,
    InferenceStatus,
)
from novelwriter.golden_path import (
    GoldenPathInput,
    GoldenPathRunner,
    SpecValidator,
)
from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    ConceptPacket,
    NovelSpec,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
    SeedPacket,
    TropeBundle,
)
from novelwriter.spec_builder import SpecBuilder, SpecBuildResult

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _metadata(prefix: str, typ: str, summary: str = "test") -> BaseMetadata:
    return BaseMetadata(
        id=f"{prefix}-000001",
        type=typ,
        status=ArtifactStatus.active,
        version="v1.0",
        created="2025-01-28",
        updated="2025-01-28",
        depends_on=[],
        tags=[typ],
        provenance=Provenance(
            source=ProvenanceSource.generated,
            rights=ProvenanceRights.owned,
        ),
        summary=summary,
    )


@pytest.fixture
def seed() -> SeedPacket:
    return SeedPacket(
        metadata=_metadata("PKT", "seed_packet", "Test seed"),
        title="Snowbound Signal",
        premise="A stranded team discovers a signal in the blizzard.",
        content_summary="Short outline.",
        themes=["survival", "trust"],
        characters=["Dr. Lane", "Kai"],
        setting="Remote research station",
        source_notes="Test fixture.",
        extraction_notes="Themes inferred from synopsis.",
    )


@pytest.fixture
def concept() -> ConceptPacket:
    return ConceptPacket(
        metadata=_metadata("CPT", "concept_packet", "Test concept"),
        logline="A blizzard reveals a hidden signal that could end the mission.",
        pitch="Isolation thriller with a scientific mystery.",
        target_audience="Adult thriller readers",
        reader_promise="Tense survival stakes and a conspiratorial mystery.",
        trope_bundle=TropeBundle(
            must=["isolated setting"],
            prefer=["found footage"],
            avoid=["aliens"],
        ),
        differentiation="Focus on signal decoding, not monster threat.",
        recommended_style_palette_id="STYLE-000001",
        risk_flags=["claustrophobic content"],
    )


@pytest.fixture
def builder() -> SpecBuilder:
    """SpecBuilder with mock AI (default)."""
    return SpecBuilder()


# ---------------------------------------------------------------------------
# Basic build tests
# ---------------------------------------------------------------------------


class TestSpecBuilderBasic:
    """Core build tests using fallback mode."""

    def test_build_returns_spec_build_result(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed)
        assert isinstance(result, SpecBuildResult)
        assert isinstance(result.spec, NovelSpec)

    def test_spec_is_unlocked(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed)
        assert result.spec.lock_status == "unlocked"

    def test_spec_has_correct_chapter_count(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, chapter_count=18)
        assert result.spec.chapter_plan.chapter_count == 18

    def test_chapter_targets_match_count(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        for count in (3, 12, 24, 48):
            result = builder.build(concept, seed, chapter_count=count)
            assert len(result.spec.chapter_plan.chapter_targets) == count

    def test_spec_has_characters(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed)
        assert len(result.spec.characters) >= 1

    def test_characters_from_seed(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        """When AI returns no characters, the builder uses seed characters."""
        mock_executor = Mock(spec=AIExecutor)
        mock_executor.run_stage.return_value = _make_inference_record(
            status=InferenceStatus.no_provider,
        )
        builder = SpecBuilder(executor=mock_executor)
        result = builder.build(concept, seed)
        names = {c.name for c in result.spec.characters}
        assert "Dr. Lane" in names
        assert "Kai" in names

    def test_genre_from_argument(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, genre="Thriller")
        assert result.spec.commercial_positioning.genre == "Thriller"

    def test_genre_defaults_to_trope_bundle(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed)
        assert result.spec.commercial_positioning.genre == "isolated setting"

    def test_target_word_count(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, target_word_count=100000)
        assert result.spec.chapter_plan.target_word_count == 100000

    def test_depends_on_concept(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed)
        assert concept.metadata.id in result.spec.metadata.depends_on

    def test_style_controls_valid(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, genre="Thriller")
        sc = result.spec.style_controls
        assert 0 <= sc.tone <= 1
        assert 0 <= sc.diction <= 1
        assert 0 <= sc.rhythm <= 1
        assert 0 <= sc.narration_distance <= 1
        assert 0 <= sc.content_intensity <= 1

    def test_metadata_status_is_draft(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed)
        assert result.spec.metadata.status == ArtifactStatus.draft


# ---------------------------------------------------------------------------
# Validation integration
# ---------------------------------------------------------------------------


class TestSpecValidation:
    """Ensure the builder's output passes the existing SpecValidator."""

    def test_spec_passes_validation(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, chapter_count=12, target_word_count=60000)
        validator = SpecValidator()
        is_valid, issues = validator.validate(result.spec)
        assert is_valid, f"Spec validation failed: {issues}"

    def test_spec_passes_validation_many_chapters(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, chapter_count=48)
        validator = SpecValidator()
        is_valid, issues = validator.validate(result.spec)
        assert is_valid, f"Spec validation failed: {issues}"


# ---------------------------------------------------------------------------
# AI integration tests (with mock executor)
# ---------------------------------------------------------------------------


def _make_inference_record(
    *,
    status: InferenceStatus = InferenceStatus.success,
    parsed: dict | None = None,
    output: str = "",
) -> InferenceRecord:
    return InferenceRecord(
        record_id="inf-test123",
        run_id="run-test",
        stage_name="spec_generation",
        provider_id="mock-ai",
        model_name="gpt-4o-mini",
        prompt_id="spec_generation",
        input_payload="test input",
        output_payload=output or json.dumps(parsed or {}),
        parsed_result=parsed,
        status=status,
    )


class TestAIIntegration:
    """Tests with a mocked AI executor to verify AI output mapping."""

    def test_ai_output_maps_to_spec(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        ai_data = {
            "title": "Signal in the Snow",
            "subgenre": "Survival Thriller",
            "beat_model": "3-act",
            "theme_statement": "Trust is forged under pressure.",
            "act_summaries": ["Act 1: Setup", "Act 2: Confrontation", "Act 3: Resolution"],
            "midpoint_turn": "The signal reveals a betrayal.",
            "climax_design": "Dr. Lane decodes the signal under whiteout.",
            "twist_budget": 3,
            "characters": [
                {
                    "name": "Dr. Lane",
                    "role": "protagonist",
                    "wants": "Escape",
                    "needs": "Trust",
                    "wound": "Betrayal",
                    "arc": "Isolation to collaboration",
                },
                {
                    "name": "Kai",
                    "role": "ally",
                    "wants": "Answers",
                    "needs": "Purpose",
                    "wound": "Guilt",
                    "arc": "Follower to leader",
                },
            ],
            "setting_overview": "Arctic research station cut off by blizzard",
            "locations": ["Comms room", "Generator bay", "Storm shelter"],
            "chapter_targets": [f"Ch{i}: Target" for i in range(1, 25)],
            "canonical_facts": ["Storm begins day 3", "Signal detected in comms room"],
            "setup_payoff_pairs": ["Signal glitch / decoded message"],
            "unresolved_threads": ["Who sent the signal?"],
            "qa_expectations": ["No POV shifts", "Maintain storm timeline"],
        }

        mock_executor = Mock(spec=AIExecutor)
        mock_executor.run_stage.return_value = _make_inference_record(
            parsed=ai_data,
        )

        builder = SpecBuilder(executor=mock_executor)
        result = builder.build(concept, seed, genre="Thriller", chapter_count=24)

        assert result.ai_used is True
        assert result.spec.story_architecture.theme_statement == "Trust is forged under pressure."
        assert len(result.spec.characters) == 2
        assert result.spec.characters[0].name == "Dr. Lane"
        assert result.spec.story_architecture.twist_budget == 3
        assert result.spec.commercial_positioning.subgenre == "Survival Thriller"

    def test_ai_failure_falls_back(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        mock_executor = Mock(spec=AIExecutor)
        mock_executor.run_stage.return_value = _make_inference_record(
            status=InferenceStatus.inference_failure,
        )

        builder = SpecBuilder(executor=mock_executor)
        result = builder.build(concept, seed, genre="Thriller")

        assert result.ai_used is False
        assert isinstance(result.spec, NovelSpec)
        assert len(result.issues) > 0

    def test_unparseable_output_falls_back(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        mock_executor = Mock(spec=AIExecutor)
        mock_executor.run_stage.return_value = _make_inference_record(
            parsed=None,
            output="This is not JSON",
        )

        builder = SpecBuilder(executor=mock_executor)
        result = builder.build(concept, seed, genre="Thriller")

        assert result.ai_used is False
        assert isinstance(result.spec, NovelSpec)

    def test_partial_ai_output_fills_gaps(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        """AI returns minimal data; builder fills in the rest."""
        ai_data = {
            "title": "Minimal Novel",
            "theme_statement": "Minimal theme.",
        }
        mock_executor = Mock(spec=AIExecutor)
        mock_executor.run_stage.return_value = _make_inference_record(
            parsed=ai_data,
        )

        builder = SpecBuilder(executor=mock_executor)
        result = builder.build(concept, seed, genre="Thriller", chapter_count=12)

        assert result.ai_used is True
        assert result.spec.story_architecture.theme_statement == "Minimal theme."
        # Characters should come from seed fallback
        assert len(result.spec.characters) >= 1
        # Chapter targets should be auto-generated
        assert len(result.spec.chapter_plan.chapter_targets) == 12

    def test_inference_record_captured(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        mock_executor = Mock(spec=AIExecutor)
        record = _make_inference_record(parsed={"title": "Test"})
        mock_executor.run_stage.return_value = record

        builder = SpecBuilder(executor=mock_executor)
        result = builder.build(concept, seed)

        assert result.inference_record is record


# ---------------------------------------------------------------------------
# Style resolution
# ---------------------------------------------------------------------------


class TestStyleResolution:
    """Test the _resolve_style helper."""

    def test_genre_default_style(self) -> None:
        result = SpecBuilder._resolve_style({}, "Thriller")
        assert result["rhythm"] == 0.8  # Thriller has high rhythm
        assert result["content_intensity"] == 0.7

    def test_ai_style_overrides(self) -> None:
        data = {"style_parameters": {"tone": 0.9, "diction": 0.1}}
        result = SpecBuilder._resolve_style(data, "Thriller")
        assert result["tone"] == 0.9
        assert result["diction"] == 0.1
        # Non-overridden keys fall back to genre
        assert result["rhythm"] == 0.8

    def test_invalid_style_values_ignored(self) -> None:
        data = {"style_parameters": {"tone": 5.0, "diction": -1.0}}
        result = SpecBuilder._resolve_style(data, "Thriller")
        # Out-of-range values should be ignored
        assert result["tone"] == 0.5  # Thriller default
        assert result["diction"] == 0.4

    def test_unknown_genre_uses_fallback(self) -> None:
        result = SpecBuilder._resolve_style({}, "Underwater Basketweaving")
        assert result["tone"] == 0.5  # Global fallback


# ---------------------------------------------------------------------------
# Character extraction
# ---------------------------------------------------------------------------


class TestCharacterExtraction:
    """Test the _extract_characters helper."""

    def test_from_ai_output(self, seed: SeedPacket) -> None:
        data = {
            "characters": [
                {
                    "name": "Alpha",
                    "role": "protagonist",
                    "wants": "W",
                    "needs": "N",
                    "wound": "X",
                    "arc": "A",
                },
                {"name": "Beta", "role": "antagonist"},
            ],
        }
        builder = SpecBuilder()
        chars = builder._extract_characters(data, seed)
        assert len(chars) == 2
        assert chars[0].name == "Alpha"
        assert chars[1].role == "antagonist"

    def test_empty_ai_falls_back_to_seed(self, seed: SeedPacket) -> None:
        builder = SpecBuilder()
        chars = builder._extract_characters({}, seed)
        assert len(chars) == 2
        assert chars[0].name == "Dr. Lane"

    def test_no_characters_anywhere(self) -> None:
        empty_seed = SeedPacket(
            metadata=_metadata("PKT", "seed_packet"),
            title="Empty",
            premise="Nothing",
            content_summary="",
            themes=[],
            characters=[],
            setting="Nowhere",
            source_notes="",
            extraction_notes="",
        )
        builder = SpecBuilder()
        chars = builder._extract_characters({}, empty_seed)
        assert len(chars) == 1
        assert chars[0].name == "Protagonist"
        assert chars[0].role == "protagonist"


# ---------------------------------------------------------------------------
# Golden Path integration
# ---------------------------------------------------------------------------


class TestGoldenPathIntegration:
    """Verify the golden path respects use_ai_spec_builder flag."""

    def test_golden_path_default_uses_procedural(self) -> None:
        inp = GoldenPathInput(seed_idea="A cartographer who draws maps of the future")
        runner = GoldenPathRunner()
        result = runner.run(inp)
        # Should succeed with procedural generation
        spec_stage = next(s for s in result.stages if s.stage == "spec_generation")
        assert spec_stage.status.value == "success"
        assert "procedural" in spec_stage.summary
        # Verify key spec fields are populated
        assert result.spec_locked is True
        assert result.spec_id is not None

    def test_golden_path_ai_spec_builder(self) -> None:
        inp = GoldenPathInput(
            seed_idea="A cartographer who draws maps of the future",
            use_ai_spec_builder=True,
        )
        runner = GoldenPathRunner()
        result = runner.run(inp)
        # Should succeed (falls back to procedural within AI builder)
        spec_stage = next(s for s in result.stages if s.stage == "spec_generation")
        assert spec_stage.status.value == "success"


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------


class TestEdgeCases:
    """Edge-case and boundary testing."""

    def test_minimum_chapters(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, chapter_count=3)
        assert result.spec.chapter_plan.chapter_count == 3
        assert len(result.spec.chapter_plan.chapter_targets) == 3

    def test_large_chapter_count(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, chapter_count=50)
        assert len(result.spec.chapter_plan.chapter_targets) == 50

    def test_custom_palette_id(
        self,
        builder: SpecBuilder,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        result = builder.build(concept, seed, style_palette_id="CUSTOM-001")
        assert result.spec.style_controls.palette_id == "CUSTOM-001"

    def test_run_id_passed_through(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        mock_executor = Mock(spec=AIExecutor)
        mock_executor.run_stage.return_value = _make_inference_record(
            status=InferenceStatus.no_provider,
        )

        builder = SpecBuilder(executor=mock_executor)
        builder.build(concept, seed, run_id="RUN-TEST-001")

        call_kwargs = mock_executor.run_stage.call_args
        assert call_kwargs.kwargs["run_id"] == "RUN-TEST-001"

    def test_ai_chapter_target_mismatch_corrected(
        self,
        concept: ConceptPacket,
        seed: SeedPacket,
    ) -> None:
        """If AI returns wrong number of chapter_targets, builder fixes it."""
        ai_data = {
            "title": "Mismatch Novel",
            "chapter_targets": ["Ch1: Hook", "Ch2: Setup"],  # Only 2, but we want 12
        }
        mock_executor = Mock(spec=AIExecutor)
        mock_executor.run_stage.return_value = _make_inference_record(
            parsed=ai_data,
        )

        builder = SpecBuilder(executor=mock_executor)
        result = builder.build(concept, seed, chapter_count=12)

        assert result.ai_used is True
        assert len(result.spec.chapter_plan.chapter_targets) == 12
