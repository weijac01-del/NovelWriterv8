from __future__ import annotations

from datetime import date
from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

STABLE_ID_PATTERN = r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
VERSION_PATTERN = r"^v\d+\.\d+$"

StableId = Annotated[str, Field(pattern=STABLE_ID_PATTERN)]
VersionString = Annotated[str, Field(pattern=VERSION_PATTERN)]


class ProvenanceSource(StrEnum):
    user = "user"
    generated = "generated"
    imported = "imported"
    web = "web"
    vendor = "vendor"
    other = "other"


class ProvenanceRights(StrEnum):
    public_domain = "public_domain"
    owned = "owned"
    licensed = "licensed"
    unknown = "unknown"
    do_not_use_for_generation = "do_not_use_for_generation"


class ArtifactStatus(StrEnum):
    draft = "draft"
    active = "active"
    locked = "locked"
    superseded = "superseded"
    archived = "archived"


class GovernanceStateSnapshot(BaseModel):
    """Normalized governance interpretation layered over compatibility fields."""

    model_config = ConfigDict(extra="forbid")

    lifecycle_state: Literal["draft", "active", "superseded", "archived"]
    review_state: Literal["unreviewed", "reviewed", "approved", "rejected"]
    governing_state: Literal["non_governing", "governing", "locked", "unlocked"]
    freshness_state: Literal["fresh", "impacted", "stale", "conflicting"]
    readiness_state: Literal["not_checked", "in_review", "passed", "failed", "waived"]
    reconcile_state: Literal["not_required", "required", "in_progress", "completed"]
    export_state: Literal["not_ready", "ready_with_warnings", "ready", "blocked"]
    compatibility_fields: dict[str, str] = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)


class ModeMetadata(BaseModel):
    """Project/workflow mode configuration.

    Covers hybrid, quick_draft, heavy_outliner, discovery, and series
    modes.  Hybrid is the default operating mode.  Quick Draft is a constrained
    auxiliary mode with the strongest lock posture.  Heavy Outliner,
    Discovery, and Series exist as conceptual modes but are not yet fully
    operational (deferred).
    """

    model_config = ConfigDict(extra="forbid")

    workflow_mode: Literal["hybrid", "quick_draft", "heavy_outliner", "discovery", "series"]
    default_mode: bool = False
    stronger_lock_posture: bool = False
    mode_note: str = ""
    # Recommended fields from architecture canon
    active_document_stack: list[str] = Field(default_factory=list)
    hidden_document_types: list[str] = Field(default_factory=list)
    required_before_drafting: list[str] = Field(default_factory=list)
    # Transition tracking
    mode_set_at: str = ""
    mode_origin: str = ""


class ProjectRecord(BaseModel):
    """Persistent project identity shared across Workflow, Planning Studio, and Writing Studio."""

    model_config = ConfigDict(extra="forbid")

    project_id: StableId
    title: str
    status: str
    workflow_mode: (
        Literal["hybrid", "quick_draft", "heavy_outliner", "discovery", "series"] | None
    ) = None
    run_id: str | None = None
    spec_id: StableId | None = None
    setup_context: dict[str, str] = Field(default_factory=dict)
    is_demo: bool = False
    created_at: str
    updated_at: str

    @model_validator(mode="after")
    def _reject_deferred_modes(self) -> ProjectRecord:
        """Reject deferred (not yet operational) modes at model level."""
        _SUPPORTED_PROJECT_MODES: set[str | None] = {"hybrid", "quick_draft", None}
        if self.workflow_mode not in _SUPPORTED_PROJECT_MODES:
            raise ValueError(
                f"workflow_mode '{self.workflow_mode}' is not a supported project mode. "
                f"Supported: hybrid, quick_draft (or null)."
            )
        return self


class DocumentDependency(BaseModel):
    """Typed dependency edge with freshness and reconcile scaffolding."""

    model_config = ConfigDict(extra="forbid")

    document_id: StableId
    document_type: str
    relation: Literal[
        "governs",
        "derives_from",
        "references",
        "informs",
        "depends_on",
        "snapshots",
        "supersedes",
    ]
    impact_level: Literal["advisory", "material", "blocking", "export_critical"] = "advisory"
    freshness_state: Literal["fresh", "impacted", "stale", "conflicting"] = "fresh"
    reconcile_state: Literal["not_required", "required", "in_progress", "completed"] = (
        "not_required"
    )
    summary: str = ""


class LinkedDocumentRef(BaseModel):
    """Child-document linkage carried by aggregate shell documents."""

    model_config = ConfigDict(extra="forbid")

    document_id: StableId
    document_type: str
    role: str
    governing_relationship: Literal[
        "aggregate_shell", "governing_child", "compiled_snapshot", "derived_child"
    ]
    summary: str = ""


class GoverningBaseline(BaseModel):
    """Reviewed and approved upstream baseline before downstream compilation."""

    model_config = ConfigDict(extra="forbid")

    baseline_id: StableId
    status: Literal["reviewed", "approved", "governing", "locked", "unlocked"]
    approved_revision_id: StableId
    source_document_ids: list[StableId] = Field(default_factory=list)
    compiled_snapshot_id: StableId | None = None
    freshness_state: Literal["fresh", "impacted", "stale", "conflicting"] = "fresh"
    reconcile_state: Literal["not_required", "required", "in_progress", "completed"] = (
        "not_required"
    )
    notes: list[str] = Field(default_factory=list)


class CompiledGoverningSnapshot(BaseModel):
    """Locked downstream snapshot compiled from editable governing sources."""

    model_config = ConfigDict(extra="forbid")

    snapshot_id: StableId
    source_document_ids: list[StableId] = Field(default_factory=list)
    compiled_from_revision_id: StableId
    lock_status: Literal["locked", "unlocked"]
    freshness_state: Literal["fresh", "impacted", "stale", "conflicting"] = "fresh"
    reconcile_state: Literal["not_required", "required", "in_progress", "completed"] = (
        "not_required"
    )
    stale_reasons: list[str] = Field(default_factory=list)


class SchemaAuthorityRecord(BaseModel):
    """Executable schema authority and drift posture scaffolding."""

    model_config = ConfigDict(extra="forbid")

    authoritative_layer: Literal["src/novelwriter/models.py"]
    exported_examples_path: str
    documented_source: str
    drift_status: Literal["aligned", "needs_refresh"]
    first_class_document_expectation: str


class Provenance(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: ProvenanceSource = Field(description="Origin of the artifact.")
    rights: ProvenanceRights = Field(description="Rights or allowed usage.")


class BaseMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: StableId = Field(description="Stable artifact identifier.")
    type: str = Field(description="Artifact type.")
    status: ArtifactStatus = Field(description="Lifecycle status.")
    version: VersionString = Field(description="Semantic version string.")
    created: date = Field(description="Creation date.")
    updated: date = Field(description="Last update date.")
    depends_on: list[StableId] = Field(default_factory=list, description="Upstream IDs.")
    tags: list[str] = Field(default_factory=list, description="Search tags.")
    provenance: Provenance = Field(description="Source and rights metadata.")
    summary: str = Field(description="Short description.")


class SeedPacket(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "PKT-000001",
                        "type": "seed_packet",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": [],
                        "tags": ["seed"],
                        "provenance": {"source": "user", "rights": "owned"},
                        "summary": "Initial seed upload.",
                    },
                    "title": "Snowbound Signal",
                    "premise": "A stranded team discovers a signal in the blizzard.",
                    "content_summary": "Short outline of the seed story.",
                    "themes": ["survival", "trust"],
                    "characters": ["Dr. Lane", "Kai"],
                    "setting": "Remote research station",
                    "source_notes": "Uploaded by user.",
                    "extraction_notes": "Themes inferred from synopsis.",
                }
            ],
            "forward_compat_notes": (
                "Additional extraction fields may be added" " for richer seed analysis."
            ),
        },
    )

    metadata: BaseMetadata
    title: str
    premise: str
    content_summary: str
    themes: list[str]
    characters: list[str]
    setting: str
    source_notes: str
    extraction_notes: str


class TropeBundle(BaseModel):
    model_config = ConfigDict(extra="forbid")

    must: list[str]
    prefer: list[str]
    avoid: list[str]


class ConceptPacket(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "CPT-000001",
                        "type": "concept_packet",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["PKT-000001"],
                        "tags": ["concept"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Concept derived from seed and topic signals.",
                    },
                    "logline": "A blizzard reveals a hidden signal that could end the mission.",
                    "pitch": "Isolation thriller with a scientific mystery.",
                    "target_audience": "Adult thriller readers",
                    "reader_promise": "Tense survival stakes and a conspiratorial mystery.",
                    "trope_bundle": {
                        "must": ["isolated setting"],
                        "prefer": ["found footage"],
                        "avoid": ["aliens"],
                    },
                    "differentiation": "Focus on signal decoding, not monster threat.",
                    "recommended_style_palette_id": "STYLE-000001",
                    "risk_flags": ["claustrophobic content"],
                }
            ],
            "forward_compat_notes": (
                "Scoring fields may be appended" " as the assessment module matures."
            ),
        },
    )

    metadata: BaseMetadata
    logline: str
    pitch: str
    target_audience: str
    reader_promise: str
    trope_bundle: TropeBundle
    differentiation: str
    recommended_style_palette_id: StableId
    risk_flags: list[str]


class ResearchSource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    source_type: str
    citation: str
    notes: str


class ResearchPacket(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "PKT-000100",
                        "type": "research_packet",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": [],
                        "tags": ["research"],
                        "provenance": {"source": "user", "rights": "owned"},
                        "summary": "Research on arctic stations.",
                    },
                    "research_questions": ["What are typical station layouts?"],
                    "sources": [
                        {
                            "title": "Arctic Ops Manual",
                            "source_type": "pdf",
                            "citation": "Internal PDF",
                            "notes": "Used for environment realism.",
                        }
                    ],
                    "key_findings": ["Power failures are common in whiteouts."],
                    "citations": ["Arctic Ops Manual"],
                }
            ],
            "forward_compat_notes": "Topic signal scores can be linked here as sources expand.",
        },
    )

    metadata: BaseMetadata
    research_questions: list[str]
    sources: list[ResearchSource]
    key_findings: list[str]
    citations: list[str]


class FeedbackItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: str
    severity: str
    note: str
    recommendation: str


