"""Artifact-aware prompt assembly for the execution layer.

Prompts are built from explicit artifacts, not hidden implicit context.
Every prompt payload is a first-class structured object that can be
inspected, logged, and versioned.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from novelwriter.stages.contracts import StageContract


class PromptPayload(BaseModel):
    """First-class structured prompt object.

    Contains the fully resolved system and user messages along with
    traceability metadata showing exactly which artifacts contributed.
    """

    model_config = ConfigDict(extra="forbid")

    stage_id: str = Field(description="Stage this prompt was built for.")
    prompt_template_id: str = Field(description="Template used to build this prompt.")
    system_message: str = Field(description="Rendered system message.")
    user_message: str = Field(description="Rendered user message.")
    source_artifact_ids: list[str] = Field(
        default_factory=list,
        description="IDs of artifacts that contributed to this prompt.",
    )
    variables: dict[str, str] = Field(
        default_factory=dict,
        description="Variable bindings used in template rendering.",
    )


class PromptAssembler:
    """Builds prompt payloads from artifacts and stage contracts.

    The assembler enforces variable-first framing: every value in the
    prompt comes from an explicit artifact or variable binding, never
    from hidden state.
    """

    # System message template — provides stage context to the model
    _SYSTEM_TEMPLATE = (
        "You are an expert novel-writing assistant operating in the "
        "'{stage_name}' stage of a controlled fiction production pipeline.\n\n"
        "Stage description: {stage_description}\n\n"
        "Your output must conform to the required output shape: "
        "{output_fields}.\n\n"
        "Produce only the requested artifact. Do not include commentary."
    )

    def assemble(
        self,
        *,
        contract: StageContract,
        artifacts: dict[str, dict[str, Any]],
        extra_variables: dict[str, str] | None = None,
    ) -> PromptPayload:
        """Build a PromptPayload from explicit artifacts.

        Parameters
        ----------
        contract:
            The stage contract defining input/output shapes.
        artifacts:
            Dict mapping artifact IDs to their content dicts.
            Each dict is flattened into the template variables.
        extra_variables:
            Additional key-value pairs to inject into the prompt.
        """
        variables: dict[str, str] = {}
        source_ids: list[str] = []

        # Flatten artifacts into variables
        for artifact_id, content in artifacts.items():
            source_ids.append(artifact_id)
            for key, value in content.items():
                var_key = f"{key}"
                variables[var_key] = str(value) if not isinstance(value, str) else value

        # Merge extra variables
        if extra_variables:
            variables.update(extra_variables)

        # Build system message
        system_msg = self._SYSTEM_TEMPLATE.format(
            stage_name=contract.display_name,
            stage_description=contract.description or contract.display_name,
            output_fields=", ".join(contract.output_contract.required_fields),
        )

        # Build user message from variables
        user_parts: list[str] = []
        for key, value in variables.items():
            # Truncate very long values for prompt efficiency
            display_val = value if len(value) <= 2000 else value[:2000] + "..."
            user_parts.append(f"## {key}\n{display_val}")
        user_msg = "\n\n".join(user_parts)

        return PromptPayload(
            stage_id=contract.stage_id,
            prompt_template_id=contract.prompt_template_id,
            system_message=system_msg,
            user_message=user_msg,
            source_artifact_ids=source_ids,
            variables=variables,
        )
