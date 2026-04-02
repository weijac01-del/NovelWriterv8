"""Child-document extraction, migration, and compatibility utilities.

This module implements the document-boundary migration that transforms the
oversized Blueprint from an inline mega-container into a true aggregate-shell
governing root with first-class child documents.
"""

from __future__ import annotations

import secrets
from datetime import date
from typing import Any

from novelwriter.models import (
    ArtifactStatus,
    BaseMetadata,
    ChapterOutlineDocument,
    CharacterDocument,
    ChildDocumentSummary,
    DocumentDependency,
    LinkedDocumentRef,
    MarketPositioningDocument,
    NovelSpec,
    Provenance,
    ProvenanceRights,
    ProvenanceSource,
    RevisionPlanDocument,
    StoryStructureDocument,
    WorldSettingDocument,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CHILD_DOCUMENT_TYPES = (
    "market_positioning",
    "story_structure",
    "character_document",
    "world_setting",
    "chapter_outline_document",
    "revision_plan",
)

# Governed documents that are intentionally NOT Blueprint child documents.
# These documents have authoritative schema/model presence, but they are
# not extracted directly from ``novel_spec`` during child-document migration.
GOVERNED_NON_CHILD_DOCUMENT_TYPES = (
    "revision_pass_brief",
)

# Mapping from child doc type to the NovelSpec inline field(s) it replaces
FIELD_OWNERSHIP_MAP: dict[str, list[str]] = {
    "market_positioning": ["commercial_positioning"],
    "story_structure": ["story_architecture"],
    "character_document": ["characters", "relationships"],
    "world_setting": ["setting_plan", "world_rules"],
    "chapter_outline_document": ["chapter_plan"],
    "revision_plan": ["revision_posture"],
}

# ---------------------------------------------------------------------------
# ID helpers
# ---------------------------------------------------------------------------


def _generate_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(3).upper()}"


def _make_metadata(doc_type: str, parent_id: str, summary: str = "") -> BaseMetadata:
    today = date.today()
    prefix = doc_type.upper().replace("_", "-")[:8].rstrip("-")
    return BaseMetadata(
        id=_generate_id(prefix),
        type=doc_type,
        status=ArtifactStatus.active,
        version="v1.0",
        created=today,
        updated=today,
        depends_on=[parent_id],
        tags=[doc_type.replace("_", "-")],
        provenance=Provenance(source=ProvenanceSource.generated, rights=ProvenanceRights.owned),
        summary=summary or f"Extracted {doc_type} from Blueprint {parent_id}.",
    )


def _make_child_dependency(parent_id: str) -> DocumentDependency:
    return DocumentDependency(
        document_id=parent_id,
        document_type="novel_spec",
        relation="derives_from",
        impact_level="material",
        freshness_state="fresh",
        reconcile_state="not_required",
        summary="Derived from the governing Blueprint.",
    )


# ---------------------------------------------------------------------------
# Extraction
# ---------------------------------------------------------------------------


def extract_child_documents(spec: NovelSpec) -> dict[str, Any]:
    """Extract inline substantive content from a legacy Blueprint into child documents.

    Returns a dict mapping child document type to the extracted child document
    instance.  Only extracts fields that are present (not ``None``) in the
    Blueprint.
    """
    parent_id = spec.metadata.id
    children: dict[str, Any] = {}

    if spec.commercial_positioning is not None:
        cp = spec.commercial_positioning
        children["market_positioning"] = MarketPositioningDocument(
            metadata=_make_metadata(
                "market_positioning", parent_id, f"Market positioning for {parent_id}."
            ),
            parent_blueprint_id=parent_id,
            dependencies=[_make_child_dependency(parent_id)],
            genre=cp.genre,
            subgenre=cp.subgenre,
            audience_segment=cp.audience_segment,
            promise_statement=cp.promise_statement,
            trope_bundle=cp.trope_bundle,
            comps_shape=cp.comps_shape,
            series_strategy=cp.series_strategy,
        )

    if spec.story_architecture is not None:
        sa = spec.story_architecture
        children["story_structure"] = StoryStructureDocument(
            metadata=_make_metadata(
                "story_structure", parent_id, f"Story structure for {parent_id}."
            ),
            parent_blueprint_id=parent_id,
            dependencies=[_make_child_dependency(parent_id)],
            beat_model=sa.beat_model,
            framework_id=sa.framework_id,
            framework_notes=sa.framework_notes,
            act_summaries=sa.act_summaries,
            midpoint_turn=sa.midpoint_turn,
            climax_design=sa.climax_design,
            theme_statement=sa.theme_statement,
            twist_budget=sa.twist_budget,
        )

    if spec.characters is not None:
        children["character_document"] = CharacterDocument(
            metadata=_make_metadata(
                "character_document", parent_id, f"Character document for {parent_id}."
            ),
            parent_blueprint_id=parent_id,
            dependencies=[_make_child_dependency(parent_id)],
            characters=spec.characters,
            relationships=spec.relationships or [],
        )

    if spec.setting_plan is not None:
        sp = spec.setting_plan
        children["world_setting"] = WorldSettingDocument(
            metadata=_make_metadata(
                "world_setting", parent_id, f"World & setting for {parent_id}."
            ),
            parent_blueprint_id=parent_id,
            dependencies=[_make_child_dependency(parent_id)],
            setting_overview=sp.setting_overview,
            rules=sp.rules,
            locations=sp.locations,
            world_rules=spec.world_rules or [],
        )

    if spec.chapter_plan is not None:
        cp2 = spec.chapter_plan
        children["chapter_outline_document"] = ChapterOutlineDocument(
            metadata=_make_metadata(
                "chapter_outline_document", parent_id, f"Chapter outline for {parent_id}."
            ),
            parent_blueprint_id=parent_id,
            dependencies=[_make_child_dependency(parent_id)],
            chapter_count=cp2.chapter_count,
            target_word_count=cp2.target_word_count,
            chapter_targets=cp2.chapter_targets,
            pov_plan=cp2.pov_plan,
            cliffhanger_cadence=cp2.cliffhanger_cadence,
        )

    if spec.revision_posture is not None:
        rp = spec.revision_posture
        children["revision_plan"] = RevisionPlanDocument(
            metadata=_make_metadata("revision_plan", parent_id, f"Revision plan for {parent_id}."),
            parent_blueprint_id=parent_id,
            dependencies=[_make_child_dependency(parent_id)],
            priorities=rp.priorities,
            non_regression_constraints=rp.non_regression_constraints,
        )

    return children