class FeedbackPacket(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "PKT-000200",
                        "type": "feedback_packet",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["DRAFT-000001"],
                        "tags": ["feedback"],
                        "provenance": {"source": "user", "rights": "owned"},
                        "summary": "Beta reader notes.",
                    },
                    "feedback_source": "Beta Reader A",
                    "feedback_items": [
                        {
                            "category": "pacing",
                            "severity": "medium",
                            "note": "Chapter 2 slows down.",
                            "recommendation": "Tighten exposition.",
                        }
                    ],
                }
            ],
            "forward_compat_notes": "Structured sentiment metrics may be added.",
        },
    )

    metadata: BaseMetadata
    feedback_source: str
    feedback_items: list[FeedbackItem]


class CommercialPositioning(BaseModel):
    model_config = ConfigDict(extra="forbid")

    genre: str
    subgenre: str
    audience_segment: str
    promise_statement: str
    trope_bundle: TropeBundle
    comps_shape: list[str]
    series_strategy: str


class StoryArchitecture(BaseModel):
    model_config = ConfigDict(extra="forbid")

    beat_model: str
    framework_id: str | None = None
    framework_notes: str | None = None
    act_summaries: list[str]
    midpoint_turn: str
    climax_design: str
    theme_statement: str
    twist_budget: int


class CharacterProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    character_id: StableId
    name: str
    role: str
    wants: str
    needs: str
    wound: str
    arc: str


class RelationshipProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    relationship_id: StableId
    character_ids: list[StableId]
    label: str
    dynamic: str
    public_face: str
    hidden_tension: str
    constraints: list[str] = Field(default_factory=list)


class SettingPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    setting_overview: str
    rules: list[str]
    locations: list[str]


class ChapterPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chapter_count: int
    target_word_count: int
    chapter_targets: list[str]
    pov_plan: str
    cliffhanger_cadence: str


class ChapterOutline(BaseModel):
    """Planning document for a single chapter within the chapter outline."""

    model_config = ConfigDict(extra="forbid")

    chapter_id: StableId
    chapter_number: int
    title: str
    summary: str
    pov_character: str
    word_count_target: int
    key_events: list[str]
    emotional_arc: str


class PlanningArtifact(BaseModel):
    """Complete planning document derived from a governing Blueprint."""

    model_config = ConfigDict(extra="forbid")

    spec_id: StableId
    chapter_outlines: list[ChapterOutline]
    total_planned_words: int
    arc_summary: str
    narrative_beats: list[str]


class ChapterDraft(BaseModel):
    """Draft manuscript document for a single chapter."""

    model_config = ConfigDict(extra="forbid")

    chapter_id: StableId
    chapter_number: int
    title: str
    draft_text: str
    word_count: int


class DraftBundle(BaseModel):
    """Collection of chapter draft documents for one project."""

    model_config = ConfigDict(extra="forbid")

    spec_id: StableId
    chapters: list[ChapterDraft]
    total_word_count: int


class ExportBundle(BaseModel):
    """Export package document for a completed Workflow run."""

    model_config = ConfigDict(extra="forbid")

    export_id: StableId
    project_title: str
    exported_at: str
    spec_summary: str
    chapter_count: int
    total_word_count: int
    qa_passed: bool
    qa_summary: str
    files_written: list[str] = Field(default_factory=list)


class StyleControls(BaseModel):
    model_config = ConfigDict(extra="forbid")

    palette_id: StableId
    tone: float = Field(ge=0, le=1)
    diction: float = Field(ge=0, le=1)
    rhythm: float = Field(ge=0, le=1)
    narration_distance: float = Field(ge=0, le=1)
    content_intensity: float = Field(ge=0, le=1)
    banned_moves: list[str]


class RuntimeControlPackSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    voice_pack_id: StableId | None = None
    diction_pack_id: StableId | None = None
    scene_lexicon_pack_id: StableId | None = None
    phrase_pattern_pack_id: StableId | None = None
    editorial_rule_pack_id: StableId | None = None
    narrative_graph_id: StableId | None = None


class RuntimeControls(BaseModel):
    model_config = ConfigDict(extra="forbid")

    genre_bundle_id: StableId | None = None
    style_preset_id: StableId | None = None
    selected_packs: RuntimeControlPackSelection = Field(default_factory=RuntimeControlPackSelection)
    control_notes: list[str] = Field(default_factory=list)


class WorldRuleProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule_id: StableId
    domain: str
    rule: str
    cost: str
    exception: str
    enforcement_notes: str


class ContinuityPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    canonical_facts: list[str]
    setup_payoff_pairs: list[str]
    unresolved_threads: list[str]


class RevisionPriority(BaseModel):
    model_config = ConfigDict(extra="forbid")

    priority: str
    goal: str
    guardrail: str


class RevisionPosture(BaseModel):
    model_config = ConfigDict(extra="forbid")

    priorities: list[RevisionPriority] = Field(default_factory=list)
    non_regression_constraints: list[str] = Field(default_factory=list)


class ExportRequirement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scope: str
    required_artifacts: list[str] = Field(default_factory=list)
    audit_notes: list[str] = Field(default_factory=list)


class ExportPosture(BaseModel):
    model_config = ConfigDict(extra="forbid")

    working_bundle: ExportRequirement
    release_bundle: ExportRequirement


class ChildDocumentSummary(BaseModel):
    """Lightweight reference to a governed child document held by the Blueprint shell."""

    model_config = ConfigDict(extra="forbid")

    document_id: StableId
    document_type: str
    version: VersionString
    freshness_state: Literal["fresh", "impacted", "stale", "conflicting"] = "fresh"
    summary: str = ""


# ---------------------------------------------------------------------------
# Child document models — first-class governed documents extracted from the
# Blueprint.  Each carries its own metadata, governance snapshot, dependency
# edges, and domain-specific content.
# ---------------------------------------------------------------------------


class MarketPositioningDocument(BaseModel):
    """Market-positioning child document extracted from the Blueprint."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "MKT-000001",
                        "type": "market_positioning",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["SPEC-000001"],
                        "tags": ["market-positioning"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Market positioning for Archive Siege.",
                    },
                    "parent_blueprint_id": "SPEC-000001",
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "governing",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready",
                    },
                    "dependencies": [
                        {
                            "document_id": "SPEC-000001",
                            "document_type": "novel_spec",
                            "relation": "derives_from",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": "Derived from the governing Blueprint.",
                        }
                    ],
                    "genre": "Thriller",
                    "subgenre": "Survival",
                    "audience_segment": "Adult",
                    "promise_statement": "A desperate survival mystery.",
                    "trope_bundle": {
                        "must": ["isolated setting"],
                        "prefer": [],
                        "avoid": ["aliens"],
                    },
                    "comps_shape": ["High-tension survival"],
                    "series_strategy": "Standalone",
                }
            ],
            "forward_compat_notes": "Additional market-analysis fields may be added.",
        },
    )

    metadata: BaseMetadata
    parent_blueprint_id: StableId
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)

    genre: str
    subgenre: str
    audience_segment: str
    promise_statement: str
    trope_bundle: TropeBundle
    comps_shape: list[str]
    series_strategy: str


class StoryStructureDocument(BaseModel):
    """Story-structure child document extracted from the Blueprint."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "STRUC-000001",
                        "type": "story_structure",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["SPEC-000001"],
                        "tags": ["story-structure"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Story structure for Archive Siege.",
                    },
                    "parent_blueprint_id": "SPEC-000001",
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "governing",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready",
                    },
                    "dependencies": [
                        {
                            "document_id": "SPEC-000001",
                            "document_type": "novel_spec",
                            "relation": "derives_from",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": "Derived from the governing Blueprint.",
                        }
                    ],
                    "beat_model": "3-act",
                    "framework_id": "save-the-cat",
                    "framework_notes": "Default commercial thriller scaffold.",
                    "act_summaries": ["Act 1 setup", "Act 2 escalation", "Act 3 resolution"],
                    "midpoint_turn": "Signal reveals betrayal.",
                    "climax_design": "Signal decoded under whiteout.",
                    "theme_statement": "Trust under pressure.",
                    "twist_budget": 2,
                }
            ],
            "forward_compat_notes": "Additional beat-level detail fields may be added.",
        },
    )

    metadata: BaseMetadata
    parent_blueprint_id: StableId
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)

    beat_model: str
    framework_id: str | None = None
    framework_notes: str | None = None
    act_summaries: list[str]
    midpoint_turn: str
    climax_design: str
    theme_statement: str
    twist_budget: int


class CharacterDocument(BaseModel):
    """Character child document extracted from the Blueprint."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "CHARDOC-000001",
                        "type": "character_document",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["SPEC-000001"],
                        "tags": ["character-document"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Characters for Archive Siege.",
                    },
                    "parent_blueprint_id": "SPEC-000001",
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "governing",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready",
                    },
                    "dependencies": [
                        {
                            "document_id": "SPEC-000001",
                            "document_type": "novel_spec",
                            "relation": "derives_from",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": "Derived from the governing Blueprint.",
                        }
                    ],
                    "characters": [
                        {
                            "character_id": "CHAR-000001",
                            "name": "Dr. Lane",
                            "role": "protagonist",
                            "wants": "Get the team home",
                            "needs": "Learn to trust",
                            "wound": "Past betrayal",
                            "arc": "Isolation to collaboration",
                        }
                    ],
                    "relationships": [
                        {
                            "relationship_id": "REL-000001",
                            "character_ids": ["CHAR-000001", "CHAR-000002"],
                            "label": "Uneasy alliance",
                            "dynamic": "Procedural archivist versus improvisational witness",
                            "public_face": "Functional partnership under pressure",
                            "hidden_tension": "Each fears the other will monetize the truth.",
                            "constraints": ["Trust must be earned through evidence."],
                        }
                    ],
                }
            ],
            "forward_compat_notes": "Character-arc tracking fields may be added.",
        },
    )

    metadata: BaseMetadata
    parent_blueprint_id: StableId
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)

    characters: list[CharacterProfile]
    relationships: list[RelationshipProfile] = Field(default_factory=list)


class WorldSettingDocument(BaseModel):
    """World-and-setting child document extracted from the Blueprint."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "WORLD-000001",
                        "type": "world_setting",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["SPEC-000001"],
                        "tags": ["world-setting"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "World and setting for Archive Siege.",
                    },
                    "parent_blueprint_id": "SPEC-000001",
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "governing",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready",
                    },
                    "dependencies": [
                        {
                            "document_id": "SPEC-000001",
                            "document_type": "novel_spec",
                            "relation": "derives_from",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": "Derived from the governing Blueprint.",
                        }
                    ],
                    "setting_overview": "Remote arctic station",
                    "rules": ["Whiteout conditions"],
                    "locations": ["Comms room", "Generator bay"],
                    "world_rules": [
                        {
                            "rule_id": "WRLD-000001",
                            "domain": "archive-governance",
                            "rule": "Official records flow through a provenance chain.",
                            "cost": "Manual rewrite leaves a trace signature.",
                            "exception": "Cold-storage mirror gaps can hide tampering.",
                            "enforcement_notes": (
                                "Drafts and QA should make" " the evidence trail legible."
                            ),
                        }
                    ],
                }
            ],
            "forward_compat_notes": "Map and timeline fields may be added.",
        },
    )

    metadata: BaseMetadata
    parent_blueprint_id: StableId
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)

    setting_overview: str
    rules: list[str]
    locations: list[str]
    world_rules: list[WorldRuleProfile] = Field(default_factory=list)


