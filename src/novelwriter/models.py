from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

STABLE_ID_PATTERN = r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$"
VERSION_PATTERN = r"^v\d+\.\d+$"

StableId = Annotated[str, Field(pattern=STABLE_ID_PATTERN)]
VersionString = Annotated[str, Field(pattern=VERSION_PATTERN)]


class ProvenanceSource(str, Enum):
    user = "user"
    generated = "generated"
    imported = "imported"
    web = "web"
    vendor = "vendor"
    other = "other"


class ProvenanceRights(str, Enum):
    public_domain = "public_domain"
    owned = "owned"
    licensed = "licensed"
    unknown = "unknown"
    do_not_use_for_generation = "do_not_use_for_generation"


class ArtifactStatus(str, Enum):
    draft = "draft"
    active = "active"
    locked = "locked"
    superseded = "superseded"
    archived = "archived"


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
    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "Initial seed upload."
                },
                "title": "Snowbound Signal",
                "premise": "A stranded team discovers a signal in the blizzard.",
                "content_summary": "Short outline of the seed story.",
                "themes": ["survival", "trust"],
                "characters": ["Dr. Lane", "Kai"],
                "setting": "Remote research station",
                "source_notes": "Uploaded by user.",
                "extraction_notes": "Themes inferred from synopsis."
            }
        ],
        "forward_compat_notes": "Additional extraction fields may be added for richer seed analysis."
    })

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
    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "Concept derived from seed and topic signals."
                },
                "logline": "A blizzard reveals a hidden signal that could end the mission.",
                "pitch": "Isolation thriller with a scientific mystery.",
                "target_audience": "Adult thriller readers",
                "reader_promise": "Tense survival stakes and a conspiratorial mystery.",
                "trope_bundle": {"must": ["isolated setting"], "prefer": ["found footage"], "avoid": ["aliens"]},
                "differentiation": "Focus on signal decoding, not monster threat.",
                "recommended_style_palette_id": "STYLE-000001",
                "risk_flags": ["claustrophobic content"]
            }
        ],
        "forward_compat_notes": "Scoring fields may be appended as the assessment module matures."
    })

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
    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "Research on arctic stations."
                },
                "research_questions": ["What are typical station layouts?"],
                "sources": [
                    {
                        "title": "Arctic Ops Manual",
                        "source_type": "pdf",
                        "citation": "Internal PDF",
                        "notes": "Used for environment realism."
                    }
                ],
                "key_findings": ["Power failures are common in whiteouts."],
                "citations": ["Arctic Ops Manual"]
            }
        ],
        "forward_compat_notes": "Topic signal scores can be linked here as sources expand."
    })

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
    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "Beta reader notes."
                },
                "feedback_source": "Beta Reader A",
                "feedback_items": [
                    {
                        "category": "pacing",
                        "severity": "medium",
                        "note": "Chapter 2 slows down.",
                        "recommendation": "Tighten exposition."
                    }
                ]
            }
        ],
        "forward_compat_notes": "Structured sentiment metrics may be added."
    })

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


class StyleControls(BaseModel):
    model_config = ConfigDict(extra="forbid")

    palette_id: StableId
    tone: float = Field(ge=0, le=1)
    diction: float = Field(ge=0, le=1)
    rhythm: float = Field(ge=0, le=1)
    narration_distance: float = Field(ge=0, le=1)
    content_intensity: float = Field(ge=0, le=1)
    banned_moves: list[str]


class ContinuityPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    canonical_facts: list[str]
    setup_payoff_pairs: list[str]
    unresolved_threads: list[str]


class NovelSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "Locked Novel Spec."
                },
                "lock_status": "locked",
                "commercial_positioning": {
                    "genre": "Thriller",
                    "subgenre": "Survival",
                    "audience_segment": "Adult",
                    "promise_statement": "A desperate survival mystery.",
                    "trope_bundle": {"must": ["isolated setting"], "prefer": [], "avoid": ["aliens"]},
                    "comps_shape": ["High-tension survival"],
                    "series_strategy": "Standalone"
                },
                "story_architecture": {
                    "beat_model": "3-act",
                    "act_summaries": ["Act 1 setup", "Act 2 escalation", "Act 3 resolution"],
                    "midpoint_turn": "Signal reveals betrayal.",
                    "climax_design": "Signal decoded under whiteout.",
                    "theme_statement": "Trust under pressure.",
                    "twist_budget": 2
                },
                "characters": [
                    {
                        "character_id": "CHAR-000001",
                        "name": "Dr. Lane",
                        "role": "protagonist",
                        "wants": "Get the team home",
                        "needs": "Learn to trust",
                        "wound": "Past betrayal",
                        "arc": "Isolation to collaboration"
                    }
                ],
                "setting_plan": {
                    "setting_overview": "Remote arctic station",
                    "rules": ["Whiteout conditions"],
                    "locations": ["Comms room", "Generator bay"]
                },
                "chapter_plan": {
                    "chapter_count": 24,
                    "target_word_count": 80000,
                    "chapter_targets": ["Hook", "Escalation"],
                    "pov_plan": "Single POV",
                    "cliffhanger_cadence": "Every 3 chapters"
                },
                "style_controls": {
                    "palette_id": "STYLE-000001",
                    "tone": 0.4,
                    "diction": 0.5,
                    "rhythm": 0.6,
                    "narration_distance": 0.5,
                    "content_intensity": 0.4,
                    "banned_moves": ["purple prose"]
                },
                "continuity_plan": {
                    "canonical_facts": ["Storm begins day 3"],
                    "setup_payoff_pairs": ["Signal glitch/payoff decode"],
                    "unresolved_threads": ["Who sent the signal?"]
                },
                "qa_expectations": ["No POV shifts", "Keep intensity under 0.6"]
            }
        ],
        "forward_compat_notes": "Additional submodels may be introduced for deeper planning."
    })

    metadata: BaseMetadata
    lock_status: Literal["locked", "unlocked"]
    commercial_positioning: CommercialPositioning
    story_architecture: StoryArchitecture
    characters: list[CharacterProfile]
    setting_plan: SettingPlan
    chapter_plan: ChapterPlan
    style_controls: StyleControls
    continuity_plan: ContinuityPlan
    qa_expectations: list[str]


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
    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "Continuity ledger for draft."
                },
                "entities": [
                    {
                        "entity_id": "CHAR-000001",
                        "entity_type": "character",
                        "name": "Dr. Lane",
                        "details": "Team lead."
                    }
                ],
                "timeline": [
                    {
                        "event_id": "EVT-000001",
                        "summary": "Signal detected",
                        "chapter_ref": "CH-0001"
                    }
                ],
                "setup_payoff": [
                    {"setup": "Signal glitch", "payoff": "Decoded in climax"}
                ],
                "unresolved_threads": ["Who sent the signal?"]
            }
        ],
        "forward_compat_notes": "Entity relationship graphs may be added later."
    })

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
    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "Clean, tense thriller style."
                },
                "parameters": {
                    "tone": 0.4,
                    "diction": 0.5,
                    "rhythm": 0.6,
                    "narration_distance": 0.5,
                    "content_intensity": 0.4
                },
                "constraints": [
                    {"rule": "Avoid author mimicry", "rationale": "Originality-safe"}
                ],
                "qa_checks": [
                    {"check": "No living-author cues", "expectation": "Pass"}
                ]
            }
        ],
        "forward_compat_notes": "Palette mappings to genre bands may be added."
    })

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
    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "QA results for chapter 1."
                },
                "target_id": "CH-0001",
                "overall_status": "pass",
                "checks": [
                    {
                        "check": "POV consistency",
                        "status": "pass",
                        "severity": "low",
                        "notes": "Single POV maintained.",
                        "remediation": ""
                    }
                ]
            }
        ],
        "forward_compat_notes": "Automated metrics can extend check payloads."
    })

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

    model_config = ConfigDict(extra="forbid", json_schema_extra={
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
                    "summary": "Revision log for spec SPEC-000001."
                },
                "target_id": "SPEC-000001",
                "initial_qa_status": "fail",
                "final_qa_status": "pass",
                "total_passes": 2,
                "total_issues_found": 3,
                "total_issues_resolved": 3,
                "passes": [],
                "revision_complete": True,
                "summary": "All issues resolved in 2 passes."
            }
        ],
        "forward_compat_notes": "May add per-chapter revision granularity."
    })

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


SCHEMA_MODEL_REGISTRY = {
    "seed_packet": SeedPacket,
    "concept_packet": ConceptPacket,
    "research_packet": ResearchPacket,
    "feedback_packet": FeedbackPacket,
    "novel_spec": NovelSpec,
    "continuity_ledger": ContinuityLedger,
    "style_palette": StylePalette,
    "qa_results": QaResults,
    "revision_log": RevisionLog,
}
