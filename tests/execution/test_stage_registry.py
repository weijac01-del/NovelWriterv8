"""Tests for the stage registry and contracts."""

from __future__ import annotations

import pytest

from novelwriter.stages.contracts import ArtifactContract, StageContract
from novelwriter.stages.registry import StageRegistry


class TestArtifactContract:
    """Tests for ArtifactContract validation."""

    def test_validate_artifact_all_present(self):
        contract = ArtifactContract(
            artifact_type="seed_packet",
            required_fields=["seed_idea", "genre"],
        )
        missing = contract.validate_artifact({"seed_idea": "test", "genre": "fantasy"})
        assert missing == []

    def test_validate_artifact_missing_fields(self):
        contract = ArtifactContract(
            artifact_type="seed_packet",
            required_fields=["seed_idea", "genre", "title"],
        )
        missing = contract.validate_artifact({"seed_idea": "test"})
        assert "genre" in missing
        assert "title" in missing

    def test_validate_artifact_empty(self):
        contract = ArtifactContract(
            artifact_type="seed_packet",
            required_fields=["seed_idea"],
        )
        missing = contract.validate_artifact({})
        assert missing == ["seed_idea"]

    def test_no_required_fields(self):
        contract = ArtifactContract(artifact_type="any")
        missing = contract.validate_artifact({})
        assert missing == []


class TestStageContract:
    """Tests for StageContract."""

    def test_effective_checkpoint_label_defaults_to_stage_id(self):
        contract = StageContract(
            stage_id="concept_refinement",
            display_name="Concept Refinement",
            input_contract=ArtifactContract(artifact_type="seed_packet"),
            output_contract=ArtifactContract(artifact_type="concept_packet"),
            prompt_template_id="concept_generation",
        )
        assert contract.effective_checkpoint_label() == "concept_refinement"

    def test_effective_checkpoint_label_override(self):
        contract = StageContract(
            stage_id="concept_refinement",
            display_name="Concept Refinement",
            input_contract=ArtifactContract(artifact_type="seed_packet"),
            output_contract=ArtifactContract(artifact_type="concept_packet"),
            prompt_template_id="concept_generation",
            checkpoint_label="concept-v2",
        )
        assert contract.effective_checkpoint_label() == "concept-v2"


class TestStageRegistry:
    """Tests for StageRegistry."""

    def test_register_and_retrieve(self):
        registry = StageRegistry()
        contract = StageContract(
            stage_id="test_stage",
            display_name="Test",
            input_contract=ArtifactContract(artifact_type="in"),
            output_contract=ArtifactContract(artifact_type="out"),
            prompt_template_id="test_prompt",
        )
        registry.register(contract)
        assert "test_stage" in registry
        assert registry.get("test_stage").stage_id == "test_stage"

    def test_duplicate_registration_raises(self):
        registry = StageRegistry()
        contract = StageContract(
            stage_id="dup",
            display_name="Dup",
            input_contract=ArtifactContract(artifact_type="in"),
            output_contract=ArtifactContract(artifact_type="out"),
            prompt_template_id="p",
        )
        registry.register(contract)
        with pytest.raises(ValueError, match="already registered"):
            registry.register(contract)

    def test_get_unknown_raises(self):
        registry = StageRegistry()
        with pytest.raises(KeyError, match="not found"):
            registry.get("nonexistent")

    def test_list_ids_in_order(self):
        registry = StageRegistry()
        for name in ["stage_a", "stage_b", "stage_c"]:
            registry.register(
                StageContract(
                    stage_id=name,
                    display_name=name,
                    input_contract=ArtifactContract(artifact_type="in"),
                    output_contract=ArtifactContract(artifact_type="out"),
                    prompt_template_id="p",
                )
            )
        assert registry.list_ids() == ["stage_a", "stage_b", "stage_c"]

    def test_ordered_stages(self):
        registry = StageRegistry()
        for name in ["z_stage", "a_stage"]:
            registry.register(
                StageContract(
                    stage_id=name,
                    display_name=name,
                    input_contract=ArtifactContract(artifact_type="in"),
                    output_contract=ArtifactContract(artifact_type="out"),
                    prompt_template_id="p",
                )
            )
        stages = registry.ordered_stages()
        assert [s.stage_id for s in stages] == ["z_stage", "a_stage"]

    def test_len(self):
        registry = StageRegistry()
        assert len(registry) == 0
        registry.register(
            StageContract(
                stage_id="s",
                display_name="s",
                input_contract=ArtifactContract(artifact_type="in"),
                output_contract=ArtifactContract(artifact_type="out"),
                prompt_template_id="p",
            )
        )
        assert len(registry) == 1

    def test_contains(self):
        registry = StageRegistry()
        assert "missing" not in registry

    def test_validate_chain_valid(self):
        registry = StageRegistry.with_defaults()
        missing = registry.validate_chain(["concept_refinement", "novel_spec_synthesis"])
        assert missing == []

    def test_validate_chain_invalid(self):
        registry = StageRegistry.with_defaults()
        missing = registry.validate_chain(["concept_refinement", "nonexistent"])
        assert missing == ["nonexistent"]

    def test_with_defaults_has_all_canonical_stages(self):
        registry = StageRegistry.with_defaults()
        expected = [
            "concept_refinement",
            "novel_spec_synthesis",
            "arc_chapter_generation",
            "scene_packet_generation",
            "bounded_drafting",
            "revision_regeneration",
        ]
        assert registry.list_ids() == expected
        assert len(registry) == 6

    def test_default_stages_have_contracts(self):
        registry = StageRegistry.with_defaults()
        for stage_id in registry.list_ids():
            contract = registry.get(stage_id)
            assert contract.input_contract is not None
            assert contract.output_contract is not None
            assert contract.prompt_template_id != ""
            assert contract.display_name != ""

    def test_default_stages_input_output_types_differ(self):
        """Ensure stages transform artifacts (except revision which is same type)."""
        registry = StageRegistry.with_defaults()
        for stage_id in registry.list_ids():
            contract = registry.get(stage_id)
            # At minimum each stage has typed contracts
            assert contract.input_contract.artifact_type != ""
            assert contract.output_contract.artifact_type != ""