class ChapterOutlineDocument(BaseModel):
    """Chapter-outline child document extracted from the Blueprint."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "CHOUT-000001",
                        "type": "chapter_outline_document",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["SPEC-000001"],
                        "tags": ["chapter-outline-document"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Chapter outline for Archive Siege.",
                    },
                    "parent_blueprint_id": "SPEC-000001",
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "governing",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready",
                    },
                    "dependencies": [
                        {
                            "document_id": "SPEC-000001",
                            "document_type": "novel_spec",
                            "relation": "derives_from",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": "Derived from the governing Blueprint.",
                        }
                    ],
                    "chapter_count": 24,
                    "target_word_count": 80000,
                    "chapter_targets": ["Hook", "Escalation"],
                    "pov_plan": "Single POV",
                    "cliffhanger_cadence": "Every 3 chapters",
                }
            ],
            "forward_compat_notes": "Per-chapter beat assignments may be added.",
        },
    )

    metadata: BaseMetadata
    parent_blueprint_id: StableId
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)

    chapter_count: int
    target_word_count: int
    chapter_targets: list[str]
    pov_plan: str
    cliffhanger_cadence: str


class RevisionPlanDocument(BaseModel):
    """Revision-plan child document extracted from the Blueprint."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "REVPL-000001",
                        "type": "revision_plan",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["SPEC-000001"],
                        "tags": ["revision-plan"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Revision plan for Archive Siege.",
                    },
                    "parent_blueprint_id": "SPEC-000001",
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "governing",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready",
                    },
                    "dependencies": [
                        {
                            "document_id": "SPEC-000001",
                            "document_type": "novel_spec",
                            "relation": "derives_from",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": "Derived from the governing Blueprint.",
                        }
                    ],
                    "priorities": [
                        {
                            "priority": "developmental",
                            "goal": "Clarify how evidence escalates public stakes.",
                            "guardrail": (
                                "Do not collapse the institutional" " process into exposition."
                            ),
                        }
                    ],
                    "non_regression_constraints": [
                        "Preserve locked framework beats and continuity obligations."
                    ],
                }
            ],
            "forward_compat_notes": "Revision-pass tracking fields may be added.",
        },
    )

    metadata: BaseMetadata
    parent_blueprint_id: StableId
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)

    priorities: list[RevisionPriority] = Field(default_factory=list)
    non_regression_constraints: list[str] = Field(default_factory=list)


class RevisionPassBriefDocument(BaseModel):
    """Governed revision-pass execution document.

    Each revision pass brief captures the intent, scope, and governing context
    for a single pass through the manuscript (developmental, continuity, or
    line).  It is the revision-execution counterpart of :class:`ChapterBriefDocument`
    — a governed control document that carries its own governance state and
    dependency edges.

    Satisfies ADR_0002 §9: the revision-pass execution document must be a
    real first-class document across model, schema, example, and test layers.
    """

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "REVPB-000001",
                        "type": "revision_pass_brief",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["REVPL-000001"],
                        "tags": ["revision-pass-brief"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Developmental pass 1 for Archive Siege.",
                    },
                    "parent_revision_plan_id": "REVPL-000001",
                    "governed_by_revision_plan_revision_id": "REVPL-000001",
                    "pass_type": "developmental",
                    "pass_number": 1,
                    "scope": "manuscript",
                    "target_document_ids": ["CH-001", "CH-002"],
                    "objectives": ["Clarify how evidence escalates public stakes."],
                    "guardrails": ["Do not collapse the institutional process into exposition."],
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "governing",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready",
                    },
                    "dependencies": [
                        {
                            "document_id": "REVPL-000001",
                            "document_type": "revision_plan",
                            "relation": "derives_from",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": ("Derived from the governing revision plan."),
                        }
                    ],
                }
            ],
        },
    )

    metadata: BaseMetadata
    parent_revision_plan_id: StableId
    governed_by_revision_plan_revision_id: StableId | None = None
    pass_type: Literal["developmental", "continuity", "line"]
    pass_number: int = 1
    scope: Literal["chapter", "manuscript"] = "manuscript"
    target_document_ids: list[StableId] = Field(default_factory=list)
    objectives: list[str] = Field(default_factory=list)
    guardrails: list[str] = Field(default_factory=list)
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)


