"""V2 prompt-generation engine.

Assembles a complete Markdown prompt from the shared skeleton,
document-specific template, Blueprint context, and prompt-law blocks.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from novelwriter.imports.v2.context_assembly import (
    NormalizedBlueprint,
    assemble_context,
)
from novelwriter.imports.v2.prompt_download import (
    generate_prompt_filename,
    render_prompt,
)
from novelwriter.imports.v2.types import PlanningDocumentKind


def _format_context_block(context: dict[str, Any]) -> str:
    """Format assembled context into a Markdown-readable block."""
    lines: list[str] = []

    if context.get("project_summary"):
        lines.append(f"**Project Summary:** {context['project_summary']}")
        lines.append("")

    if context.get("source_mode"):
        lines.append(f"**Blueprint Source Mode:** {context['source_mode']}")
        lines.append("")

    for label, section_key in [
        ("Primary Blueprint Sections", "primary_sections"),
        ("Secondary Blueprint Sections", "secondary_sections"),
    ]:
        sections = context.get(section_key, {})
        if sections:
            lines.append(f"### {label}")
            lines.append("")
            for section_name, section_content in sections.items():
                lines.append(f"#### {section_name}")
                lines.append("")
                if isinstance(section_content, dict):
                    lines.append("```json")
                    lines.append(json.dumps(section_content, indent=2, default=str))
                    lines.append("```")
                else:
                    lines.append(str(section_content))
                lines.append("")

    context_warnings = context.get("warnings", [])
    if context_warnings:
        lines.append("### Context Warnings")
        lines.append("")
        for warning in context_warnings:
            lines.append(f"- ⚠️ {warning}")
        lines.append("")

    return "\n".join(lines)


def generate_prompt(
    kind: PlanningDocumentKind,
    target_identity: str,
    blueprint: NormalizedBlueprint,
    current_doc_context: str = "",
    extra_context: str = "",
) -> str:
    """Generate a complete Markdown prompt for the given document kind.

    Parameters
    ----------
    kind:
        Planning-document family.
    target_identity:
        Human-readable identity of the selected target document.
    blueprint:
        Normalized Blueprint for the current project.
    current_doc_context:
        Current saved state of the selected document (Markdown block).
    extra_context:
        Optional user-supplied supplementary context.
    """
    context_data = assemble_context(blueprint, kind.value)
    blueprint_block = _format_context_block(context_data)

    template_vars = {
        "target_identity": target_identity,
        "blueprint_context": blueprint_block,
        "current_doc_context": current_doc_context or "_No current document content._",
        "extra_context": extra_context,
        "output_contract": f"Return contract version: `v2.planning_import.v1`, kind: `{kind.value}`",
    }

    return render_prompt(kind, template_vars)


def generate_prompt_for_download(
    kind: PlanningDocumentKind,
    target_label: str,
    target_identity: str,
    blueprint: NormalizedBlueprint,
    current_doc_context: str = "",
    extra_context: str = "",
) -> tuple[str, str]:
    """Generate prompt content and filename for download.

    Returns ``(markdown_content, filename)``.
    """
    content = generate_prompt(
        kind=kind,
        target_identity=target_identity,
        blueprint=blueprint,
        current_doc_context=current_doc_context,
        extra_context=extra_context,
    )
    filename = generate_prompt_filename(kind, target_label)
    return content, filename
