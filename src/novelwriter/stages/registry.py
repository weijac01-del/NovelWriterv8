"""Stage registry — manages registered execution stages and their contracts.

The registry enforces that every stage has explicit input/output contracts
and provides lookup, ordering, and validation utilities.
"""

from __future__ import annotations

from novelwriter.stages.contracts import ArtifactContract, StageContract


def _default_stages() -> list[StageContract]:
    """Return the canonical ordered list of execution stages."""
    return [
        StageContract(
            stage_id="concept_refinement",
            display_name="Concept Refinement",
            description="Refine raw seed ideas into structured concept packets.",
            input_contract=ArtifactContract(
                artifact_type="seed_packet",
                required_fields=["seed_idea", "genre"],
                description="Raw seed idea with genre hint.",
            ),
            output_contract=ArtifactContract(
                artifact_type="concept_packet",
                required_fields=["title", "logline", "themes"],
                description="Structured concept with title, logline, themes.",
            ),
            prompt_template_id="concept_generation",
        ),
        StageContract(
            stage_id="novel_spec_synthesis",
            display_name="Novel Spec Synthesis",
            description="Synthesize a locked novel specification from a concept.",
            input_contract=ArtifactContract(
                artifact_type="concept_packet",
                required_fields=["title", "logline", "themes"],
                description="Refined concept packet.",
            ),
            output_contract=ArtifactContract(
                artifact_type="novel_spec",
                required_fields=["title", "genre", "chapter_count", "characters"],
                description="Full novel specification.",
            ),
            prompt_template_id="spec_generation",
        ),
        StageContract(
            stage_id="arc_chapter_generation",
            display_name="Arc / Chapter Packet Generation",
            description="Generate arc structure and chapter outlines from a spec.",
            input_contract=ArtifactContract(
                artifact_type="novel_spec",
                required_fields=["title", "genre", "chapter_count"],
                description="Locked novel specification.",
            ),
            output_contract=ArtifactContract(
                artifact_type="chapter_packet",
                required_fields=["chapters", "arc_summary"],
                description="Chapter-level planning packet.",
            ),
            prompt_template_id="planning",
        ),
        StageContract(
            stage_id="scene_packet_generation",
            display_name="Scene Packet Generation",
            description="Break chapters into scene-level packets.",
            input_contract=ArtifactContract(
                artifact_type="chapter_packet",
                required_fields=["chapters"],
                description="Chapter outlines.",
            ),
            output_contract=ArtifactContract(
                artifact_type="scene_packet",
                required_fields=["scenes"],
                description="Scene-level breakdown.",
            ),
            prompt_template_id="scene_generation",
        ),
        StageContract(
            stage_id="bounded_drafting",
            display_name="Bounded Drafting",
            description="Draft prose bounded to a specific scene or chapter.",
            input_contract=ArtifactContract(
                artifact_type="scene_packet",
                required_fields=["scenes"],
                description="Scene-level packet to draft from.",
            ),
            output_contract=ArtifactContract(
                artifact_type="draft_segment",
                required_fields=["text", "word_count"],
                description="Bounded draft output.",
            ),
            prompt_template_id="drafting",
        ),
        StageContract(
            stage_id="revision_regeneration",
            display_name="Revision / Regeneration",
            description="Revise or regenerate a bounded artifact segment.",
            input_contract=ArtifactContract(
                artifact_type="draft_segment",
                required_fields=["text"],
                description="Draft segment to revise.",
            ),
            output_contract=ArtifactContract(
                artifact_type="draft_segment",
                required_fields=["text", "word_count"],
                description="Revised draft segment.",
            ),
            prompt_template_id="revision",
        ),
    ]


class StageRegistry:
    """Central registry of execution stages.

    Provides ordered lookup, contract validation, and ensures every
    stage is explicit and inspectable.
    """

    def __init__(self) -> None:
        self._stages: dict[str, StageContract] = {}
        self._order: list[str] = []

    # ------------------------------------------------------------------
    # Construction helpers
    # ------------------------------------------------------------------

    @classmethod
    def with_defaults(cls) -> StageRegistry:
        """Create a registry pre-populated with canonical stages."""
        registry = cls()
        for stage in _default_stages():
            registry.register(stage)
        return registry

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register(self, contract: StageContract) -> None:
        """Register a stage contract. Raises on duplicate IDs."""
        if contract.stage_id in self._stages:
            raise ValueError(f"Stage '{contract.stage_id}' is already registered.")
        self._stages[contract.stage_id] = contract
        self._order.append(contract.stage_id)

    # ------------------------------------------------------------------
    # Lookup
    # ------------------------------------------------------------------

    def get(self, stage_id: str) -> StageContract:
        """Retrieve a stage contract by ID."""
        if stage_id not in self._stages:
            raise KeyError(
                f"Stage '{stage_id}' not found. Registered: {self.list_ids()}"
            )
        return self._stages[stage_id]

    def list_ids(self) -> list[str]:
        """Return stage IDs in registration order."""
        return list(self._order)

    def ordered_stages(self) -> list[StageContract]:
        """Return all stages in registration order."""
        return [self._stages[sid] for sid in self._order]

    def __len__(self) -> int:
        return len(self._stages)

    def __contains__(self, stage_id: str) -> bool:
        return stage_id in self._stages

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def validate_chain(self, stage_ids: list[str]) -> list[str]:
        """Validate that a chain of stage IDs exists in the registry.

        Returns list of any missing stage IDs.
        """
        return [sid for sid in stage_ids if sid not in self._stages]