class NovelSpec(BaseModel):
    """Novel Blueprint — the aggregate-shell governing document.

    The Blueprint is the governing root of the novel project. Substantive content
    (market positioning, story structure, characters, world/setting, chapter
    outline, revision plan) is progressively migrated to first-class child
    documents.  This shell retains lightweight ``child_document_summaries``
    references and governance/control metadata.

    Backward-compatible transition rules:
    - Inline substantive fields (``commercial_positioning``, ``story_architecture``,
      ``characters``, etc.) are **Optional** — they remain populated in legacy
      Blueprints and are set to ``None`` once authority transfers to a child
      document.
    - ``child_document_summaries`` lists the governed child documents that now
      hold authoritative content.
    - ``linked_documents`` and ``dependencies`` carry typed edges to child
      documents with freshness and reconcile state.
    - Current engines may read inline fields when present; new engines should
      prefer child documents when ``child_document_summaries`` is populated.

    Extension seams for future schema / knowledge-bank work:
    - ``runtime_controls`` can later reference knowledge-bank-backed resource packs.
    - ``style_controls`` can later reference knowledge-bank style libraries.
    - ``linked_documents`` can carry new child types as the schema expands.
    - ``dependencies`` can carry new relation types as needed.
    - New optional fields can be added for future resource-bank references
      without breaking current engines (use ``None`` defaults).
    """

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "SPEC-000001",
                        "type": "novel_spec",
                        "status": "locked",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["CPT-000001"],
                        "tags": ["spec"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Locked Novel Spec.",
                    },
                    "lock_status": "locked",
                    "mode_metadata": {
                        "workflow_mode": "hybrid",
                        "default_mode": True,
                        "stronger_lock_posture": False,
                        "mode_note": (
                            "Hybrid is the accepted default mode."
                            " Blueprint governance is explicit;"
                            " upstream edits are impact-aware."
                        ),
                    },
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "locked",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready_with_warnings",
                        "compatibility_fields": {
                            "metadata.status": "locked",
                            "lock_status": "locked",
                        },
                        "notes": [
                            (
                                "Novel Blueprint remains editable only through"
                                " explicit unlock/change-control behavior."
                            ),
                            (
                                "Hybrid mode keeps Blueprint governance explicit"
                                " while allowing impact-aware upstream edits."
                            ),
                        ],
                    },
                    "linked_documents": [
                        {
                            "document_id": "STRUCT-000001",
                            "document_type": "structure_model",
                            "role": "story structure child",
                            "governing_relationship": "governing_child",
                            "summary": "Beat scaffold derived from the approved Blueprint.",
                        },
                        {
                            "document_id": "SCENES-000001",
                            "document_type": "scene_plan",
                            "role": "chapter planning child",
                            "governing_relationship": "governing_child",
                            "summary": "Planning Board rows derived from the approved Blueprint.",
                        },
                        {
                            "document_id": "GSNAP-SPEC-000001",
                            "document_type": "compiled_governing_snapshot",
                            "role": "compiled downstream lock snapshot",
                            "governing_relationship": "compiled_snapshot",
                            "summary": (
                                "Current drafting/planning engines consume"
                                " this locked compiled governing snapshot."
                            ),
                        },
                    ],
                    "dependencies": [
                        {
                            "document_id": "CPT-000001",
                            "document_type": "concept_packet",
                            "relation": "depends_on",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": (
                                "The Blueprint preserves the approved"
                                " concept direction and reader promise."
                            ),
                        },
                        {
                            "document_id": "RSH-000001",
                            "document_type": "research_packet",
                            "relation": "informs",
                            "impact_level": "advisory",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": (
                                "Research remains upstream context that can"
                                " trigger impact review without silent"
                                " Blueprint rewrites."
                            ),
                        },
                    ],
                    "governing_baseline": {
                        "baseline_id": "GBASE-SPEC-000001",
                        "status": "locked",
                        "approved_revision_id": "SPEC-000001",
                        "source_document_ids": ["SPEC-000001", "STRUCT-000001", "SCENES-000001"],
                        "compiled_snapshot_id": "GSNAP-SPEC-000001",
                        "freshness_state": "fresh",
                        "reconcile_state": "not_required",
                        "notes": [
                            (
                                "The reviewed Blueprint baseline governs"
                                " downstream planning and drafting."
                            ),
                            (
                                "Future upstream changes must mark the"
                                " compiled snapshot stale until"
                                " reconcile is complete."
                            ),
                        ],
                    },
                    "compiled_governing_snapshot": {
                        "snapshot_id": "GSNAP-SPEC-000001",
                        "source_document_ids": ["SPEC-000001", "STRUCT-000001", "SCENES-000001"],
                        "compiled_from_revision_id": "SPEC-000001",
                        "lock_status": "locked",
                        "freshness_state": "fresh",
                        "reconcile_state": "not_required",
                        "stale_reasons": [],
                    },
                    "schema_authority": {
                        "authoritative_layer": "src/novelwriter/models.py",
                        "exported_examples_path": "pipeline/03_PIPELINE/schemas/examples",
                        "documented_source": (
                            "docs/architecture/"
                            "07_ADR_0002__SCHEMA_AUTHORITY"
                            "_AND_DOCUMENT_BOUNDARIES.md"
                        ),
                        "drift_status": "aligned",
                        "first_class_document_expectation": (
                            "Promote a document only after the"
                            " authoritative Pydantic model, exported"
                            " example/schema, and tests exist."
                        ),
                    },
                    "child_document_summaries": [
                        {
                            "document_id": "MKT-000001",
                            "document_type": "market_positioning",
                            "version": "v1.0",
                            "freshness_state": "fresh",
                            "summary": "Market positioning for Archive Siege.",
                        },
                        {
                            "document_id": "STRUC-000001",
                            "document_type": "story_structure",
                            "version": "v1.0",
                            "freshness_state": "fresh",
                            "summary": "Story structure / beat sheet for Archive Siege.",
                        },
                        {
                            "document_id": "CHAR-DOC-000001",
                            "document_type": "character_document",
                            "version": "v1.0",
                            "freshness_state": "fresh",
                            "summary": "Character document for Archive Siege.",
                        },
                        {
                            "document_id": "WORLD-000001",
                            "document_type": "world_setting",
                            "version": "v1.0",
                            "freshness_state": "fresh",
                            "summary": "World & setting notes for Archive Siege.",
                        },
                        {
                            "document_id": "CHOUTL-000001",
                            "document_type": "chapter_outline_document",
                            "version": "v1.0",
                            "freshness_state": "fresh",
                            "summary": "Chapter outline for Archive Siege.",
                        },
                        {
                            "document_id": "REVPLAN-000001",
                            "document_type": "revision_plan",
                            "version": "v1.0",
                            "freshness_state": "fresh",
                            "summary": "Revision plan for Archive Siege.",
                        },
                    ],
                    "commercial_positioning": {
                        "genre": "Thriller",
                        "subgenre": "Survival",
                        "audience_segment": "Adult",
                        "promise_statement": "A desperate survival mystery.",
                        "trope_bundle": {
                            "must": ["isolated setting"],
                            "prefer": [],
                            "avoid": ["aliens"],
                        },
                        "comps_shape": ["High-tension survival"],
                        "series_strategy": "Standalone",
                    },
                    "story_architecture": {
                        "beat_model": "3-act",
                        "framework_id": "save-the-cat",
                        "framework_notes": (
                            "Default commercial thriller scaffold accepted"
                            " with visible catalyst, midpoint,"
                            " and finale checkpoints."
                        ),
                        "act_summaries": ["Act 1 setup", "Act 2 escalation", "Act 3 resolution"],
                        "midpoint_turn": "Signal reveals betrayal.",
                        "climax_design": "Signal decoded under whiteout.",
                        "theme_statement": "Trust under pressure.",
                        "twist_budget": 2,
                    },
                    "characters": [
                        {
                            "character_id": "CHAR-000001",
                            "name": "Dr. Lane",
                            "role": "protagonist",
                            "wants": "Get the team home",
                            "needs": "Learn to trust",
                            "wound": "Past betrayal",
                            "arc": "Isolation to collaboration",
                        }
                    ],
                    "relationships": [
                        {
                            "relationship_id": "REL-000001",
                            "character_ids": ["CHAR-000001", "CHAR-000002"],
                            "label": "Uneasy alliance",
                            "dynamic": "Procedural archivist versus improvisational witness",
                            "public_face": "Functional partnership under pressure",
                            "hidden_tension": "Each fears the other will monetize the truth.",
                            "constraints": [
                                "Trust must be earned through evidence, not confession."
                            ],
                        }
                    ],
                    "setting_plan": {
                        "setting_overview": "Remote arctic station",
                        "rules": ["Whiteout conditions"],
                        "locations": ["Comms room", "Generator bay"],
                    },
                    "world_rules": [
                        {
                            "rule_id": "WRLD-000001",
                            "domain": "archive-governance",
                            "rule": (
                                "Official records flow through a provenance"
                                " chain that should be immutable."
                            ),
                            "cost": (
                                "Any manual rewrite leaves a trace signature"
                                " or requires inside access."
                            ),
                            "exception": (
                                "Cold-storage mirror gaps can hide" " short windows of tampering."
                            ),
                            "enforcement_notes": (
                                "Drafts and QA should make the evidence"
                                " trail legible on the page."
                            ),
                        }
                    ],
                    "chapter_plan": {
                        "chapter_count": 24,
                        "target_word_count": 80000,
                        "chapter_targets": ["Hook", "Escalation"],
                        "pov_plan": "Single POV",
                        "cliffhanger_cadence": "Every 3 chapters",
                    },
                    "style_controls": {
                        "palette_id": "SP-SUSPENSE-CLIPPED-V1",
                        "tone": 0.4,
                        "diction": 0.5,
                        "rhythm": 0.6,
                        "narration_distance": 0.5,
                        "content_intensity": 0.4,
                        "banned_moves": ["purple prose"],
                    },
                    "runtime_controls": {
                        "genre_bundle_id": "GB-THRILLER-PSYCHOLOGICAL-V1",
                        "style_preset_id": "SP-SUSPENSE-CLIPPED-V1",
                        "selected_packs": {
                            "voice_pack_id": "VP-CMD-SIEGE-CAPTAIN-V1",
                            "diction_pack_id": "DP-MILITARY-COMMAND-BRIEF-V1",
                            "scene_lexicon_pack_id": "SLX-INDH-URGENT-INSTRUCTION-V1",
                            "phrase_pattern_pack_id": "PPP-INSTRUCT-CLOCK-PRESSURE-V1",
                            "editorial_rule_pack_id": "ERP-SEMANTIC-GATING-V1",
                            "narrative_graph_id": "NG-INTERACTION-MOTIFS-V1",
                        },
                        "control_notes": [
                            (
                                "Imported extraction packs remain surfaced"
                                " as inspectable structured controls."
                            ),
                            (
                                "Unknown-rights packs stay in"
                                " abstraction-only downstream mode"
                                " unless explicitly cleared."
                            ),
                        ],
                    },
                    "continuity_plan": {
                        "canonical_facts": ["Storm begins day 3"],
                        "setup_payoff_pairs": ["Signal glitch/payoff decode"],
                        "unresolved_threads": ["Who sent the signal?"],
                    },
                    "qa_expectations": ["No POV shifts", "Keep intensity under 0.6"],
                    "revision_posture": {
                        "priorities": [
                            {
                                "priority": "developmental",
                                "goal": "Clarify how evidence escalates public stakes.",
                                "guardrail": (
                                    "Do not collapse the institutional" " process into exposition."
                                ),
                            }
                        ],
                        "non_regression_constraints": [
                            "Preserve locked framework beats and continuity obligations."
                        ],
                    },
                    "export_posture": {
                        "working_bundle": {
                            "scope": "project",
                            "required_artifacts": ["novel_spec", "scene_plan", "chapter_packet"],
                            "audit_notes": [
                                "Working export must retain visible upstream control artifacts."
                            ],
                        },
                        "release_bundle": {
                            "scope": "release",
                            "required_artifacts": [
                                "novel_spec",
                                "chapter_packet",
                                "continuity_ledger",
                                "qa_results",
                                "revision_log",
                            ],
                            "audit_notes": [
                                (
                                    "Release export must carry the locked"
                                    " spec snapshot and audit trail."
                                )
                            ],
                        },
                    },
                }
            ],
            "forward_compat_notes": "Additional submodels may be introduced for deeper planning.",
        },
    )

    metadata: BaseMetadata
    lock_status: Literal["locked", "unlocked"]

    # ── Governance & mode scaffolding ──
    mode_metadata: ModeMetadata | None = None
    governance: GovernanceStateSnapshot | None = None

    # ── Aggregate-shell reference layer ──
    # These fields support the aggregate-shell direction: the Blueprint carries
    # references to governed child documents rather than duplicating their content.
    linked_documents: list[LinkedDocumentRef] = Field(default_factory=list)
    dependencies: list[DocumentDependency] = Field(default_factory=list)
    governing_baseline: GoverningBaseline | None = None
    compiled_governing_snapshot: CompiledGoverningSnapshot | None = None
    schema_authority: SchemaAuthorityRecord | None = None

    # ── Child-document summary references ──
    # Lightweight references to governed child documents that hold authoritative
    # substantive content after the document-boundary migration.
    child_document_summaries: list[ChildDocumentSummary] = Field(default_factory=list)

    # ── Inline substantive content (transitional / legacy) ──
    # These fields are Optional.  In legacy Blueprints they hold inline content;
    # after migration authority transfers to child documents and these become None.
    commercial_positioning: CommercialPositioning | None = None
    story_architecture: StoryArchitecture | None = None
    characters: list[CharacterProfile] | None = None
    relationships: list[RelationshipProfile] | None = None
    setting_plan: SettingPlan | None = None
    world_rules: list[WorldRuleProfile] | None = None
    chapter_plan: ChapterPlan | None = None

    # ── Control & configuration surfaces ──
    style_controls: StyleControls | None = None
    runtime_controls: RuntimeControls | None = None

    # ── Quality & export governance ──
    continuity_plan: ContinuityPlan | None = None
    qa_expectations: list[str] = Field(default_factory=list)
    revision_posture: RevisionPosture | None = None
    export_posture: ExportPosture | None = None


class ContinuityEntity(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entity_id: StableId
    entity_type: str
    name: str
    details: str


class TimelineEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: StableId
    summary: str
    chapter_ref: str


class SetupPayoff(BaseModel):
    model_config = ConfigDict(extra="forbid")

    setup: str
    payoff: str


class ContinuityLedger(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "LEDGER-000001",
                        "type": "continuity_ledger",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["SPEC-000001"],
                        "tags": ["continuity"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Continuity ledger for draft.",
                    },
                    "entities": [
                        {
                            "entity_id": "CHAR-000001",
                            "entity_type": "character",
                            "name": "Dr. Lane",
                            "details": "Team lead.",
                        }
                    ],
                    "timeline": [
                        {
                            "event_id": "EVT-000001",
                            "summary": "Signal detected",
                            "chapter_ref": "CH-0001",
                        }
                    ],
                    "setup_payoff": [{"setup": "Signal glitch", "payoff": "Decoded in climax"}],
                    "unresolved_threads": ["Who sent the signal?"],
                }
            ],
            "forward_compat_notes": "Entity relationship graphs may be added later.",
        },
    )

    metadata: BaseMetadata
    entities: list[ContinuityEntity]
    timeline: list[TimelineEvent]
    setup_payoff: list[SetupPayoff]
    unresolved_threads: list[str]


class StyleConstraint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule: str
    rationale: str


class StyleQaCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")

    check: str
    expectation: str