# ---------------------------------------------------------------------------
# Summary / reference builders
# ---------------------------------------------------------------------------


def build_child_summaries(children: dict[str, Any]) -> list[ChildDocumentSummary]:
    """Build ``ChildDocumentSummary`` entries from extracted child documents."""
    summaries = []
    for doc_type, doc in children.items():
        summaries.append(
            ChildDocumentSummary(
                document_id=doc.metadata.id,
                document_type=doc_type,
                version=doc.metadata.version,
                freshness_state="fresh",
                summary=doc.metadata.summary,
            )
        )
    return summaries


def build_child_linked_refs(children: dict[str, Any]) -> list[LinkedDocumentRef]:
    """Build ``LinkedDocumentRef`` entries from extracted child documents."""
    refs = []
    for doc_type, doc in children.items():
        refs.append(
            LinkedDocumentRef(
                document_id=doc.metadata.id,
                document_type=doc_type,
                role=f"{doc_type.replace('_', ' ')} child",
                governing_relationship="governing_child",
                summary=doc.metadata.summary,
            )
        )
    return refs


# ---------------------------------------------------------------------------
# Migration / upgrade
# ---------------------------------------------------------------------------


def upgrade_legacy_blueprint(spec: NovelSpec) -> tuple[NovelSpec, dict[str, Any]]:
    """Upgrade a legacy monolithic Blueprint to aggregate-shell + child documents.

    Returns
    -------
    tuple[NovelSpec, dict[str, Any]]
        (upgraded_spec, child_documents_dict)

    The upgraded spec has inline fields set to ``None`` (authority transferred
    to child docs) and ``child_document_summaries`` / ``linked_documents``
    populated.
    """
    children = extract_child_documents(spec)

    if not children:
        return spec, {}

    summaries = build_child_summaries(children)
    linked_refs = build_child_linked_refs(children)

    spec_data = spec.model_dump(mode="python")

    # Clear inline fields that have been promoted
    for doc_type, fields in FIELD_OWNERSHIP_MAP.items():
        if doc_type in children:
            for field in fields:
                spec_data[field] = None

    # Set child document summaries
    spec_data["child_document_summaries"] = [s.model_dump(mode="python") for s in summaries]

    # Extend linked_documents
    existing_linked = spec_data.get("linked_documents", [])
    spec_data["linked_documents"] = existing_linked + [
        r.model_dump(mode="python") for r in linked_refs
    ]

    upgraded_spec = NovelSpec.model_validate(spec_data)
    return upgraded_spec, children


# ---------------------------------------------------------------------------
# Introspection helpers
# ---------------------------------------------------------------------------


def is_legacy_blueprint(spec: NovelSpec) -> bool:
    """Check if a Blueprint still has inline substantive content (not yet migrated).

    Uses :data:`FIELD_OWNERSHIP_MAP` as the authoritative source of inline
    fields so that partial migrations (e.g. missing ``revision_posture``)
    are correctly detected.
    """
    all_inline_fields = [f for fields in FIELD_OWNERSHIP_MAP.values() for f in fields]
    return any(getattr(spec, f, None) is not None for f in all_inline_fields)


def get_field_ownership(spec: NovelSpec) -> dict[str, str]:
    """Return a map of domain → authority document for a Blueprint.

    For each substantive domain, indicates whether the Blueprint still
    holds inline authority or whether a child document is authoritative.
    """
    ownership: dict[str, str] = {}
    child_types = {s.document_type for s in spec.child_document_summaries}

    for doc_type, fields in FIELD_OWNERSHIP_MAP.items():
        if doc_type in child_types:
            ownership[doc_type] = "child_document"
        else:
            has_inline = any(getattr(spec, f, None) is not None for f in fields)
            ownership[doc_type] = "blueprint_inline" if has_inline else "not_present"

    return ownership
