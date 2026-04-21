"""Priority-4 artifact models: context, scene, eval, checkpoint, repair, provider, commercial."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from novelwriter.models import BaseMetadata, StableId

# ---------------------------------------------------------------------------
# Program A – Context Engineering
# ---------------------------------------------------------------------------


class ContextSource(StrEnum):
    canonical = "canonical"
    dynamic = "dynamic"
    chapter_local = "chapter_local"
    scene_local = "scene_local"
    continuity = "continuity"
    obligations = "obligations"
    style = "style"
    editorial = "editorial"
    prior_failures = "prior_failures"
    compressed_history = "compressed_history"
    retrieved = "retrieved"
    corpus_window = "corpus_window"


class ContextEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: ContextSource
    artifact_id: str
    content_key: str
    priority: Annotated[int, Field(ge=0, le=10)]
    token_estimate: int
    compressed: bool = False
    rationale: str


class ContextBundle(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    task_type: str
    context_budget: int
    entries: list[ContextEntry]
    total_tokens_estimated: int
    assembly_strategy: str
    assembled_at: str  # ISO datetime string


class MemorySummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    source_artifact_ids: list[str]
    compression_ratio: float
    summary_text: str
    preserved_commitments: list[str]
    preserved_constraints: list[str]
    unresolved_issues: list[str]


class NarrativeObligation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    obligation_id: str
    type: str
    description: str
    introduced_in: str
    expected_resolution: str
    resolved: bool = False


class NarrativeObligationSet(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    obligations: list[NarrativeObligation]
    fulfillment_rate: float = Field(ge=0.0, le=1.0)


class DriftRiskProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    target_artifact_id: str
    risk_dimensions: dict[str, float]
    overall_risk: float = Field(ge=0.0, le=1.0)
    mitigation_notes: list[str]


class RetrievalTrace(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str
    retrieved_ids: list[str]
    scores: list[float]
    strategy: str


class ContextAssemblyReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    bundle_id: str
    task_type: str
    sources_considered: int
    sources_included: int
    tokens_budget: int
    tokens_used: int
    compression_applied: bool
    retrieval_traces: list[RetrievalTrace]


# ---------------------------------------------------------------------------
# Program C – Scene / Arc Generation
# ---------------------------------------------------------------------------


class SceneObjective(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: str
    description: str
    achieved: bool = False


class ScenePacket(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    arc_id: str
    chapter_id: str
    scene_number: int
    scene_objectives: list[SceneObjective]
    pov_character: str
    setting_snapshot: str
    emotional_state_in: str
    emotional_state_out: str
    conflict_type: str
    information_revealed: list[str]
    pacing_notes: str
    word_count_target: int


class SceneDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    scene_packet_id: str
    draft_text: str
    word_count: int
    provider_used: str
    generation_timestamp: str
    quality_flags: list[str]


class ArcPacket(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    arc_number: int
    arc_title: str
    arc_summary: str
    chapter_ids: list[str]
    arc_goals: list[str]
    arc_tensions: list[str]
    arc_resolution: str
    setup_payoffs: list[str]


class AssemblyReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    chapter_id: str
    scene_ids: list[str]
    assembly_strategy: str
    total_word_count: int
    seam_quality: Literal["smooth", "rough", "flagged"]
    notes: str


class RevelationLedger(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    chapter_id: str
    revelations: list[dict]


class BeatCoverageReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    spec_id: StableId
    beats_planned: list[str]
    beats_covered: list[str]
    beats_missing: list[str]
    coverage_rate: float = Field(ge=0.0, le=1.0)


class BeatPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    scene_id: str
    beats: list[dict]  # Each beat: {beat_id, type, description, target_emotion, word_budget}
    total_word_budget: int
    pacing_strategy: str


class RevealPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    spec_id: str
    reveals: list[dict]  # Each: {reveal_id, content, planned_scene, actual_scene, status}
    total_reveals: int
    reveals_delivered: int
    reveals_pending: int


class SetupPayoffRegistry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    spec_id: str
    entries: list[
        dict
    ]  # Each: {entry_id, setup_text, payoff_text, setup_scene, payoff_scene, status}
    total_setups: int
    resolved_count: int
    dangling_count: int


# ---------------------------------------------------------------------------
# Program D – Evaluation
# ---------------------------------------------------------------------------


class EvalFamily(StrEnum):
    narrative_consistency = "narrative_consistency"
    contradiction_detection = "contradiction_detection"
    continuity_integrity = "continuity_integrity"
    obligation_fulfillment = "obligation_fulfillment"
    pacing = "pacing"
    voice_style_drift = "voice_style_drift"
    pov_consistency = "pov_consistency"
    character_coherence = "character_coherence"
    chapter_effectiveness = "chapter_effectiveness"
    arc_progression = "arc_progression"
    commercial_positioning = "commercial_positioning"
    originality = "originality"
    structure_quality = "structure_quality"
    reveal_timing = "reveal_timing"
    prose_issues = "prose_issues"
    repetition = "repetition"
    novelty_cliche = "novelty_cliche"
    plan_following = "plan_following"


class EvalSeverity(StrEnum):
    info = "info"
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class EvalIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    issue_id: str
    family: EvalFamily
    severity: EvalSeverity
    description: str
    evidence: str
    location_ref: str
    repair_hint: str


class EvalResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    target_id: str
    evaluator_id: str
    family: EvalFamily
    score: float = Field(ge=0.0, le=1.0)
    pass_threshold: float = Field(ge=0.0, le=1.0)
    passed: bool
    issues: list[EvalIssue]
    evaluation_timestamp: str


class EvalReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    run_id: str
    target_id: str
    evaluator_results: list[EvalResult]
    overall_score: float = Field(ge=0.0, le=1.0)
    overall_passed: bool
    issue_count_by_severity: dict[str, int]
    repair_recommendations: list[str]


class BenchmarkScenario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_id: str
    name: str
    description: str
    stress_type: str
    fixture_path: str
    expected_issues: list[str]
    expected_families: list[str]


class BenchmarkRun(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    scenario_ids: list[str]
    provider_id: str
    results: list[EvalReport]
    aggregate_score: float
    passed_count: int
    failed_count: int


# ---------------------------------------------------------------------------
# Program E – Checkpointing
# ---------------------------------------------------------------------------


class StepStatus(StrEnum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"
    skipped = "skipped"


class StepRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step_id: str
    step_type: str
    status: StepStatus
    started_at: str | None = None
    completed_at: str | None = None
    duration_seconds: float | None = None
    input_artifact_ids: list[str] = Field(default_factory=list)
    output_artifact_ids: list[str] = Field(default_factory=list)
    provider_used: str | None = None
    token_count: int | None = None
    cost_estimate: float | None = None
    error_message: str | None = None
    human_approval_required: bool = False
    preferred_provider: str | None = Field(
        default=None,
        description="The provider preference from step definition, if any.",
    )
    provider_fallback_occurred: bool = Field(
        default=False,
        description="True if preferred provider was unavailable and task-based routing was used.",
    )


class CheckpointState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    checkpoint_id: str
    run_id: str
    project_id: str
    created_at: str
    step_records: list[StepRecord] = Field(default_factory=list)
    current_step: str | None = None
    graph_state: dict = Field(default_factory=dict)
    resume_from: str | None = None


class RunTrace(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    run_id: str
    project_id: str
    pipeline_version: str
    provider_id: str
    started_at: str
    completed_at: str | None = None
    steps: list[StepRecord] = Field(default_factory=list)
    total_tokens: int = 0
    total_cost_estimate: float = 0.0
    success: bool = False
    failure_step: str | None = None


# ---------------------------------------------------------------------------
# Program F – Repair
# ---------------------------------------------------------------------------


class RepairStrategy(StrEnum):
    regenerate_scene = "regenerate_scene"
    patch_continuity = "patch_continuity"
    rewrite_ending = "rewrite_ending"
    fix_contradiction = "fix_contradiction"
    repair_pov = "repair_pov"
    fix_reveal_timing = "fix_reveal_timing"
    rewrite_chapter_packet = "rewrite_chapter_packet"
    escalate_human = "escalate_human"


class IssueCluster(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cluster_id: str
    issues: list[EvalIssue]
    root_cause: str
    affected_artifacts: list[str]


class BlastRadiusEstimate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    affected_scenes: list[str]
    affected_chapters: list[str]
    downstream_artifacts: list[str]
    estimated_regen_tokens: int
    risk_level: Literal["low", "medium", "high"]


class CandidateFixSet(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cluster_id: str
    strategies: list[RepairStrategy]
    recommended_strategy: RepairStrategy
    rationale: str


class RepairPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    eval_report_id: str
    issue_clusters: list[IssueCluster]
    candidate_fixes: list[CandidateFixSet]
    blast_radius: BlastRadiusEstimate
    approved: bool = False
    approved_by: str | None = None


class RepairExecutionReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    repair_plan_id: str
    steps_executed: list[StepRecord]
    issues_resolved: list[str]
    issues_unresolved: list[str]
    new_artifacts: list[str]
    success: bool


class IssueReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    target_id: str
    issues: list[EvalIssue]
    total_issues: int
    critical_count: int
    requires_structural_repair: bool
    summary_text: str


class CandidatePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    issue_id: str
    target_scene_id: str
    original_span: str
    replacement_span: str
    patch_type: Literal["span", "scene", "chapter"]
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str


class RegressionCheckReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    repair_plan_id: str
    checks_run: int
    checks_passed: int
    checks_failed: int
    new_issues: list[str]
    regression_detected: bool
    summary: str


# ---------------------------------------------------------------------------
# Program G – Provider Benchmarking
# ---------------------------------------------------------------------------


class ProviderType(StrEnum):
    mock = "mock"
    offline = "offline"
    openai = "openai"
    anthropic = "anthropic"
    google = "google"
    local = "local"


class ProviderConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_id: str
    provider_type: ProviderType
    model_name: str
    api_endpoint: str | None = None
    max_tokens: int = 4096
    temperature: float = 0.7
    supports_structured_output: bool = True
    cost_per_1k_input: float = 0.0
    cost_per_1k_output: float = 0.0


class PromptVariant(BaseModel):
    model_config = ConfigDict(extra="forbid")

    variant_id: str
    task_type: str
    template: str
    notes: str


class ProviderBenchmarkResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_id: str
    provider_id: str
    prompt_variant_id: str
    score: float
    latency_ms: int
    tokens_used: int
    cost: float
    output_preview: str


class ProviderScorecard(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    provider_id: str
    task_results: list[ProviderBenchmarkResult]
    aggregate_score: float
    avg_latency_ms: float
    total_cost: float
    recommendation: str


# ---------------------------------------------------------------------------
# Program 6 – Continuity Ledger
# ---------------------------------------------------------------------------


class LedgerEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entry_id: str
    # "location", "knowledge", "custody", "relationship",
    # "obligation", "timeline", "reveal", "conflict", "emotional"
    entry_type: str
    entity_id: str
    key: str
    value: str
    scene_ref: str
    chapter_ref: str
    version: int = 1
    supersedes: str | None = None
    validated: bool = False


class LedgerVersion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    ledger_id: str
    version: int
    entries: list[LedgerEntry]
    entry_count: int
    last_scene_processed: str
    last_chapter_processed: str


class LedgerUpdateCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_id: str
    source_scene_id: str
    proposed_entries: list[LedgerEntry]
    extraction_confidence: float = Field(ge=0.0, le=1.0)
    validated: bool = False
    validation_notes: str = ""


# ---------------------------------------------------------------------------
# Program 8 – Research / Comparison
# ---------------------------------------------------------------------------


class ComparisonReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    run_ids: list[str]
    dimensions: list[str]  # quality, consistency, cost, latency, repair_burden
    scores_by_run: dict[str, dict[str, float]]
    winner_by_dimension: dict[str, str]
    overall_winner: str
    summary: str


# ---------------------------------------------------------------------------
# Program J – Commercial / Style Intelligence
# ---------------------------------------------------------------------------


class TropeMixReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    spec_id: StableId
    must_tropes: list[str]
    prefer_tropes: list[str]
    avoid_tropes: list[str]
    cliche_risk: float = Field(ge=0.0, le=1.0)
    novelty_score: float = Field(ge=0.0, le=1.0)
    market_fit_notes: str


class CommercialProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metadata: BaseMetadata
    spec_id: StableId
    genre: str
    subgenre: str
    audience_segment: str
    series_potential: Literal["standalone", "duology", "trilogy", "open_series"]
    market_fit_score: float = Field(ge=0.0, le=1.0)
    positioning_notes: str
    packaging_hooks: list[str]


# ---------------------------------------------------------------------------
# Extended schema registry additions (imported by models.py)
# ---------------------------------------------------------------------------

ARTIFACT_MODEL_REGISTRY: dict[str, type[BaseModel]] = {
    "context_bundle": ContextBundle,
    "memory_summary": MemorySummary,
    "narrative_obligation_set": NarrativeObligationSet,
    "drift_risk_profile": DriftRiskProfile,
    "context_assembly_report": ContextAssemblyReport,
    "scene_packet": ScenePacket,
    "scene_draft": SceneDraft,
    "arc_packet": ArcPacket,
    "assembly_report": AssemblyReport,
    "revelation_ledger": RevelationLedger,
    "beat_coverage_report": BeatCoverageReport,
    "beat_plan": BeatPlan,
    "reveal_plan": RevealPlan,
    "setup_payoff_registry": SetupPayoffRegistry,
    "eval_result": EvalResult,
    "eval_report": EvalReport,
    "benchmark_run": BenchmarkRun,
    "checkpoint_state": CheckpointState,
    "run_trace": RunTrace,
    "repair_plan": RepairPlan,
    "repair_execution_report": RepairExecutionReport,
    "issue_report": IssueReport,
    "candidate_patch": CandidatePatch,
    "regression_check_report": RegressionCheckReport,
    "provider_scorecard": ProviderScorecard,
    "ledger_version": LedgerVersion,
    "ledger_update_candidate": LedgerUpdateCandidate,
    "comparison_report": ComparisonReport,
    "trope_mix_report": TropeMixReport,
    "commercial_profile": CommercialProfile,
}