class StylePalette(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "STYLE-000001",
                        "type": "style_palette",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": [],
                        "tags": ["style"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Clean, tense thriller style.",
                    },
                    "parameters": {
                        "tone": 0.4,
                        "diction": 0.5,
                        "rhythm": 0.6,
                        "narration_distance": 0.5,
                        "content_intensity": 0.4,
                    },
                    "constraints": [
                        {"rule": "Avoid author mimicry", "rationale": "Originality-safe"}
                    ],
                    "qa_checks": [{"check": "No living-author cues", "expectation": "Pass"}],
                }
            ],
            "forward_compat_notes": "Palette mappings to genre bands may be added.",
        },
    )

    metadata: BaseMetadata
    parameters: dict[str, float]
    constraints: list[StyleConstraint]
    qa_checks: list[StyleQaCheck]


class QaCheckResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    check: str
    status: Literal["pass", "fail"]
    severity: Literal["low", "medium", "high"]
    notes: str
    remediation: str


class QaResults(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "QA-000001",
                        "type": "qa_results",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["CH-0001"],
                        "tags": ["qa"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "QA results for chapter 1.",
                    },
                    "target_id": "CH-0001",
                    "overall_status": "pass",
                    "checks": [
                        {
                            "check": "POV consistency",
                            "status": "pass",
                            "severity": "low",
                            "notes": "Single POV maintained.",
                            "remediation": "",
                        }
                    ],
                }
            ],
            "forward_compat_notes": "Automated metrics can extend check payloads.",
        },
    )

    metadata: BaseMetadata
    target_id: StableId
    overall_status: Literal["pass", "fail"]
    checks: list[QaCheckResult]


class RevisionIssue(BaseModel):
    """A single issue identified during QA that needs revision."""

    model_config = ConfigDict(extra="forbid")

    issue_id: str
    check: str
    severity: Literal["low", "medium", "high"]
    description: str
    location: str = ""
    remediation: str = ""


class RevisionChange(BaseModel):
    """A single change applied during a revision pass."""

    model_config = ConfigDict(extra="forbid")

    change_id: str
    issue_id: str
    chapter_number: int
    change_type: Literal["rewrite", "patch", "insert", "delete"]
    description: str
    original_snippet: str = ""
    revised_snippet: str = ""


class RevisionPassResult(BaseModel):
    """Result of a single revision pass (developmental, continuity, or line)."""

    model_config = ConfigDict(extra="forbid")

    pass_type: Literal["developmental", "continuity", "line"]
    pass_number: int
    issues_addressed: int
    issues_resolved: int
    changes_applied: list[RevisionChange]
    qa_before: Literal["pass", "fail"]
    qa_after: Literal["pass", "fail"]
    summary: str


