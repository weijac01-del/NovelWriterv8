"""Shared Pydantic models for the V2 planning-document import system.

Defines the envelope, target-document identity, classification states,
validation results, review artifacts, and import errors used by all
document families.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class PlanningDocumentKind(StrEnum):
    """Supported V2 planning-document families."""

    chapter_packet = "chapter_packet"
    scene_card = "scene_card"
    sequence_notes = "sequence_notes"
    planning_notes = "planning_notes"


class ClassificationState(StrEnum):
    """Result classification after validation."""

    acceptable = "acceptable"
    incomplete = "incomplete"
    ambiguous = "ambiguous"
    malformed = "malformed"


class ResultStatus(StrEnum):
    """External-AI result status inside the envelope."""

    ok = "ok"
    insufficient_source = "insufficient_source"
    conflicted_source = "conflicted_source"


class ImportErrorSeverity(StrEnum):
    """Severity level for import errors."""

    error = "error"
    warning = "warning"
    info = "info"


# ---------------------------------------------------------------------------
# Envelope sub-models
# ---------------------------------------------------------------------------

CONTRACT_VERSION: str = "v2.planning_import.v1"


class TargetDocument(BaseModel):
    """Identity block for the selected planning document."""

    kind: PlanningDocumentKind
    label: str = Field(..., min_length=1)
    template_asset_id: str = Field(..., min_length=1)
    document_id: str = Field(..., min_length=1)


class PlannedScene(BaseModel):
    """One scene entry inside a Chapter Packet ERC."""

    scene_label: str = ""
    pov: str = ""
    scene_job: str = ""
    pressure_source: str = ""
    turn_or_reveal: str = ""
    exit_state: str = ""


class V2Envelope(BaseModel):
    """Shared top-level JSON envelope for all V2 return files."""

    contract_version: Literal["v2.planning_import.v1"] = CONTRACT_VERSION
    target_document: TargetDocument
    result_status: ResultStatus = ResultStatus.ok
    fields: dict[str, Any] = Field(default_factory=dict)
    open_questions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    unmapped_source_material: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Validation / classification models
# ---------------------------------------------------------------------------


class ImportError(BaseModel):
    """One error or warning produced during import validation."""

    error_code: str
    message: str
    field_path: str | None = None
    severity: ImportErrorSeverity = ImportErrorSeverity.error


class ValidationResult(BaseModel):
    """Aggregated validation outcome for a parsed return file."""

    classification: ClassificationState = ClassificationState.malformed
    errors: list[ImportError] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    unmapped_material: list[str] = Field(default_factory=list)


class ReviewArtifact(BaseModel):
    """Data object presented to the user during review-before-commit."""

    target_summary: str = ""
    result_status: str = ""
    parsed_fields: dict[str, Any] = Field(default_factory=dict)
    synthesized_preview: str = ""
    warnings: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    unmapped_source_material: list[str] = Field(default_factory=list)
    validation_failures: list[ImportError] = Field(default_factory=list)
    classification: ClassificationState = ClassificationState.malformed


# ---------------------------------------------------------------------------
# Chapter Packet ERC
# ---------------------------------------------------------------------------


class ChapterPacketERC(BaseModel):
    """External Return Contract for Chapter Packets (spec §13A.2)."""

    title: str = ""
    chapter_job: str = ""
    opening_state: str = ""
    closing_state: str = ""
    irreversible_change: str = ""
    chapter_end_pull: str = ""
    planned_scenes: list[PlannedScene] = Field(default_factory=list)
    chapter_pacing_mix: str = ""
    goal_conflict_chain: str = ""
    continuity_checks: list[str] = Field(default_factory=list)
    writing_studio_emphasis: str = ""


# ---------------------------------------------------------------------------
# Scene Card ERC
# ---------------------------------------------------------------------------


class SceneCardERC(BaseModel):
    """External Return Contract for Scene Cards (spec §13B.2)."""

    title: str = ""
    pov: str = ""
    structure_role: str = ""
    target_words: int | str | None = None
    scene_identity: str = ""
    pressure_conflict: str = ""
    turn_reveal: str = ""
    continuity_handoff: str = ""
    scene_mode_cues: str = ""
    sensory_subtext_cues: str = ""


# ---------------------------------------------------------------------------
# Sectioned-note ERC (Planning Notes / Sequence Notes)
# ---------------------------------------------------------------------------


class PlanningNotesERC(BaseModel):
    """External Return Contract for Planning Notes (spec §13D.2)."""

    note_context: str = ""
    note_content: str = ""
    linked_scope: str = ""
    downstream_action: str = ""
    working_answer: str = ""


class SequenceNotesERC(BaseModel):
    """External Return Contract for Sequence Notes (spec §13C.2)."""

    sequence_scope: str = ""
    ordering_logic: str = ""
    causality_and_escalation: str = ""
    planned_changes: str = ""
    weak_links: str = ""
    redundancy_drag_risks: str = ""
