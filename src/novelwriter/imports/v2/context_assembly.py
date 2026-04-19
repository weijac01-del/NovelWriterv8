"""Blueprint context-assembly engine for V2 prompt generation.

Reads canonical Blueprint section data, normalizes it into a compressed
internal representation, applies global exclusions and document-specific
context profiles, and emits warnings for partial or fallback states.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from novelwriter.imports.v2.context_profiles import get_context_profile

# ---------------------------------------------------------------------------
# Section constants
# ---------------------------------------------------------------------------

BLUEPRINT_SECTIONS: list[str] = [
    "Premise & Positioning",
    "Story Structure",
    "Cast",
    "World & Continuity",
    "Chapter Spine",
    "Style & Editorial Intent",
    "Revision Guardrails",
]

# Keys that must never leak into prompt context
_GLOBAL_EXCLUSION_KEYS: frozenset[str] = frozenset(
    {
        "artifact_id",
        "artifact_ids",
        "id",
        "_id",
        "spec_id",
        "spec_revision_id",
        "governance",
        "governance_state",
        "review_state",
        "route_name",
        "route_names",
        "lock_status",
        "approval_status",
        "queue_state",
        "checkpoint_id",
        "state_history",
        "release_ready",
        "release_blockers",
        "release_clearance",
        "regeneration_budget",
        "regeneration_used",
        "blocking_reasons",
        "trace_metadata",
        "runtime_controls_snapshot",
        "compiled_governing_snapshot",
        "mode_metadata",
        "_classification",
        "revision_lane_summary",
        "revision_tasks",
        "qa_gate_results",
        "continuity_proposals",
        "manuscript_revision_ids",
        "manuscript_html",
        "dependencies",
    }
)

# Per-section compression exclusions
_SECTION_EXCLUSIONS: dict[str, frozenset[str]] = {
    "Premise & Positioning": frozenset(
        {
            "trope_bundle",
            "trope_bundles",
            "comps",
            "comparables",
            "series_strategy",
            "series_arc",
        }
    ),
    "Story Structure": frozenset(
        {
            "twist_budget",
            "twist_budgets",
        }
    ),
    "Cast": frozenset(
        {
            "character_id",
            "character_ids",
            "full_biography",
            "biography_detail",
        }
    ),
    "World & Continuity": frozenset(
        {
            "enforcement_notes",
            "verbose_enforcement",
        }
    ),
    "Chapter Spine": frozenset(),
    "Style & Editorial Intent": frozenset(),
    "Revision Guardrails": frozenset(),
}


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class CompressedSection(BaseModel):
    """One Blueprint section after compression and exclusion filtering."""

    name: str
    status: str = "not-started"
    content: dict[str, Any] = Field(default_factory=dict)


class NormalizedBlueprint(BaseModel):
    """Internal normalized Blueprint representation for prompt context."""

    project_summary: str = ""
    source_mode: Literal["canonical", "mixed", "fallback"] = "canonical"
    missing_sections: list[str] = Field(default_factory=list)
    section_status: dict[str, str] = Field(default_factory=dict)
    sections: dict[str, CompressedSection] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _strip_excluded_keys(data: dict[str, Any], exclusions: frozenset[str]) -> dict[str, Any]:
    """Recursively strip excluded keys from a dictionary."""
    result: dict[str, Any] = {}
    all_excluded = _GLOBAL_EXCLUSION_KEYS | exclusions
    for key, value in data.items():
        if key in all_excluded:
            continue
        if isinstance(value, dict):
            value = _strip_excluded_keys(value, exclusions)
        elif isinstance(value, list):
            value = [
                _strip_excluded_keys(item, exclusions) if isinstance(item, dict) else item
                for item in value
            ]
        result[key] = value
    return result


def _extract_project_summary(spec_data: dict[str, Any]) -> str:
    """Extract a project summary from spec data."""
    for key in ("project_summary", "summary", "logline", "premise"):
        val = spec_data.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    title = spec_data.get("title", "")
    if isinstance(title, str) and title.strip():
        return title.strip()
    return ""


# ---------------------------------------------------------------------------
# Core assembly
# ---------------------------------------------------------------------------


def normalize_blueprint(
    spec_data: dict[str, Any],
    section_data: dict[str, dict[str, Any]] | None = None,
    section_statuses: dict[str, str] | None = None,
) -> NormalizedBlueprint:
    """Build a NormalizedBlueprint from raw spec and section data.

    Parameters
    ----------
    spec_data:
        Top-level novel spec / project data.
    section_data:
        Mapping of section name → section content dict.  ``None`` sections
        are treated as missing.
    section_statuses:
        Mapping of section name → status string (not-started / in-progress /
        complete).  Defaults to not-started for missing sections.
    """
    if section_data is None:
        section_data = {}
    if section_statuses is None:
        section_statuses = {}

    warnings: list[str] = []
    missing: list[str] = []
    sections: dict[str, CompressedSection] = {}
    status_map: dict[str, str] = {}

    for section_name in BLUEPRINT_SECTIONS:
        raw = section_data.get(section_name)
        status = section_statuses.get(section_name, "not-started")
        status_map[section_name] = status

        if raw is None or (isinstance(raw, dict) and len(raw) == 0):
            missing.append(section_name)
            continue

        # Apply compression exclusions
        exclusions = _SECTION_EXCLUSIONS.get(section_name, frozenset())
        compressed = _strip_excluded_keys(raw, exclusions)

        sections[section_name] = CompressedSection(
            name=section_name,
            status=status,
            content=compressed,
        )

    # Determine source mode
    if len(missing) == len(BLUEPRINT_SECTIONS):
        source_mode: Literal["canonical", "mixed", "fallback"] = "fallback"
        warnings.append(
            "No canonical Blueprint data is available. "
            "Context is derived from fallback sources only."
        )
    elif len(missing) > 0:
        source_mode = "mixed"
        warnings.append(
            f"Blueprint is partial. Missing sections: {', '.join(missing)}. "
            "Context for missing sections is omitted."
        )
    else:
        source_mode = "canonical"

    return NormalizedBlueprint(
        project_summary=_extract_project_summary(spec_data),
        source_mode=source_mode,
        missing_sections=missing,
        section_status=status_map,
        sections=sections,
        warnings=warnings,
    )


def assemble_context(
    blueprint: NormalizedBlueprint,
    kind: str,
) -> dict[str, Any]:
    """Assemble filtered Blueprint context for a given document kind.

    Returns a dict with ``primary_sections``, ``secondary_sections``,
    ``project_summary``, ``source_mode``, and ``warnings``.
    """
    profile = get_context_profile(kind)

    primary: dict[str, Any] = {}
    for section_name in profile.primary_sections:
        section = blueprint.sections.get(section_name)
        if section is not None:
            primary[section_name] = section.content

    secondary: dict[str, Any] = {}
    for section_name in profile.secondary_sections:
        section = blueprint.sections.get(section_name)
        if section is not None:
            secondary[section_name] = section.content

    return {
        "project_summary": blueprint.project_summary,
        "source_mode": blueprint.source_mode,
        "primary_sections": primary,
        "secondary_sections": secondary,
        "warnings": list(blueprint.warnings),
    }