class RevisionLog(BaseModel):
    """Complete record of a multi-pass revision cycle."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "REV-000001",
                        "type": "revision_log",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2025-01-28",
                        "updated": "2025-01-28",
                        "depends_on": ["QA-000001"],
                        "tags": ["revision"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Revision log for spec SPEC-000001.",
                    },
                    "target_id": "SPEC-000001",
                    "initial_qa_status": "fail",
                    "final_qa_status": "pass",
                    "total_passes": 2,
                    "total_issues_found": 3,
                    "total_issues_resolved": 3,
                    "passes": [],
                    "revision_complete": True,
                    "summary": "All issues resolved in 2 passes.",
                }
            ],
            "forward_compat_notes": "May add per-chapter revision granularity.",
        },
    )

    metadata: BaseMetadata
    target_id: StableId
    initial_qa_status: Literal["pass", "fail"]
    final_qa_status: Literal["pass", "fail"]
    total_passes: int
    total_issues_found: int
    total_issues_resolved: int
    passes: list[RevisionPassResult]
    revision_complete: bool
    summary: str


class ChapterPacketStateEvent(BaseModel):
    """Visible chapter-factory state transition event."""

    model_config = ConfigDict(extra="forbid")

    state: Literal[
        "planned",
        "ready_to_draft",
        "drafting",
        "continuity_review",
        "qa_blocked",
        "revision_required",
        "approved",
    ]
    changed_at: str
    note: str = ""


class GoverningReference(BaseModel):
    """Stable upstream reference cited by the governed chapter factory."""

    model_config = ConfigDict(extra="forbid")

    ref_id: str
    ref_type: str
    label: str
    artifact_id: str | None = None
    revision_id: str | None = None
    summary: str = ""
    governance_mode: str = ""
    rights_posture: str = ""


class GoverningObligation(BaseModel):
    """Specific requirement inherited from spec, planning, or runtime controls."""

    model_config = ConfigDict(extra="forbid")

    obligation_id: str
    category: str
    label: str
    summary: str
    source_ref_ids: list[str] = Field(default_factory=list)
    expected_signals: list[str] = Field(default_factory=list)


class GoverningMatrix(BaseModel):
    """Upstream evidence matrix that governs one chapter packet."""

    model_config = ConfigDict(extra="forbid")

    spec_revision_id: StableId
    framework_id: str
    predraft_refs: dict[str, GoverningReference] = Field(default_factory=dict)
    structure_obligations: list[GoverningObligation] = Field(default_factory=list)
    scene_obligations: list[GoverningObligation] = Field(default_factory=list)
    cast_obligations: list[GoverningObligation] = Field(default_factory=list)
    relationship_obligations: list[GoverningObligation] = Field(default_factory=list)
    world_rule_obligations: list[GoverningObligation] = Field(default_factory=list)
    runtime_control_obligations: list[GoverningReference] = Field(default_factory=list)
    editorial_posture: dict[str, Any] = Field(default_factory=dict)


class ContinuityProposal(BaseModel):
    """A surfaced continuity proposal awaiting explicit review."""

    model_config = ConfigDict(extra="forbid")

    proposal_id: str
    label: str
    entry_type: str
    entity_id: str
    key: str
    value: str
    scene_ref: str
    chapter_ref: str
    status: Literal["pending", "committed", "rejected"]
    rationale: str = ""
    validation_notes: str = ""
    source_refs: list[str] = Field(default_factory=list)
    impacted_refs: list[str] = Field(default_factory=list)
    upstream_rationale: str = ""
    ledger_effect_preview: str = ""


class ChapterQaGate(BaseModel):
    """Fixed visible QA gate result for the flagship chapter factory."""

    model_config = ConfigDict(extra="forbid")

    gate_id: str
    label: str
    status: Literal["pass", "fail", "pending"]
    severity: Literal["low", "medium", "high"]
    notes: str
    remediation: str
    blocking: bool = True
    source_refs: list[str] = Field(default_factory=list)
    expected_signals: list[str] = Field(default_factory=list)
    observed_signals: list[str] = Field(default_factory=list)
    decision_basis: str = ""
    failed_obligations: list[str] = Field(default_factory=list)


class RevisionTaskArtifact(BaseModel):
    """Structured revision task emitted from blocking QA or continuity issues."""

    model_config = ConfigDict(extra="forbid")

    task_id: str
    lane: Literal["developmental", "continuity", "line"]
    status: Literal["open", "accepted", "rejected", "completed"]
    title: str
    description: str
    source_gate_id: str | None = None
    proposed_fix: str = ""
    accepted_changes: list[str] = Field(default_factory=list)
    rejected_changes: list[str] = Field(default_factory=list)
    manuscript_revision_ids: list[str] = Field(default_factory=list)
    regression_notes: list[str] = Field(default_factory=list)
    source_refs: list[str] = Field(default_factory=list)
    failed_gate_ids: list[str] = Field(default_factory=list)
    closure_requirements: list[str] = Field(default_factory=list)
    closure_evidence: list[str] = Field(default_factory=list)
    resolved_obligation_ids: list[str] = Field(default_factory=list)


class RevisionLaneSummary(BaseModel):
    """Aggregated lane state for the workstation chapter console."""

    model_config = ConfigDict(extra="forbid")

    lane: Literal["developmental", "continuity", "line"]
    open_count: int = 0
    completed_count: int = 0
    rejected_count: int = 0


class ChapterBriefDocument(BaseModel):
    """Governed execution/planning/control document for one chapter."""

    model_config = ConfigDict(extra="forbid")

    document_id: StableId
    document_type: Literal["chapter_brief"] = "chapter_brief"
    planning_row_id: StableId
    governed_by_spec_revision_id: StableId | None = None
    planning_snapshot: dict[str, Any] = Field(default_factory=dict)
    governing_matrix: GoverningMatrix | None = None
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)
    summary: str = ""


class ChapterDraftVersionRecord(BaseModel):
    """Persisted chapter draft version entry used for compare and revert.

    When ``source`` is ``"ai_composition"`` the composition linkage fields are
    populated so provenance is attached directly to the chapter-draft truth, not
    only in sidecar records.
    """

    model_config = ConfigDict(extra="forbid")

    version_id: str
    parent_version_id: str | None = None
    created_at: str
    source: Literal["manual_authoring", "ai_composition", "ai_refresh", "revert"]
    freshness_state: Literal["fresh", "impacted", "stale", "conflicting"] = "fresh"
    note: str | None = None
    manuscript_html: str = ""
    # Composition linkage — populated for ai_composition and ai_refresh sources.
    composition_run_id: str | None = None
    composition_snapshot_id: str | None = None
    operation_receipt_id: str | None = None
    provenance_block_id: str | None = None
    # Revert lineage — populated for revert sources to enable truthful provenance resolution.
    reverted_to_version_id: str | None = None


class ManuscriptSegmentReferenceRecord(BaseModel):
    """Stable segment reference used by segment-aware manuscript provenance."""

    model_config = ConfigDict(extra="forbid")

    segment_id: str = Field(description="Stable segment identifier.")
    chapter_id: str = Field(description="Chapter this segment belongs to.")
    version_id: str = Field(description="Version this segment belongs to.")
    block_index: int = Field(description="Stable segment block ordering index.")
    start_offset: int = Field(ge=0, description="Inclusive start offset within the segment text.")
    end_offset: int = Field(ge=0, description="Exclusive end offset within the segment text.")

    @model_validator(mode="after")
    def _validate_offsets(self) -> ManuscriptSegmentReferenceRecord:
        if self.end_offset < self.start_offset:
            raise ValueError("end_offset must be greater than or equal to start_offset.")
        return self


class ManuscriptProvenanceAncestryRecord(BaseModel):
    """Lineage link from source segment truth to target segment truth."""

    model_config = ConfigDict(extra="forbid")

    source_version_id: str
    source_segment_id: str
    target_version_id: str
    target_segment_id: str
    relation: Literal["copied", "rewritten", "expanded", "compressed", "derived", "unknown"] = (
        "derived"
    )


class ChapterDraftDocument(BaseModel):
    """Prose manuscript document paired with a governed chapter brief."""

    model_config = ConfigDict(extra="forbid")

    document_id: StableId | None = None
    document_type: Literal["chapter_draft"] = "chapter_draft"
    manuscript_html: str = ""
    manuscript_revision_ids: list[str] = Field(default_factory=list)
    chapter_draft_versions: list[ChapterDraftVersionRecord] = Field(default_factory=list)
    active_chapter_draft_version_id: str | None = None
    chapter_freshness_state: Literal["fresh", "impacted", "stale", "conflicting"] = "fresh"
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)
    summary: str = ""


class ChapterPacket(BaseModel):
    """Governed chapter-level production artifact for the Archive Siege flagship path."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "metadata": {
                        "id": "CHPK-ARCHIVE-001",
                        "type": "chapter_packet",
                        "status": "active",
                        "version": "v1.0",
                        "created": "2026-03-27",
                        "updated": "2026-03-27",
                        "depends_on": ["SPEC-000001", "PLAN-SPEC-000001-001"],
                        "tags": ["chapter-packet", "archive-siege"],
                        "provenance": {"source": "generated", "rights": "owned"},
                        "summary": "Governed chapter packet for Archive Siege Chapter 1.",
                    },
                    "packet_id": "CHPK-ARCHIVE-001",
                    "chapter_id": "CH-ARCHIVE-001",
                    "chapter_number": 1,
                    "title": "Inventory of the Dead",
                    "queue_state": "approved",
                    "approval_status": "approved",
                    "spec_id": "SPEC-000001",
                    "spec_revision_id": "SPEC-000001",
                    "mode_metadata": {
                        "workflow_mode": "quick_draft",
                        "default_mode": False,
                        "stronger_lock_posture": True,
                        "mode_note": (
                            "Chapter packets in the current MVP inherit"
                            " the strongest lock posture while Hybrid"
                            " mode groundwork is added."
                        ),
                    },
                    "governance": {
                        "lifecycle_state": "active",
                        "review_state": "approved",
                        "governing_state": "governing",
                        "freshness_state": "fresh",
                        "readiness_state": "passed",
                        "reconcile_state": "not_required",
                        "export_state": "ready",
                        "compatibility_fields": {
                            "queue_state": "approved",
                            "approval_status": "approved",
                        },
                        "notes": [
                            "Chapter Brief approval governs the paired chapter draft.",
                            (
                                "Upstream changes should mark the chapter"
                                " packet stale or conflicting until"
                                " reconcile is explicit."
                            ),
                        ],
                    },
                    "dependencies": [
                        {
                            "document_id": "SPEC-000001",
                            "document_type": "novel_spec",
                            "relation": "governs",
                            "impact_level": "blocking",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": (
                                "The approved Blueprint governs the"
                                " chapter brief and downstream draft."
                            ),
                        },
                        {
                            "document_id": "PLAN-SPEC-000001-001",
                            "document_type": "planning_row",
                            "relation": "derives_from",
                            "impact_level": "material",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": (
                                "The chapter brief derives from" " the approved Planning Board row."
                            ),
                        },
                        {
                            "document_id": "GSNAP-SPEC-000001",
                            "document_type": "compiled_governing_snapshot",
                            "relation": "snapshots",
                            "impact_level": "blocking",
                            "freshness_state": "fresh",
                            "reconcile_state": "not_required",
                            "summary": (
                                "Current draft execution consumes the"
                                " compiled governing snapshot, not a"
                                " silent live rewrite of upstream docs."
                            ),
                        },
                    ],
                    "compiled_governing_snapshot": {
                        "snapshot_id": "GSNAP-SPEC-000001",
                        "source_document_ids": ["SPEC-000001", "STRUCT-000001", "SCENES-000001"],
                        "compiled_from_revision_id": "SPEC-000001",
                        "lock_status": "locked",
                        "freshness_state": "fresh",
                        "reconcile_state": "not_required",
                        "stale_reasons": [],
                    },
                    "governing_matrix": {
                        "spec_revision_id": "SPEC-000001",
                        "framework_id": "save-the-cat",
                        "predraft_refs": {
                            "structure_model": {
                                "ref_id": "predraft:structure_model",
                                "ref_type": "predraft_artifact",
                                "label": "Structure model",
                                "artifact_id": "STRUCT-000001",
                                "revision_id": "STRUCT-000001",
                                "summary": "Save the Cat beat scaffold for Archive Siege.",
                                "governance_mode": "locked-upstream",
                                "rights_posture": "owned",
                            }
                        },
                        "structure_obligations": [
                            {
                                "obligation_id": "struct:hook",
                                "category": "structure",
                                "label": "Opening hook must foreground altered records.",
                                "summary": (
                                    "Chapter 1 must establish the"
                                    " archive-forensics problem"
                                    " as the visible engine."
                                ),
                                "source_ref_ids": ["predraft:structure_model"],
                                "expected_signals": [
                                    "altered casualty list",
                                    "archive evidence chain",
                                ],
                            }
                        ],
                        "scene_obligations": [],
                        "cast_obligations": [],
                        "relationship_obligations": [],
                        "world_rule_obligations": [],
                        "runtime_control_obligations": [
                            {
                                "ref_id": "runtime:genre_bundle",
                                "ref_type": "runtime_control",
                                "label": "Psychological thriller genre bundle",
                                "artifact_id": "GB-THRILLER-PSYCHOLOGICAL-V1",
                                "revision_id": "GB-THRILLER-PSYCHOLOGICAL-V1",
                                "summary": "Commercial suspense and paranoia posture.",
                                "governance_mode": "active",
                                "rights_posture": "owned",
                            }
                        ],
                        "editorial_posture": {
                            "revision_priorities": ["developmental", "continuity", "line"],
                            "export_posture": {
                                "working_bundle_scope": "project",
                                "release_bundle_scope": "release",
                            },
                        },
                    },
                    "planning_row_id": "PLAN-SPEC-000001-001",
                    "planning_snapshot": {
                        "structure_role": "Hook",
                        "pov": "Mara Vale",
                        "target_words": 7600,
                    },
                    "runtime_controls_snapshot": {
                        "genre_bundle_id": "GB-THRILLER-PSYCHOLOGICAL-V1",
                        "style_preset_id": "SP-SUSPENSE-CLIPPED-V1",
                        "selected_packs": {"voice_pack_id": "VP-CMD-SIEGE-CAPTAIN-V1"},
                        "control_notes": ["Rights-unknown packs remain abstraction-only."],
                    },
                    "trace_metadata": {
                        "framework_id": "save-the-cat",
                        "planning_mode": "locked-spec-driven",
                    },
                    "manuscript_html": (
                        "<p>Mara preserved the altered" " casualty list before dawn.</p>"
                    ),
                    "manuscript_revision_ids": ["MANU-000001"],
                    "chapter_brief": {
                        "document_id": "BRIEF-CHPK-ARCHIVE-001",
                        "document_type": "chapter_brief",
                        "planning_row_id": "PLAN-SPEC-000001-001",
                        "governed_by_spec_revision_id": "SPEC-000001",
                        "planning_snapshot": {
                            "structure_role": "Hook",
                            "pov": "Mara Vale",
                            "target_words": 7600,
                        },
                        "governing_matrix": {
                            "spec_revision_id": "SPEC-000001",
                            "framework_id": "save-the-cat",
                            "predraft_refs": {},
                            "structure_obligations": [],
                            "scene_obligations": [],
                            "cast_obligations": [],
                            "relationship_obligations": [],
                            "world_rule_obligations": [],
                            "runtime_control_obligations": [],
                            "editorial_posture": {},
                        },
                        "governance": {
                            "lifecycle_state": "active",
                            "review_state": "approved",
                            "governing_state": "governing",
                            "freshness_state": "fresh",
                            "readiness_state": "passed",
                            "reconcile_state": "not_required",
                            "export_state": "ready",
                            "compatibility_fields": {
                                "queue_state": "approved",
                                "approval_status": "approved",
                            },
                            "notes": [
                                (
                                    "The chapter brief remains the governed"
                                    " execution plan for the paired"
                                    " prose draft."
                                )
                            ],
                        },
                        "dependencies": [],
                        "summary": "Governed execution brief for Archive Siege Chapter 1.",
                    },
                    "chapter_draft": {
                        "document_id": "MANU-000001",
                        "document_type": "chapter_draft",
                        "manuscript_html": (
                            "<p>Mara preserved the altered" " casualty list before dawn.</p>"
                        ),
                        "manuscript_revision_ids": ["MANU-000001"],
                        "governance": {
                            "lifecycle_state": "active",
                            "review_state": "approved",
                            "governing_state": "governing",
                            "freshness_state": "fresh",
                            "readiness_state": "passed",
                            "reconcile_state": "not_required",
                            "export_state": "ready",
                            "compatibility_fields": {"manuscript_revision_ids": "MANU-000001"},
                            "notes": [
                                (
                                    "The chapter draft is the prose"
                                    " manuscript paired to the governed"
                                    " chapter brief."
                                )
                            ],
                        },
                        "dependencies": [],
                        "summary": "Paired prose manuscript for Archive Siege Chapter 1.",
                    },
                    "continuity_proposals": [
                        {
                            "proposal_id": "CPROP-CHPK-ARCHIVE-001-001",
                            "label": "Knowledge update 1",
                            "entry_type": "knowledge",
                            "entity_id": "CHAR-000001",
                            "key": "ch-archive-001-evidence",
                            "value": "Mara preserves the altered casualty list.",
                            "scene_ref": "SCENE-CH-ARCHIVE-001",
                            "chapter_ref": "CH-ARCHIVE-001",
                            "status": "committed",
                            "source_refs": ["predraft:structure_model", "predraft:scene_plan"],
                            "impacted_refs": ["cast:CHAR-000001", "world:ledger-custody"],
                            "upstream_rationale": (
                                "The opening hook must preserve"
                                " the evidence-chain trigger event."
                            ),
                            "ledger_effect_preview": (
                                "Adds a knowledge entry tying Mara"
                                " to the first preserved record."
                            ),
                        }
                    ],
                    "qa_gate_results": [
                        {
                            "gate_id": "chapter-plan-alignment",
                            "label": "Chapter-plan alignment",
                            "status": "pass",
                            "severity": "medium",
                            "notes": "Current draft makes the opening hook legible.",
                            "remediation": "",
                            "blocking": True,
                            "source_refs": ["predraft:structure_model", "predraft:scene_plan"],
                            "expected_signals": [
                                "opening hook",
                                "altered records",
                                "archive evidence chain",
                            ],
                            "observed_signals": ["altered casualty list", "archive evidence chain"],
                            "decision_basis": (
                                "Expected structural and scene signals" " are present in the draft."
                            ),
                            "failed_obligations": [],
                        }
                    ],
                    "revision_tasks": [
                        {
                            "task_id": "RTASK-CHPK-ARCHIVE-001-001",
                            "lane": "developmental",
                            "status": "completed",
                            "title": "Sharpen archive-forensics hook",
                            "description": "Keep the archive engine visible in the opening beats.",
                            "source_gate_id": "chapter-plan-alignment",
                            "proposed_fix": (
                                "Move the altered casualty-list discovery"
                                " into the opening paragraph."
                            ),
                            "accepted_changes": ["Moved the evidence discovery beat earlier."],
                            "rejected_changes": [],
                            "manuscript_revision_ids": ["MANU-000001"],
                            "regression_notes": [],
                            "source_refs": ["predraft:structure_model"],
                            "failed_gate_ids": ["chapter-plan-alignment"],
                            "closure_requirements": ["Keep the hook visible on page one."],
                            "closure_evidence": [
                                "Opening paragraph now centers the altered casualty list."
                            ],
                            "resolved_obligation_ids": ["struct:hook"],
                        }
                    ],
                    "revision_lane_summary": [
                        {
                            "lane": "developmental",
                            "open_count": 0,
                            "completed_count": 1,
                            "rejected_count": 0,
                        }
                    ],
                    "blocking_reasons": [],
                    "regeneration_budget": 2,
                    "regeneration_used": 0,
                    "state_history": [
                        {
                            "state": "planned",
                            "changed_at": "2026-03-27T12:00:00+00:00",
                            "note": "Bootstrapped from approved planning.",
                        },
                        {
                            "state": "approved",
                            "changed_at": "2026-03-27T12:30:00+00:00",
                            "note": "Continuity and QA resolved.",
                        },
                    ],
                }
            ],
        },
    )

    metadata: BaseMetadata
    packet_id: StableId
    chapter_id: StableId
    chapter_number: int
    title: str
    mode_metadata: ModeMetadata | None = None
    governance: GovernanceStateSnapshot | None = None
    dependencies: list[DocumentDependency] = Field(default_factory=list)
    compiled_governing_snapshot: CompiledGoverningSnapshot | None = None
    queue_state: Literal[
        "planned",
        "ready_to_draft",
        "drafting",
        "continuity_review",
        "qa_blocked",
        "revision_required",
        "approved",
    ]
    approval_status: Literal["pending", "approved", "rejected"]
    spec_id: StableId
    spec_revision_id: StableId
    governed_by_spec_revision_id: StableId | None = None
    governing_matrix: GoverningMatrix | None = None
    structure_artifact_id: StableId | None = None
    scene_plan_artifact_id: StableId | None = None
    planning_row_id: StableId
    planning_snapshot: dict[str, Any] = Field(default_factory=dict)
    runtime_controls_snapshot: RuntimeControls | None = None
    trace_metadata: dict[str, Any] = Field(default_factory=dict)
    manuscript_html: str = ""
    manuscript_revision_ids: list[str] = Field(default_factory=list)
    chapter_draft_versions: list[ChapterDraftVersionRecord] = Field(default_factory=list)
    active_chapter_draft_version_id: str | None = None
    chapter_freshness_state: Literal["fresh", "impacted", "stale", "conflicting"] = "fresh"
    chapter_brief: ChapterBriefDocument | None = None
    chapter_draft: ChapterDraftDocument | None = None
    continuity_proposals: list[ContinuityProposal] = Field(default_factory=list)
    qa_gate_results: list[ChapterQaGate] = Field(default_factory=list)
    revision_tasks: list[RevisionTaskArtifact] = Field(default_factory=list)
    revision_lane_summary: list[RevisionLaneSummary] = Field(default_factory=list)
    blocking_reasons: list[str] = Field(default_factory=list)
    plan_specificity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    regeneration_budget: int = Field(default=2, ge=0)
    regeneration_used: int = Field(default=0, ge=0)
    state_history: list[ChapterPacketStateEvent] = Field(default_factory=list)


