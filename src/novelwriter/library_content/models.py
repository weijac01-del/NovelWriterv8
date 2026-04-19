from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SupportStrength(StrEnum):
    high = "high"
    medium = "medium"
    emerging = "emerging"


class DensityGuidance(StrEnum):
    lean = "lean"
    balanced = "balanced"
    layered = "layered"


class RegisterLevel(StrEnum):
    low = "low"
    mid = "mid"
    high = "high"


class SeverityLevel(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class ProvenanceRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str
    rights: Literal["owned"] = "owned"
    method: str
    source_refs: list[str] = Field(min_length=2)
    notes: str


class LinkedConstruct(BaseModel):
    model_config = ConfigDict(extra="forbid")

    family: str
    record_id: str
    relation: str
    rationale: str


class RuntimeUse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    use_case: str
    guidance: str


class EmotionalPressureProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    baseline: str
    escalation_triggers: list[str] = Field(min_length=2)
    release_valves: list[str] = Field(min_length=1)


class SupportTerms(BaseModel):
    model_config = ConfigDict(extra="forbid")

    primary: list[str] = Field(min_length=3)
    secondary: list[str] = Field(min_length=2)


class IdiolectProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    formality: RegisterLevel
    verbosity: RegisterLevel
    directness: RegisterLevel
    metaphor_tendency: RegisterLevel
    hedging_rate: RegisterLevel


class CadenceProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sentence_shape: str
    pause_style: str
    interruption_style: str
    turn_length_bias: str


class LexicalPreferenceProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    preferred_terms: list[str] = Field(min_length=4)
    avoided_terms: list[str] = Field(min_length=2)
    taboo_phrases: list[str] = Field(min_length=2)


class TurnStructure(BaseModel):
    model_config = ConfigDict(extra="forbid")

    setup_move: str
    pressure_move: str
    response_move: str
    follow_through_move: str


class RepairImplication(BaseModel):
    model_config = ConfigDict(extra="forbid")

    downstream_use: str
    failure_if_ignored: str
    repair_guidance: str


class BaseLibraryRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str
    family: str
    record_id: str
    definition: str = Field(min_length=40)
    linked_constructs: list[LinkedConstruct] = Field(min_length=2)
    repair_implication: RepairImplication
    downstream_uses: list[RuntimeUse] = Field(min_length=2)
    support_strength: SupportStrength
    provenance: ProvenanceRecord


class SceneLexiconRecord(BaseLibraryRecord):
    family: Literal["scene_lexicon_pack"]
    scene_family: str
    subtype: str
    environment_type: str
    narrative_function: str
    emotional_pressure_profile: EmotionalPressureProfile
    sensory_channels: list[str] = Field(min_length=3)
    action_affordances: list[str] = Field(min_length=3)
    interaction_affordances: list[str] = Field(min_length=3)
    continuity_risks: list[str] = Field(min_length=2)
    cliche_or_taboo_signals: list[str] = Field(min_length=2)
    genre_overlays: list[str] = Field(default_factory=list)
    time_of_day_bias: str | None = None
    weather_bias: str | None = None
    crowding_profile: str | None = None
    class_or_institutional_signal: str | None = None
    threat_profile: str | None = None
    dialogue_effect: str | None = None
    pacing_effect: str | None = None


class DictionDomainRecord(BaseLibraryRecord):
    family: Literal["diction_pack"]
    domain: str
    subdomain: str
    register_scope: str
    reader_facing_goal: str
    core_terms: list[str] = Field(min_length=5)
    support_terms: list[str] = Field(min_length=4)
    confusable_terms: list[str] = Field(min_length=2)
    terms_to_translate_for_reader: list[str] = Field(min_length=2)
    terms_to_avoid_or_limit: list[str] = Field(min_length=2)
    insider_usage_pattern: list[str] = Field(min_length=3)
    narrator_usage_pattern: list[str] = Field(min_length=3)
    dialogue_usage_pattern: list[str] = Field(min_length=3)
    density_guidance: DensityGuidance
    false_note_signals: list[str] = Field(min_length=2)
    authenticity_rules: list[str] = Field(min_length=2)
    collocations: list[str] = Field(default_factory=list)
    status_markers: list[str] = Field(default_factory=list)
    tone_variants: list[str] = Field(default_factory=list)
    genre_bias: list[str] = Field(default_factory=list)
    historical_or_period_notes: list[str] = Field(default_factory=list)


class VoiceArchetypeRecord(BaseLibraryRecord):
    family: Literal["voice_pack"]
    archetype_label: str
    role_context: str
    idiolect: IdiolectProfile
    cadence_profile: CadenceProfile
    lexical_preferences: LexicalPreferenceProfile
    directness_profile: str
    status_behavior: str
    intimacy_behavior: str
    stress_shift: str
    dialogue_markers: list[str] = Field(min_length=3)
    interiority_markers: list[str] = Field(min_length=3)
    false_note_signals: list[str] = Field(min_length=2)
    humor_profile: str | None = None
    metaphor_tendency: str | None = None
    hedging_profile: str | None = None
    silence_behavior: str | None = None
    interruption_behavior: str | None = None
    genre_overlays: list[str] = Field(default_factory=list)


class PhrasePatternRecord(BaseLibraryRecord):
    family: Literal["phrase_pattern_pack"]
    pattern_family: str
    scene_use_case: str
    relational_dynamic: str
    abstract_shape: str
    turn_structure: TurnStructure
    pressure_vector: str
    resolution_or_nonresolution_shape: str
    allowed_variations: list[str] = Field(min_length=3)
    forbidden_forms: list[str] = Field(min_length=2)
    negative_indicators: list[str] = Field(min_length=2)
    originality_rules: list[str] = Field(min_length=2)
    tempo_bias: str | None = None
    dominance_bias: str | None = None
    disclosure_bias: str | None = None
    conflict_intensity_band: str | None = None
    nonverbal_pairings: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _validate_phrase_pattern_contract(self) -> PhrasePatternRecord:
        if len([segment for segment in self.abstract_shape.split("->") if segment.strip()]) < 4:
            raise ValueError("abstract_shape must contain at least four move stages.")
        if len(self.pressure_vector.split()) < 5:
            raise ValueError("pressure_vector must be specific enough for operational use.")
        if len(self.resolution_or_nonresolution_shape.split()) < 6:
            raise ValueError(
                "resolution_or_nonresolution_shape must describe a usable outcome or nonresolution."
            )
        if len(self.scene_use_case.split()) < 2:
            raise ValueError("scene_use_case must name a real scenario bucket.")
        if len(self.relational_dynamic.split()) < 5:
            raise ValueError("relational_dynamic is too thin for phrase_pattern_pack.")
        for field_name, value in (
            ("turn_structure.setup_move", self.turn_structure.setup_move),
            ("turn_structure.pressure_move", self.turn_structure.pressure_move),
            ("turn_structure.response_move", self.turn_structure.response_move),
            ("turn_structure.follow_through_move", self.turn_structure.follow_through_move),
        ):
            if len(value.split()) < 5:
                raise ValueError(f"{field_name} is too thin for phrase_pattern_pack.")
        for field_name, values, min_words in (
            ("allowed_variations", self.allowed_variations, 4),
            ("forbidden_forms", self.forbidden_forms, 3),
            ("negative_indicators", self.negative_indicators, 4),
            ("originality_rules", self.originality_rules, 5),
        ):
            for value in values:
                if len(value.split()) < min_words:
                    raise ValueError(f"{field_name} entries must be operationally specific.")
        if self.nonverbal_pairings and any(
            len(item.split()) < 2 for item in self.nonverbal_pairings
        ):
            raise ValueError(
                "nonverbal_pairings entries must be meaningful pairings, not single labels."
            )
        forbidden_quote_chars = {'"', "“", "”"}
        for field_name, value in (
            ("abstract_shape", self.abstract_shape),
            ("pressure_vector", self.pressure_vector),
            ("resolution_or_nonresolution_shape", self.resolution_or_nonresolution_shape),
        ):
            if any(char in value for char in forbidden_quote_chars):
                raise ValueError(
                    f"{field_name} must remain abstraction-safe and cannot contain quotations."
                )
        return self


class RepairPrecedentRecord(BaseLibraryRecord):
    family: Literal["repair_precedents"]
    defect_category: str
    severity: SeverityLevel
    likely_cause: str
    detection_signals: list[str] = Field(min_length=3)
    scope_of_damage: str
    repair_strategy: str
    repair_steps: list[str] = Field(min_length=3)
    when_surgical_fix_is_enough: str
    when_regeneration_is_required: str
    continuity_risks: list[str] = Field(min_length=2)
    validation_checks: list[str] = Field(min_length=3)
    escalation_rule: str
    genre_specific_notes: list[str] = Field(default_factory=list)
    voice_specific_notes: list[str] = Field(default_factory=list)
    scene_specific_notes: list[str] = Field(default_factory=list)
    human_review_trigger: str | None = None


LibraryRecord = (
    SceneLexiconRecord
    | DictionDomainRecord
    | VoiceArchetypeRecord
    | PhrasePatternRecord
    | RepairPrecedentRecord
)


class RuntimeOptionRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str
    family: str
    record_id: str
    label: str
    summary: str
    selection_cues: list[str] = Field(min_length=3)
    coverage_bucket: str
    support_strength: SupportStrength
    provenance: ProvenanceRecord
    downstream_uses: list[str] = Field(min_length=2)
    source_record_path: str


class RuntimeOptionEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    label: str
    summary: str
    provenance: dict[str, str | None]
    gating_status: str
    source_path: str


class RuntimeOptionFamilyRegistry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    family: str
    promoted: bool
    default_record_id: str
    records: list[RuntimeOptionEntry] = Field(min_length=1)


class RichnessScore(BaseModel):
    model_config = ConfigDict(extra="forbid")

    record_count: int
    record_thickness: int
    variety: int
    machine_usability: int
    downstream_impact: int
    total: int


class FamilyValidationReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    family: str
    required_minimum: int
    record_count: int
    passed: bool
    promoted: bool
    default_record_id: str | None = None
    coverage: dict[str, int]
    score: RichnessScore
    output_paths: list[str] = Field(default_factory=list)
    failure_reasons: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_total_scores(self) -> FamilyValidationReport:
        if self.score.total != (
            self.score.record_count
            + self.score.record_thickness
            + self.score.variety
            + self.score.machine_usability
            + self.score.downstream_impact
        ):
            raise ValueError("Richness score total must equal the sum of component scores.")
        return self


class PromotionManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: str
    generated_by: str
    families: list[str]
    family_reports: list[FamilyValidationReport]
    runtime_option_ingestion: dict[str, object]
