"""Tests for artifact-aware prompt assembly."""

from __future__ import annotations

from novelwriter.stages.contracts import ArtifactContract, StageContract
from novelwriter.stages.prompts import PromptAssembler, PromptPayload


def _concept_contract() -> StageContract:
    return StageContract(
        stage_id="concept_refinement",
        display_name="Concept Refinement",
        description="Refine seed ideas into structured concepts.",
        input_contract=ArtifactContract(
            artifact_type="seed_packet",
            required_fields=["seed_idea", "genre"],
        ),
        output_contract=ArtifactContract(
            artifact_type="concept_packet",
            required_fields=["title", "logline", "themes"],
        ),
        prompt_template_id="concept_generation",
    )


class TestPromptPayload:
    """Tests for PromptPayload as a first-class structured object."""

    def test_payload_has_all_fields(self):
        payload = PromptPayload(
            stage_id="concept_refinement",
            prompt_template_id="concept_generation",
            system_message="System msg.",
            user_message="User msg.",
            source_artifact_ids=["SEED-001"],
            variables={"seed_idea": "test"},
        )
        assert payload.stage_id == "concept_refinement"
        assert payload.prompt_template_id == "concept_generation"
        assert "SEED-001" in payload.source_artifact_ids
        assert payload.variables["seed_idea"] == "test"

    def test_payload_serialisable(self):
        payload = PromptPayload(
            stage_id="test",
            prompt_template_id="p",
            system_message="s",
            user_message="u",
        )
        d = payload.model_dump()
        assert d["stage_id"] == "test"


class TestPromptAssembler:
    """Tests for PromptAssembler."""

    def test_assemble_basic(self):
        assembler = PromptAssembler()
        contract = _concept_contract()

        artifacts = {
            "SEED-001": {
                "seed_idea": "A cartographer discovers roads that move.",
                "genre": "Fantasy",
            }
        }

        payload = assembler.assemble(contract=contract, artifacts=artifacts)
        assert isinstance(payload, PromptPayload)
        assert payload.stage_id == "concept_refinement"
        assert payload.prompt_template_id == "concept_generation"
        assert "SEED-001" in payload.source_artifact_ids
        assert "seed_idea" in payload.variables
        assert "genre" in payload.variables

    def test_system_message_includes_stage_context(self):
        assembler = PromptAssembler()
        contract = _concept_contract()
        payload = assembler.assemble(
            contract=contract,
            artifacts={"S1": {"seed_idea": "test", "genre": "sci-fi"}},
        )
        assert "Concept Refinement" in payload.system_message
        assert "title" in payload.system_message  # output field
        assert "logline" in payload.system_message

    def test_user_message_includes_artifact_data(self):
        assembler = PromptAssembler()
        contract = _concept_contract()
        payload = assembler.assemble(
            contract=contract,
            artifacts={"S1": {"seed_idea": "Night roads", "genre": "Fantasy"}},
        )
        assert "Night roads" in payload.user_message
        assert "Fantasy" in payload.user_message

    def test_extra_variables_merged(self):
        assembler = PromptAssembler()
        contract = _concept_contract()
        payload = assembler.assemble(
            contract=contract,
            artifacts={"S1": {"seed_idea": "test", "genre": "Fantasy"}},
            extra_variables={"tone": "dark"},
        )
        assert payload.variables["tone"] == "dark"
        assert "dark" in payload.user_message

    def test_multiple_artifacts_merged(self):
        assembler = PromptAssembler()
        contract = _concept_contract()
        payload = assembler.assemble(
            contract=contract,
            artifacts={
                "S1": {"seed_idea": "test"},
                "S2": {"genre": "Fantasy", "notes": "extra"},
            },
        )
        assert "S1" in payload.source_artifact_ids
        assert "S2" in payload.source_artifact_ids
        assert payload.variables["seed_idea"] == "test"
        assert payload.variables["genre"] == "Fantasy"

    def test_long_values_truncated_in_user_message(self):
        assembler = PromptAssembler()
        contract = _concept_contract()
        long_text = "x" * 3000
        payload = assembler.assemble(
            contract=contract,
            artifacts={"S1": {"seed_idea": long_text, "genre": "Fantasy"}},
        )
        # User message should not contain the full 3000 chars
        assert len(payload.user_message) < 3000
        assert "..." in payload.user_message

    def test_non_string_values_converted(self):
        assembler = PromptAssembler()
        contract = _concept_contract()
        payload = assembler.assemble(
            contract=contract,
            artifacts={"S1": {"seed_idea": "test", "genre": "Fantasy", "count": 42}},
        )
        assert payload.variables["count"] == "42"