class SpecFieldChange(BaseModel):
    """A requested change to a locked spec field."""

    model_config = ConfigDict(extra="forbid")

    field_path: str
    current_value: Any = None
    requested_value: Any = None
    rationale: str = ""


class SpecChangeRequest(BaseModel):
    """Archive Siege-scoped change request required for locked-spec edits."""

    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    request_id: StableId
    target_spec_id: StableId
    current_spec_revision_id: StableId
    approval_status: Literal["pending", "approved", "rejected"]
    rationale: str
    requested_changes: list[SpecFieldChange]
    downstream_impact: list[str]


# ---------------------------------------------------------------------------
# Composition infrastructure — first-class schema entities for AI chapter
# composition (ADR 0003, docs 13-15).  These are canonical persisted records
# and must be treated as schema-authoritative under ADR 0002.
# ---------------------------------------------------------------------------


class CompositionSnapshotRecord(BaseModel):
    """Immutable snapshot of upstream document versions captured at compose initiation.

    A snapshot is created automatically when a composition run is initiated from
    Planning Studio.  It captures the Blueprint revision, planning-packet revision,
    workflow mode, and pack references that were current at that moment.  Subsequent
    upstream changes do not modify existing snapshots; they make chapter drafts stale.
    """

    model_config = ConfigDict(extra="forbid")

    document_type: Literal["composition_snapshot"] = "composition_snapshot"
    snapshot_id: str = Field(description="Stable snapshot identifier.")
    project_id: str = Field(description="Project this snapshot belongs to.")
    snapshot_scope: Literal["chapter", "project"] = Field(
        default="chapter",
        description="Whether this snapshot captures one chapter or a project-scoped batch.",
    )
    chapter_id: str | None = Field(
        default=None, description="Target chapter for chapter-scoped snapshots."
    )
    target_chapter_ids: list[str] = Field(
        default_factory=list,
        description="Target chapters for project-scoped batch snapshots.",
    )
    target_packet_ids: list[str] = Field(
        default_factory=list,
        description="Target packets for project-scoped batch snapshots.",
    )
    created_at: str = Field(description="ISO 8601 creation timestamp.")
    initiated_by: str = Field(description="Surface that triggered the snapshot.")
    blueprint_revision_id: str | None = Field(
        default=None, description="Blueprint revision captured at snapshot time."
    )
    planning_packet_revision_id: str | None = Field(
        default=None, description="Chapter packet revision captured at snapshot time."
    )
    workflow_mode: str | None = Field(
        default=None, description="Active workflow mode at snapshot time."
    )
    pack_references: dict[str, str] = Field(
        default_factory=dict,
        description="Pack IDs selected at snapshot time, keyed by pack family.",
    )
    upstream_versions: dict[str, str] = Field(
        default_factory=dict,
        description=(
            "Flattened downstream-driving upstream version map captured at snapshot time. "
            "Used for durable stale-state classification."
        ),
    )
    description: str = Field(default="", description="Optional human-readable description.")


class CompositionRunRecord(BaseModel):
    """Record of one composition run invocation (operation family 2: Chapter Composition).

    A composition run is initiated by the writer through the Planning Studio compose
    action.  Every run has a snapshot, an operation receipt, and — on success — a
    resulting chapter draft version.  Runs are immutable once terminated.

    Lifecycle states: queued → running → succeeded | failed | cancelled.
    The serial (first-pass) backbone immediately transitions to a terminal state
    (succeeded or failed) without persisting intermediate queued/running states.
    """

    model_config = ConfigDict(extra="forbid")

    document_type: Literal["composition_run"] = "composition_run"
    run_id: str = Field(description="Stable run identifier.")
    snapshot_id: str = Field(description="Composition snapshot this run was executed against.")
    project_id: str = Field(description="Project this run belongs to.")
    chapter_id: str = Field(description="Target chapter for this run.")
    packet_id: str | None = Field(
        default=None, description="Chapter packet identifier (compatibility mirror)."
    )
    operation_family: Literal["chapter_composition", "chapter_refresh"] = Field(
        default="chapter_composition",
        description="AI operation family (ADR 0003 families 2 and 3).",
    )
    status: Literal["queued", "running", "succeeded", "failed", "cancelled"] = Field(
        description="Run lifecycle status."
    )
    version_id: str | None = Field(
        default=None,
        description=(
            "Resulting chapter draft version ID (populated on success). "
            "This is the canonical stable identifier used by Writing Studio."
        ),
    )
    operation_receipt_id: str = Field(description="Associated operation receipt identifier.")
    initiated_at: str = Field(description="ISO 8601 initiation timestamp.")
    completed_at: str | None = Field(
        default=None, description="ISO 8601 completion timestamp (null until terminal)."
    )
    error: str | None = Field(default=None, description="Error detail if run failed.")
    writing_studio_path: str | None = Field(
        default=None,
        description=(
            "Deep-link path into Writing Studio for the composed chapter version. "
            "Populated on success."
        ),
    )


class BatchRefreshRunRecord(BaseModel):
    """Durable parent record for one multi-chapter Flow Through refresh run."""

    model_config = ConfigDict(extra="forbid")

    document_type: Literal["batch_refresh_run"] = "batch_refresh_run"
    run_id: str = Field(description="Stable batch refresh run identifier.")
    snapshot_id: str | None = Field(
        default=None, description="Project-scoped composition snapshot for this batch run."
    )
    project_id: str = Field(description="Project this batch run belongs to.")
    operation_family: Literal["batch_chapter_refresh"] = Field(
        default="batch_chapter_refresh",
        description="Parent operation family for multi-chapter refresh runs.",
    )
    status: Literal[
        "queued",
        "running",
        "succeeded",
        "failed",
        "cancelled",
        "partially_succeeded",
        "committed_pending_finalization",
    ] = Field(description="Parent batch run lifecycle status.")
    initiated_at: str = Field(description="ISO 8601 initiation timestamp.")
    completed_at: str | None = Field(
        default=None, description="ISO 8601 completion timestamp (null until terminal)."
    )
    requested_chapter_ids: list[str] = Field(
        default_factory=list,
        description="Requested target chapters in writer-selected order.",
    )
    requested_packet_ids: list[str] = Field(
        default_factory=list,
        description="Requested target packets in writer-selected order (when known).",
    )
    target_ids: list[str] = Field(
        default_factory=list,
        description="Durable per-target record IDs in requested order.",
    )
    target_count: int = Field(description="Total requested targets.")
    succeeded_count: int = Field(description="Number of targets that succeeded.")
    failed_count: int = Field(description="Number of targets that failed.")
    successful_targets: list[str] = Field(
        default_factory=list,
        description="Chapter IDs for successful targets.",
    )
    failed_targets: list[str] = Field(
        default_factory=list,
        description="Chapter IDs for failed targets.",
    )
    writing_studio_path: str | None = Field(
        default=None,
        description="Writing Studio entry path for the first successful target, when available.",
    )


class BatchRefreshTargetRecord(BaseModel):
    """Durable per-target truth for one chapter inside a batch refresh parent run."""

    model_config = ConfigDict(extra="forbid")

    document_type: Literal["batch_refresh_target"] = "batch_refresh_target"
    target_id: str = Field(description="Stable batch-refresh target identifier.")
    run_id: str = Field(description="Parent batch refresh run identifier.")
    project_id: str = Field(description="Project this target belongs to.")
    requested_order_index: int = Field(
        description="Zero-based position of this target in the requested target order."
    )
    chapter_id: str = Field(description="Target chapter identifier.")
    packet_id: str | None = Field(default=None, description="Target packet identifier.")
    status: Literal[
        "queued",
        "running",
        "succeeded",
        "failed",
        "cancelled",
        "committed_pending_finalization",
    ] = Field(description="Per-target run status.")
    version_id: str | None = Field(
        default=None, description="Committed chapter version ID for successful targets."
    )
    operation_receipt_id: str | None = Field(
        default=None, description="Durable operation receipt ID for successful targets."
    )
    prior_version_id: str | None = Field(
        default=None, description="Version ID replaced by refresh, when known."
    )
    compare_version_id: str | None = Field(
        default=None, description="Version ID to use as compare baseline for review."
    )
    writing_studio_path: str | None = Field(
        default=None, description="Writing Studio deep-link for this target, when available."
    )
    error: str | None = Field(default=None, description="Error detail for failed targets.")


class AIOperationReceiptRecord(BaseModel):
    """Immutable record of one AI operation that produced or modified manuscript text.

    Every provenance block with an AI authorship type references exactly one
    operation receipt.  Receipts are retained at minimum for the lifetime of any
    chapter draft version that references them.
    """

    model_config = ConfigDict(extra="forbid")

    document_type: Literal["ai_operation_receipt"] = "ai_operation_receipt"
    receipt_id: str = Field(description="Stable receipt identifier.")
    operation_family: Literal[
        "chapter_composition",
        "chapter_refresh",
        "align_and_rewrite",
        "insert_and_adapt",
        "audit_and_diagnose",
        "generate_next_options",
        "planning_acceleration",
    ] = Field(description="AI operation family (ADR 0003).")
    run_id: str | None = Field(
        default=None,
        description="Parent composition run ID (families 2 and 3 only).",
    )
    project_id: str = Field(description="Project this receipt belongs to.")
    chapter_id: str = Field(description="Target chapter.")
    version_id: str | None = Field(
        default=None,
        description="Resulting chapter draft version ID (populated on success).",
    )
    initiating_writer: str = Field(description="Surface or identity that initiated the operation.")
    initiated_at: str = Field(description="ISO 8601 initiation timestamp.")
    completed_at: str | None = Field(
        default=None,
        description="ISO 8601 completion timestamp (null until the receipt is terminal).",
    )
    status: Literal["running", "succeeded", "failed", "cancelled", "rejected_by_writer"] = Field(
        description="Operation status (running or terminal)."
    )
    model_provider: str = Field(description="AI model provider identifier.")
    model_name: str = Field(description="AI model name or local engine identifier.")
    prompt_version_id: str = Field(description="Prompt template version used.")
    pack_references: dict[str, str] = Field(
        default_factory=dict,
        description="Pack IDs that contributed to the operation, keyed by pack family.",
    )
    error: str | None = Field(default=None, description="Error detail if operation failed.")
    prior_version_id: str | None = Field(
        default=None,
        description=(
            "Chapter draft version replaced by this operation "
            "(populated for chapter_refresh family only)."
        ),
    )


class ManuscriptProvenanceBlockRecord(BaseModel):
    """Immutable record associating a range of manuscript text with authorship and origin.

    Provenance blocks are the foundation of manuscript honesty: they allow the system
    to distinguish human-authored prose from AI-generated prose within the same chapter
    draft, to enable Flow Through stale detection, and to support compare-and-revert.

    First-pass granularity is chapter-level for full AI composition runs.
    Block-level and span-level granularity are supported by the data model for future use.
    """

    model_config = ConfigDict(extra="forbid")

    document_type: Literal["manuscript_provenance_block"] = "manuscript_provenance_block"
    block_id: str = Field(description="Stable provenance block identifier.")
    version_id: str = Field(description="Chapter draft version this block covers.")
    chapter_id: str = Field(description="Target chapter.")
    project_id: str = Field(description="Project this block belongs to.")
    authorship_type: Literal[
        "human_authored",
        "ai_generated",
        "ai_inserted",
        "ai_rewritten",
        "ai_repair_suggestion",
        "ai_option",
    ] = Field(description="Canonical authorship type (doc 15 section 3).")
    granularity: Literal["chapter", "block", "span"] = Field(
        default="chapter",
        description="Granularity level of this provenance block.",
    )
    operation_receipt_id: str | None = Field(
        default=None,
        description="Operation receipt that produced this text (required for AI authorship types).",
    )
    operation_family: Literal[
        "chapter_composition",
        "chapter_refresh",
        "batch_chapter_refresh",
        "manual_authoring",
        "unknown",
    ] = Field(
        default="unknown",
        description="Operation family associated with this provenance record.",
    )
    composition_run_id: str | None = Field(
        default=None,
        description="Composition run ID (for ai_generated and ai_refresh authorship types).",
    )
    composition_snapshot_id: str | None = Field(
        default=None,
        description="Composition snapshot ID (for ai_generated and ai_refresh authorship types).",
    )
    pack_references: dict[str, str] = Field(
        default_factory=dict,
        description="Pack IDs that contributed to this text, keyed by pack family.",
    )
    created_at: str = Field(description="ISO 8601 creation timestamp.")
    commit_state: Literal["pending_commit", "committed", "commit_failed"] = Field(
        default="committed",
        description=(
            "Whether this provenance block is only staged for a not-yet-committed "
            "chapter version, fully committed, or retained as a truthful failed "
            "commit artifact."
        ),
    )
    source_version_id: str | None = Field(
        default=None,
        description="Source version ID when this block derives from upstream manuscript content.",
    )
    source_segment_id: str | None = Field(
        default=None,
        description="Source segment ID when this block derives from upstream manuscript content.",
    )
    target_version_id: str | None = Field(
        default=None,
        description="Target version ID for this persisted provenance result.",
    )
    target_segment_id: str | None = Field(
        default=None,
        description="Target segment ID for this persisted provenance result.",
    )
    segment: ManuscriptSegmentReferenceRecord | None = Field(
        default=None,
        description=(
            "Stable segment reference for block/span granularity records. "
            "Legacy chapter-level records may omit this field."
        ),
    )
    ancestry: list[ManuscriptProvenanceAncestryRecord] = Field(
        default_factory=list,
        description="Explicit ancestry links between source and target segments.",
    )
    migration_state: Literal[
        "not_applicable",
        "migrated",
        "blocked",
        "conflicted",
        "manual_resolution_required",
    ] = Field(
        default="not_applicable",
        description="Manual-edit migration state for this provenance record.",
    )
    conflict_state: Literal["none", "detected", "unresolved", "resolved"] = Field(
        default="none",
        description="Conflict state associated with migration/propagation attempts.",
    )

    @model_validator(mode="after")
    def _validate_segment_linkage(self) -> ManuscriptProvenanceBlockRecord:
        resolved_target_version_id = self.target_version_id or self.version_id
        if self.target_version_id is None:
            self.target_version_id = resolved_target_version_id

        if self.segment is None:
            if self.granularity != "chapter":
                raise ValueError("block/span granularity requires a segment reference.")
            if self.target_segment_id is not None:
                raise ValueError("chapter granularity cannot carry target_segment_id.")
            if self.ancestry:
                raise ValueError("chapter granularity cannot carry segment ancestry.")
            return self

        if self.granularity == "chapter":
            raise ValueError("segment-aware provenance cannot declare chapter granularity.")

        if resolved_target_version_id != self.segment.version_id:
            raise ValueError("target_version_id must match segment.version_id.")

        resolved_target_segment_id = self.target_segment_id or self.segment.segment_id
        if self.target_segment_id is None:
            self.target_segment_id = resolved_target_segment_id
        if resolved_target_segment_id != self.segment.segment_id:
            raise ValueError("target_segment_id must match segment.segment_id.")

        for ancestry_entry in self.ancestry:
            if ancestry_entry.target_version_id != resolved_target_version_id:
                raise ValueError(
                    "ancestry target_version_id must match the provenance target_version_id."
                )
            if ancestry_entry.target_segment_id != resolved_target_segment_id:
                raise ValueError(
                    "ancestry target_segment_id must match the provenance target_segment_id."
                )

        return self


SCHEMA_MODEL_REGISTRY = {
    "seed_packet": SeedPacket,
    "concept_packet": ConceptPacket,
    "research_packet": ResearchPacket,
    "feedback_packet": FeedbackPacket,
    "novel_spec": NovelSpec,
    "continuity_ledger": ContinuityLedger,
    "style_palette": StylePalette,
    "qa_results": QaResults,
    "chapter_outline": ChapterOutline,
    "planning_artifact": PlanningArtifact,
    "chapter_draft": ChapterDraft,
    "draft_bundle": DraftBundle,
    "export_bundle": ExportBundle,
    "revision_log": RevisionLog,
    "chapter_packet": ChapterPacket,
    "spec_change_request": SpecChangeRequest,
    # Phase 5 child documents
    "market_positioning": MarketPositioningDocument,
    "story_structure": StoryStructureDocument,
    "character_document": CharacterDocument,
    "world_setting": WorldSettingDocument,
    "chapter_outline_document": ChapterOutlineDocument,
    "revision_plan": RevisionPlanDocument,
    "revision_pass_brief": RevisionPassBriefDocument,
    # Composition infrastructure
    "composition_snapshot": CompositionSnapshotRecord,
    "composition_run": CompositionRunRecord,
    "batch_refresh_run": BatchRefreshRunRecord,
    "batch_refresh_target": BatchRefreshTargetRecord,
    "ai_operation_receipt": AIOperationReceiptRecord,
    "manuscript_provenance_block": ManuscriptProvenanceBlockRecord,
}
