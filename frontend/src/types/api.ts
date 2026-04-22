// All domain types matching the FastAPI backend

export interface HealthResponse {
  ok: boolean;
  timestamp: string;
}

export interface DashboardResponse {
  saved_views: string[];
  quick_actions: string[];
  pinned_projects: string[];
  provider_usage: { provider: string; runs: number }[];
  recent_runs: RunSummary[];
  status_counts: Record<string, number>;
  continuity_warnings: number;
  repair_queue: number;
  recent_artifacts: number;
  benchmark_summary: { runs: number; latest: string | null };
}

export interface RunSummary {
  checkpoint_id: string;
  created_at: string;
  project_id?: string;
  project_title?: string;
  status?: string;
  providers?: string[];
  token_total?: number;
  cost_total?: number;
}

export interface ProjectRecord {
  project_id: string;
  title: string;
  status: string;
  workflow_mode?: 'hybrid' | 'quick_draft' | 'heavy_outliner' | 'discovery' | 'series' | null;
  run_id?: string | null;
  spec_id?: string | null;
  setup_context?: Record<string, string>;
  created_at: string;
  updated_at: string;
  is_demo?: boolean;
}

export interface RunDetail {
  project_id?: string | null;
  project_title?: string | null;
  checkpoint: Record<string, unknown>;
  timeline: Record<string, unknown>[];
  graph: { nodes: GraphNode[]; edges: GraphEdge[] };
  issues: Issue[];
  continuity: GraphNode[];
  artifacts: string[];
  spec_summary?: GoldenPathSpecSummary | null;
}

export interface GoldenPathStage {
  stage: string;
  status: string;
  artifact_ids: string[];
  summary: string;
  error?: string | null;
  duration_ms?: number | null;
  retries?: number | null;
  token_usage?: number | null;
  cost?: number | null;
  metrics_completeness?: number | null;
}

export interface GoldenPathConceptCandidate {
  concept: {
    metadata: {
      id: string;
      summary: string;
    };
    logline: string;
    target_audience: string;
    differentiation: string;
    risk_flags: string[];
    trope_bundle: {
      must: string[];
      prefer: string[];
      avoid: string[];
    };
  };
  scores: Record<string, number>;
  total_score: number;
  selection_reason: string;
}

export interface GoldenPathRunDetail {
  run_id: string;
  project_id?: string;
  project_title?: string | null;
  status: string;
  created_at: string;
  updated_at: string;
  input: Record<string, unknown>;
  stages: GoldenPathStage[];
  concept_candidates: GoldenPathConceptCandidate[];
  auto_selected_concept_id?: string | null;
  selected_concept_id?: string | null;
  artifact_ids: string[];
  spec_id?: string | null;
  spec_locked: boolean;
  spec_summary?: GoldenPathSpecSummary | null;
  planning_summary?: GoldenPathPlanningSummary | null;
  qa_passed?: boolean | null;
  revision_applied: boolean;
  error?: string | null;
  success: boolean;
}

export interface GoldenPathSpecSummary {
  spec_id: string | null;
  lock_status: string;
  workflow_mode?: 'hybrid' | 'quick_draft' | 'heavy_outliner' | 'discovery' | 'series' | null;
  default_mode?: boolean;
  mode_note?: string | null;
  stronger_lock_posture?: boolean;
  active_document_stack?: string[];
  hidden_document_types?: string[];
  required_before_drafting?: string[];
  governing_state?: string | null;
  freshness_state?: string | null;
  genre: string | null;
  audience: string | null;
  promise: string | null;
  beat_model: string | null;
  theme: string | null;
  chapter_count: number | null;
  target_word_count: number | null;
  characters: { name: string; role: string; arc: string }[];
  setting: string | null;
  valid: boolean;
  issues: string[];
}

export interface GoldenPathPlanningChapter {
  chapter_id: string;
  chapter_number: number;
  title: string;
  summary: string;
  pov_character: string;
  word_count_target: number;
  key_events: string[];
  emotional_arc: string;
}

export interface GoldenPathPlanningSummary {
  spec_id: string | null;
  arc_summary: string | null;
  total_planned_words: number | null;
  chapter_count: number;
  narrative_beats: string[];
  chapters: GoldenPathPlanningChapter[];
}

export type PlanningBoardChapter = GoldenPathPlanningChapter;

export interface PlanningBoardState {
  run_id: string;
  project_id?: string;
  spec_id: string;
  artifact_id: string;
  variant_key: string;
  branch_label: string;
  truth_status?: string;
  source_model?: string;
  selected_chapter_id: string | null;
  chapter_order: string[];
  chapters: PlanningBoardChapter[];
}

export interface WorkflowSemanticStage {
  id: string;
  label: string;
  status: 'completed' | 'running' | 'pending' | 'failed';
  summary: string;
}

export interface WorkflowState {
  run_id: string;
  job_id?: string;
  status: string;
  execution_mode?: 'required' | 'degraded_threadpool';
  queue_error?: string | null;
  semantic_stages: WorkflowSemanticStage[];
  stage_completion: { completed: number; total: number };
  artifact_links: { label: string; artifact_id: string; route?: string }[];
  warnings: string[];
  next_required_action: string;
  updated_at: string;
  active_checkpoint_id?: string;
  checkpoints?: WorkstationCheckpointState[];
  release_readiness?: ReleaseState;
  chapter_factory?: {
    total: number;
    approved: number;
    revision_required: number[];
    ready_to_draft: number[];
  };
}

export interface PlanningBoardIndexEntry {
  artifact_id: string;
  run_id: string;
  project_id?: string;
  spec_id: string;
  variant_key: string;
  branch_label: string;
  chapter_count: number;
  updated_at: string;
  summary: string;
}

export interface GraphNode {
  id: string;
  label: string;
  status: string;
  tokens?: number | null;
  cost?: number | null;
  duration_ms?: number | null;
  retries?: number | null;
}

export interface GraphEdge {
  source: string;
  target: string;
}

export interface Issue {
  id: string;
  severity: string;
  description: string;
  recommendation?: string | null;
  location?: string | null;
}

export interface ArtifactSummary {
  artifact_id: string;
  type: string;
  producer_step: string;
  checkpoint_id: string;
  project_id?: string | null;
  project_ids?: string[];
  run_ids?: string[];
  lock_status?: string;
  revision_id?: string;
  revision_count?: number;
  updated_at?: string;
  updated_by?: string;
}

export interface Artifact {
  metadata: {
    id: string;
    type: string;
    status: string;
    version: string;
    created: string;
    updated: string;
    depends_on?: string[];
    tags?: string[];
    provenance?: {
      source: string;
      rights: string;
    };
    summary?: string;
  };
  revision_id?: string;
  parent_revision?: string | null;
  revision_history?: string[];
  updated_by?: string;
  updated_at?: string;
  lock_status?: string;
  mode_metadata?: ModeMetadata | null;
  governance?: GovernanceStateSnapshot | null;
  dependencies?: DocumentDependency[];
  [key: string]: unknown;
}

export interface ArtifactListResponse {
  artifacts: ArtifactSummary[];
}

export interface ArtifactDetailResponse {
  artifact_id?: string;
  project_id?: string | null;
  project_title?: string | null;
  lock?: { status: string; locked_by?: string | null; locked_at?: string | null };
  revision?: { revision_id: string; parent_revision?: string | null; history: string[]; children?: string[] };
  validation?: ValidationResponse;
  artifact: Artifact;
}

export interface ArtifactEditorProfile {
  artifact_id: string;
  artifact_type: string;
  canonical_mode: 'structured' | 'manuscript';
  supported_modes: Array<'structured' | 'manuscript' | 'raw'>;
  json_schema?: Record<string, unknown> | null;
  ui_schema?: Record<string, unknown> | null;
  guided_label?: string;
  guided_surface?: 'blueprint' | 'jsonforms' | 'manuscript';
  source_mode_label?: string;
  writer_sections?: EditorProfileWriterSection[];
  advanced_only_fields?: string[];
  field_labels?: Record<string, string>;
  field_options?: Record<string, EditorProfileFieldOption[]>;
  manuscript_field?: string | null;
}

export interface EditorProfileWriterSection {
  id: string;
  label: string;
  description?: string;
  field_paths: string[];
  secondary?: boolean;
}

export interface EditorProfileFieldOption {
  id: string;
  label: string;
  summary: string;
}

export interface ArtifactSaveRequest {
  payload: Record<string, unknown>;
  editor: string;
  parent_revision?: string | null;
  create_revision: boolean;
}

export interface ArtifactSaveResponse {
  artifact_id: string;
  artifact: Artifact;
}

export interface ValidationResponse {
  ok: boolean;
  artifact?: Record<string, unknown>;
  errors?: ValidationError[];
}

export interface ValidateAndLockResponse extends Omit<ValidationResponse, 'artifact'> {
  artifact: Artifact;
  lock: {
    status: string;
    locked_by?: string;
    locked_at?: string;
  };
}

export interface ValidationError {
  field: string;
  message: string;
  type: string;
}

export interface HistoryResponse {
  artifact_id: string;
  current_revision?: string;
  revisions: Array<string | {
    revision_id: string;
    parent_revision?: string | null;
    updated_at?: string | null;
    updated_by?: string | null;
    lock_status?: string;
    is_current?: boolean;
  }>;
}

export interface LineageResponse {
  artifact_id: string;
  parent_revision: string | null;
  children: string[];
  revision_history: string[];
}

export interface DiffResponse {
  artifact_id?: string;
  other_revision?: string;
  diff: string;
}

export interface WorkstationBinderNode {
  id: string;
  parent_id: string | null;
  title: string;
  kind: string;
  status: string;
  lock_status: string;
  artifact_id?: string | null;
  planning_row_id?: string;
  editor_route?: string | null;
  metadata?: Record<string, unknown>;
}

export interface WorkstationCheckpointState {
  checkpoint_id: string;
  label: string;
  summary: string;
  default_behavior: string;
  artifact_ids: string[];
  default_artifact_id: string | null;
  lock_status: string;
  stage_status: string;
  review_status?: string;
  review_note?: string | null;
  required_artifact_ids?: string[];
  validation_state?: {
    ready: boolean;
    validated_count: number;
    required_count: number;
    required_artifact_ids: string[];
    artifact_states: Record<string, {
      artifact_id: string;
      artifact_type?: string;
      ok: boolean;
      status: string;
      error_count: number;
      warning_count: number;
    }>;
    blocking_reasons: string[];
    missing_control_paths?: string[];
  } | null;
  blocking_reasons?: string[];
}

export interface RuntimeControlSurface {
  control_path: string;
  group: string;
  selected_id: string;
  label: string;
  summary: string;
  reader_promise?: string;
  provenance?: {
    source?: string;
    rights?: string;
    notes?: string;
  };
  gating_status?: string;
  source_path?: string;
  default_behavior?: string;
}

export interface RuntimeControlOption {
  id: string;
  label: string;
  summary: string;
  provenance?: {
    source?: string;
    rights?: string;
    notes?: string;
  };
  gating_status?: string;
  source_path?: string;
}

export interface RuntimeControlCatalogResponse {
  project_id: string;
  spec_id: string | null;
  framework_registry: RuntimeControlOption[];
  selected_framework_id: string | null;
  controls: RuntimeControlSurface[];
  surfaces?: RuntimeControlSurface[];
  governance_note: string;
  downstream_effects: Record<string, string>;
}

export interface RuntimeControlDetailResponse extends RuntimeControlSurface {
  payload_preview?: unknown;
  options?: RuntimeControlOption[];
  downstream_effects: string[];
}

export interface RuntimeControlUpdateResponse {
  ok: boolean;
  control_path: string;
  selected_id: string;
  spec_id: string;
  artifact_id: string;
  planning_updated: boolean;
  spec: Artifact;
}

export interface GoverningReference {
  ref_id: string;
  ref_type: string;
  label: string;
  artifact_id?: string | null;
  revision_id?: string | null;
  summary?: string | null;
  governance_mode?: string | null;
  rights_posture?: string | null;
}

export interface GovernanceStateSnapshot {
  lifecycle_state: 'draft' | 'active' | 'superseded' | 'archived';
  review_state: 'unreviewed' | 'reviewed' | 'approved' | 'rejected';
  governing_state: 'non_governing' | 'governing' | 'locked' | 'unlocked';
  freshness_state: 'fresh' | 'impacted' | 'stale' | 'conflicting';
  readiness_state: 'not_checked' | 'in_review' | 'passed' | 'failed' | 'waived';
  reconcile_state: 'not_required' | 'required' | 'in_progress' | 'completed';
  export_state: 'not_ready' | 'ready_with_warnings' | 'ready' | 'blocked';
  compatibility_fields?: Record<string, string>;
  notes?: string[];
}

export interface ModeMetadata {
  workflow_mode: 'hybrid' | 'quick_draft' | 'heavy_outliner' | 'discovery' | 'series';
  default_mode: boolean;
  stronger_lock_posture: boolean;
  mode_note?: string;
  active_document_stack?: string[];
  hidden_document_types?: string[];
  required_before_drafting?: string[];
  mode_set_at?: string;
  mode_origin?: string;
}

// ---------------------------------------------------------------------------
// Mode policy types (from centralized mode_policy.py)
// ---------------------------------------------------------------------------

export type WorkflowMode = 'hybrid' | 'quick_draft' | 'heavy_outliner' | 'discovery' | 'series';
export type SupportedMode = 'hybrid' | 'quick_draft';

export interface ModePolicyRecord {
  mode: WorkflowMode;
  label: string;
  description: string;
  is_default: boolean;
  supported: boolean;
  available?: boolean;
  deferred_reason?: string | null;
  active_document_stack: string[];
  hidden_document_types: string[];
  required_before_drafting: string[];
  optional_documents: string[];
  stronger_lock_posture: boolean;
  lock_before_draft_required: boolean;
  hard_lock_default: boolean;
  review_tolerance: 'relaxed' | 'standard' | 'strict';
  planning_rigor: 'minimal' | 'moderate' | 'thorough';
  blueprint_approval_required: boolean;
  readiness_threshold: 'relaxed' | 'standard' | 'strict';
  unlock_warning_severity: 'info' | 'warning' | 'critical';
  stale_handling: 'advisory' | 'warning' | 'blocking';
  missing_doc_severity: 'info' | 'warning' | 'blocking';
  guided_progression: boolean;
  reentry_surface_preference: 'workflow' | 'writing_studio' | 'planning_studio' | 'planning_board';
}

export interface ModePolicyListResponse {
  default_mode: SupportedMode;
  supported_modes: SupportedMode[];
  policies: ModePolicyRecord[];
}

export interface ProjectModeResponse {
  project_id: string;
  stored_mode: WorkflowMode | null;
  effective_mode: SupportedMode;
  policy: ModePolicyRecord;
}

export interface ModeTransitionResponse {
  project_id: string;
  previous_mode: string;
  new_mode: string;
  effective_mode: SupportedMode;
  policy: ModePolicyRecord;
  transition: {
    allowed: boolean;
    warnings: string[];
    reconcile_required: boolean;
    governance_impact: string;
  };
  updated_at: string;
}

export interface ModeWarning {
  severity: string;
  message: string;
}

export interface ModeWarningsResponse {
  project_id: string;
  effective_mode: SupportedMode;
  warnings: ModeWarning[];
}

export interface ModeReadinessResponse {
  project_id: string;
  effective_mode: SupportedMode;
  drafting_ready: boolean;
  blockers: string[];
  lock_posture: Record<string, unknown>;
  review_posture: Record<string, unknown>;
}

export interface DocumentDependency {
  document_id: string;
  document_type: string;
  relation: 'governs' | 'derives_from' | 'references' | 'informs' | 'depends_on' | 'snapshots' | 'supersedes';
  impact_level: 'advisory' | 'material' | 'blocking' | 'export_critical';
  freshness_state: 'fresh' | 'impacted' | 'stale' | 'conflicting';
  reconcile_state: 'not_required' | 'required' | 'in_progress' | 'completed';
  summary?: string;
  needs_review?: boolean;
  needs_reconcile?: boolean;
  impact_summary?: string;
  impacted_surfaces?: Array<{
    surface: 'workflow' | 'writing-studio' | 'analytics';
    label: string;
    path: string;
  }>;
}

export interface GoverningObligation {
  obligation_id: string;
  label: string;
  summary: string;
  source_ref_ids: string[];
  status?: string | null;
  details?: Record<string, unknown> | null;
}

export interface GoverningMatrix {
  spec_revision_id: string;
  framework_id: string;
  predraft_refs: Record<string, GoverningReference>;
  structure_obligations: GoverningObligation[];
  scene_obligations: GoverningObligation[];
  cast_obligations: GoverningObligation[];
  relationship_obligations: GoverningObligation[];
  world_rule_obligations: GoverningObligation[];
  runtime_control_obligations: GoverningReference[];
  editorial_posture?: Record<string, unknown> | null;
}

export interface CompiledGoverningSnapshot {
  snapshot_id: string;
  source_document_ids: string[];
  compiled_from_revision_id: string;
  lock_status: 'locked' | 'unlocked';
  freshness_state: 'fresh' | 'impacted' | 'stale' | 'conflicting';
  reconcile_state: 'not_required' | 'required' | 'in_progress' | 'completed';
  stale_reasons: string[];
}

export interface ChapterBriefDocument {
  document_id: string;
  document_type: 'chapter_brief';
  planning_row_id: string;
  governed_by_spec_revision_id?: string | null;
  planning_snapshot: Record<string, unknown>;
  governing_matrix?: GoverningMatrix | null;
  governance?: GovernanceStateSnapshot | null;
  dependencies?: DocumentDependency[];
  summary?: string;
}

export interface ChapterDraftDocument {
  document_id?: string | null;
  document_type: 'chapter_draft';
  manuscript_html: string;
  manuscript_revision_ids: string[];
  governance?: GovernanceStateSnapshot | null;
  dependencies?: DocumentDependency[];
  summary?: string;
}

export interface ChapterContinuityProposal {
  proposal_id: string;
  label: string;
  entry_type: string;
  entity_id: string;
  key: string;
  value: string;
  scene_ref: string;
  chapter_ref: string;
  status: 'pending' | 'committed' | 'rejected';
  rationale?: string;
  validation_notes?: string;
  source_refs?: GoverningReference[];
  impacted_refs?: GoverningReference[];
  upstream_rationale?: string | null;
  ledger_effect_preview?: string | null;
}

export interface ChapterQaGate {
  gate_id: string;
  label: string;
  status: 'pass' | 'fail' | 'pending';
  severity: 'low' | 'medium' | 'high';
  notes: string;
  remediation: string;
  blocking: boolean;
  source_refs?: GoverningReference[];
  expected_signals?: string[];
  observed_signals?: string[];
  decision_basis?: string | null;
  failed_obligations?: string[];
}

export interface ChapterRevisionTask {
  task_id: string;
  lane: 'developmental' | 'continuity' | 'line';
  status: 'open' | 'accepted' | 'rejected' | 'completed';
  title: string;
  description: string;
  source_gate_id?: string | null;
  proposed_fix?: string;
  accepted_changes: string[];
  rejected_changes: string[];
  manuscript_revision_ids: string[];
  regression_notes: string[];
  source_refs?: GoverningReference[];
  failed_gate_ids?: string[];
  closure_requirements?: string[];
  closure_evidence?: string[];
  resolved_obligation_ids?: string[];
}

export interface ChapterRevisionLaneSummary {
  lane: 'developmental' | 'continuity' | 'line';
  open_count: number;
  completed_count: number;
  rejected_count: number;
}

export interface ReleaseState {
  ready: boolean;
  approved_count: number;
  total_count: number;
  blockers: string[];
  provenance_complete?: boolean;
  provenance_blockers?: string[];
  chapter_clearance?: ChapterReleaseClearance[];
  governing_spec_revision_id?: string | null;
  predraft_revision_ids?: Record<string, string | null>;
  runtime_control_audit?: GoverningReference[];
}

export interface ChapterReleaseClearance {
  packet_id: string;
  artifact_id?: string | null;
  chapter_number: number;
  queue_state: string;
  approval_cleared: boolean;
  continuity_cleared: boolean;
  qa_cleared: boolean;
  revision_cleared: boolean;
  governing_matrix_complete: boolean;
  provenance_complete: boolean;
  blockers: string[];
}

export interface ChapterPacketPlanningSnapshot {
  planning_notes?: string;
  summary?: string;
  continuity_focus?: string;
  risk_watch?: string;
}

export interface ChapterPacket {
  artifact_id: string;
  packet_id: string;
  chapter_id: string;
  chapter_number: number;
  title: string;
  mode_metadata?: ModeMetadata | null;
  governance?: GovernanceStateSnapshot | null;
  dependencies?: DocumentDependency[];
  compiled_governing_snapshot?: CompiledGoverningSnapshot | null;
  queue_state: 'planned' | 'ready_to_draft' | 'drafting' | 'continuity_review' | 'qa_blocked' | 'revision_required' | 'approved';
  approval_status: 'pending' | 'approved' | 'rejected';
  spec_id: string;
  spec_revision_id: string;
  governed_by_spec_revision_id?: string | null;
  planning_row_id: string;
  structure_artifact_id?: string | null;
  scene_plan_artifact_id?: string | null;
  planning_snapshot: ChapterPacketPlanningSnapshot;
  runtime_controls_snapshot?: Record<string, unknown> | null;
  trace_metadata: Record<string, unknown>;
  manuscript_html: string;
  manuscript_revision_ids: string[];
  chapter_draft_versions?: ChapterDraftVersionRecord[];
  active_chapter_draft_version_id?: string | null;
  chapter_freshness_state?: 'fresh' | 'impacted' | 'stale' | 'conflicting';
  chapter_brief?: ChapterBriefDocument | null;
  chapter_draft?: ChapterDraftDocument | null;
  continuity_proposals: ChapterContinuityProposal[];
  qa_gate_results: ChapterQaGate[];
  revision_tasks: ChapterRevisionTask[];
  revision_lane_summary: ChapterRevisionLaneSummary[];
  blocking_reasons: string[];
  regeneration_budget: number;
  regeneration_used: number;
  state_history: Array<{ state: string; changed_at: string; note: string }>;
  checkpoint_id: string;
  release_ready: boolean;
  release_blockers: string[];
  release_clearance?: ChapterReleaseClearance | null;
  governing_matrix?: GoverningMatrix | null;
}

export interface ChapterDraftVersionRecord {
  version_id: string;
  parent_version_id?: string | null;
  created_at: string;
  source: 'manual_authoring' | 'ai_composition' | 'ai_refresh' | 'revert';
  freshness_state: 'fresh' | 'impacted' | 'stale' | 'conflicting';
  note?: string | null;
  manuscript_html: string;
}

export interface ChapterPacketListResponse {
  project_id: string;
  spec_id: string;
  packets: ChapterPacket[];
  selected_packet?: ChapterPacket | null;
  release_state: ReleaseState;
}

export interface WritingStudioChapter {
  chapter_id: string;
  packet_id: string;
  chapter_number: number;
  title: string;
  prose: string;
  active_version_id: string | null;
  versions: ChapterDraftVersionRecord[];
  chapter_state: 'fresh' | 'impacted' | 'stale' | 'conflicting';
}

export interface WritingStudioChapterListResponse {
  project_id: string;
  chapters: WritingStudioChapter[];
}

export interface WritingStudioProvenanceSummaryResponse {
  project_id: string;
  chapter_id: string;
  packet_id: string;
  active_version_id: string | null;
  selected_version_id: string;
  version_source: 'manual_authoring' | 'ai_composition' | 'ai_refresh' | 'revert' | string;
  provenance_granularity: 'chapter' | 'block' | 'span' | 'mixed' | string;
  authorship_mix: {
    ai_generated: number;
    human_authored: number;
    unknown: number;
  };
  operation_family: 'chapter_composition' | 'chapter_refresh' | string | null;
  composition_run_id: string | null;
  composition_snapshot_id: string | null;
  operation_receipt_id: string | null;
  provenance_block_id: string | null;
}

export interface WritingStudioProvenanceRecord {
  document_type?: string;
  derived?: boolean;
  block_id?: string;
  version_id?: string;
  chapter_id?: string;
  project_id?: string;
  authorship_type?: string;
  granularity?: 'chapter' | 'block' | 'span' | string;
  operation_receipt_id?: string | null;
  composition_run_id?: string | null;
  composition_snapshot_id?: string | null;
  created_at?: string;
  source?: string;
  note?: string;
  commit_state?: 'pending_commit' | 'committed' | 'commit_failed' | 'committed_pending_finalization' | string;
  pack_references?: Record<string, string>;
}

export interface WritingStudioProvenanceRecordsResponse {
  project_id: string;
  chapter_id: string;
  selected_version_id: string;
  provenance_records: WritingStudioProvenanceRecord[];
}

export interface WritingStudioOperationReceiptRecord {
  receipt_id: string;
  run_id: string;
  project_id: string;
  chapter_id: string;
  version_id: string | null;
  initiated_at: string;
  completed_at: string | null;
  status: 'running' | 'succeeded' | 'failed' | 'cancelled' | 'committed_pending_finalization' | string;
  pack_references: Record<string, string>;
  error: string | null;
  operation_family: 'chapter_composition' | 'chapter_refresh' | string;
  prior_version_id?: string | null;
}

export interface WritingStudioOperationReceiptResponse {
  project_id: string;
  chapter_id: string;
  selected_version_id: string;
  operation_receipt: WritingStudioOperationReceiptRecord | null;
}

export interface ChapterStaleStateResponse {
  project_id: string;
  chapter_id: string;
  packet_id: string;
  state: 'fresh' | 'impacted' | 'stale' | 'conflicting';
  active_version: {
    version_id: string | null;
    source: 'manual_authoring' | 'ai_composition' | 'ai_refresh' | 'revert' | string | null;
    freshness_state: 'fresh' | 'impacted' | 'stale' | 'conflicting' | string | null;
  };
  changes: Array<{
    document_type?: string;
    impact?: string;
    description?: string;
    from_revision_id?: string | null;
    to_revision_id?: string | null;
  }>;
}

export interface RefreshPreflightResponse {
  project_id: string;
  chapter_id: string;
  packet_id: string;
  requires_manual_edit_loss_warning: boolean;
  manual_word_count: number;
  manual_added_words?: number;
  active_version_source?: string;
  active_version_id?: string;
  ai_base_version_id?: string | null;
  reason: string;
}

export interface ChapterPacketActionResponse {
  ok: boolean;
  packet: ChapterPacket;
  release_state: ReleaseState;
}

export interface ChapterPacketBootstrapResponse {
  ok: boolean;
  project_id: string;
  packet_count: number;
  packet_ids: string[];
  release_state: ReleaseState;
}

export interface WorkstationExportAction {
  scope: 'artifact' | 'checkpoint' | 'project' | 'release';
  label: string;
  description: string;
  artifact_id?: string | null;
  checkpoint_id?: string | null;
  available?: boolean;
  blocked_reason?: string | null;
}

export interface WorkstationExportResponse {
  ok: boolean;
  scope: 'artifact' | 'checkpoint' | 'project' | 'release';
  label: string;
  artifact_id?: string | null;
  checkpoint_id?: string | null;
  path: string;
  download_url: string;
  release_manifest?: Record<string, unknown>;
  chapter_release_records?: Record<string, unknown>[] | null;
  provenance_manifest?: Record<string, unknown>;
}

export interface WorkstationGraphResponse {
  project_id: string;
  project_title?: string;
  run_id?: string | null;
  flagship_run_id?: string | null;
  root_id: string;
  nodes: WorkstationBinderNode[];
  canonical_order: string[];
  revision: number;
  default_artifact_id?: string | null;
  active_checkpoint_id?: string | null;
  checkpoint_states?: WorkstationCheckpointState[];
  surfaced_runtime_controls?: RuntimeControlSurface[];
  runtime_control_catalog?: RuntimeControlCatalogResponse;
  chapter_packets?: ChapterPacket[];
  release_state?: ReleaseState;
  export_actions?: WorkstationExportAction[];
  ambiguities?: string[];
}

export interface PlanningRow {
  id: string;
  order: number;
  spec_id: string;
  chapter_number: number;
  title: string;
  structure_role: string;
  pov: string;
  target_words: number;
  status: string;
  notes: string;
}

export interface PlanningGridResponse {
  project_id: string;
  spec_id: string;
  planning_artifact_id?: string;
  planning_model?: string;
  planning_source?: string;
  framework_id?: string;
  governed_by_spec_revision_id?: string;
  rows: PlanningRow[];
  canonical_order: string[];
  reorder_enabled: boolean;
  reorder_disabled_reason?: string | null;
  lock_status?: string;
  revision_id?: string;
  validation_state?: WorkstationCheckpointState['validation_state'];
  sequence_notes?: string;
  planning_notes?: string;
  ambiguities?: string[];
}

export interface SearchResult {
  kind: string;
  id: string;
  summary: Record<string, unknown>;
}

export interface SearchResponse {
  results: SearchResult[];
}

export interface ProviderConfig {
  provider_id: string;
  display_name: string;
  [key: string]: unknown;
}

export interface BenchmarkRun {
  id: string;
  aggregate_score: number | null;
  passed_count: number | null;
  failed_count: number | null;
  provider_id: string | null;
  path: string;
}

export interface ExportFile {
  name: string;
  path: string;
  size: number;
  format: string;
  download_url?: string;
}

export interface StageMetrics {
  duration_ms: number | null;
  retries: number | null;
  token_usage: number | null;
  cost: number | null;
  artifact_count: number | null;
  qa_pass_count: number | null;
  qa_fail_count: number | null;
  status: number | null;
}

// Pipeline Analytics types
export interface StageAggregate {
  stage: string;
  total_runs: number;
  pass_count: number;
  fail_count: number;
  pass_rate: number;
  avg_duration_ms: number | null;
  min_duration_ms: number | null;
  max_duration_ms: number | null;
  p95_duration_ms: number | null;
}

export interface QATrend {
  run_id: string;
  recorded_at: string;
  overall_status: string;
  checks_passed: number;
  checks_total: number;
  pass_rate: number;
  narrative_score: number | null;
  revision_applied: boolean;
}

export interface AnalyticsSummary {
  total_runs: number;
  successful_runs: number;
  failed_runs: number;
  success_rate: number;
  avg_word_count: number;
  avg_chapter_count: number;
  avg_total_duration_ms: number;
  qa_pass_rate: number;
  revision_rate: number;
  stage_aggregates: StageAggregate[];
  qa_trends: QATrend[];
  genre_distribution: Record<string, number>;
  most_common_failure_stage: string | null;
  last_updated: string;
  metrics_completeness: number | null;
}

// Evaluation & Repair subsystem types
export interface EvaluationFinding {
  finding_id: string;
  evaluator_id: string;
  category: string;
  title: string;
  description: string;
  severity: 'info' | 'low' | 'medium' | 'high' | 'critical';
  evidence: string[];
  location: string | null;
  recommendation: string | null;
  confidence: number;
}

export interface ScorecardEntry {
  category: string;
  score: number;
  passed: boolean;
  weight: number;
  findings_count: number;
  critical_count: number;
  high_count: number;
  evaluator_id: string;
}

export interface EvaluationScorecard {
  scorecard_id: string;
  target_artifact_id: string;
  target_artifact_type: string;
  overall_score: number;
  passed: boolean;
  entries: ScorecardEntry[];
  findings: EvaluationFinding[];
  recommendations: string[];
  evaluated_at: string;
  evaluator_ids: string[];
}

export interface RepairRecommendation {
  recommendation_id: string;
  finding_id: string;
  target_artifact_id: string;
  issue_type: string;
  severity: 'info' | 'low' | 'medium' | 'high' | 'critical';
  repair_strategy: string;
  description: string;
  requires_regeneration: boolean;
  requires_manual_review: boolean;
  estimated_blast_radius: string;
  confidence: number;
}

export interface RepairPlan {
  plan_id: string;
  source_scorecard_id: string;
  target_artifact_id: string;
  recommendations: RepairRecommendation[];
  total_issues: number;
  regeneration_needed: boolean;
  manual_review_needed: boolean;
  priority_order: string[];
  created_at: string;
}

// ---------------------------------------------------------------------------
// Phase 3 — Governance Engine types
// ---------------------------------------------------------------------------

export interface GovernanceDependencyEdge {
  edge_id: string;
  project_id: string;
  source_document_id: string;
  source_document_type: string;
  target_document_id: string;
  target_document_type: string;
  relation: string;
  consequence_policy: string;
  weight: number;
  source_revision: string;
  target_revision: string;
  last_evaluated: string;
  created_at: string;
}

export interface GovernanceImpactItem {
  document_id: string;
  document_type: string;
  dependency_type: string;
  impact_classification: 'stale' | 'impacted' | 'conflicting' | 'blocked';
  severity: 'blocking' | 'warning' | 'informational';
  explanation: string;
  reconcile_required: boolean;
  reconcile_record_id: string | null;
  resolved: boolean;
}

export interface GovernanceImpactReport {
  report_id: string;
  project_id: string;
  triggering_document_id: string;
  triggering_document_type: string;
  triggering_change_description: string;
  triggering_revision: string;
  timestamp: string;
  affected_items: GovernanceImpactItem[];
  unresolved_count: number;
  resolved_count: number;
  status: 'open' | 'partially_resolved' | 'resolved';
  summary: string;
}

export interface GovernanceReconcileRecord {
  record_id: string;
  project_id: string;
  source_document_id: string;
  source_document_type: string;
  upstream_cause_id: string;
  upstream_cause_type: string;
  dependency_type: string;
  impact_report_id: string;
  reason: string;
  required_action: string;
  recommended_action: string;
  status: 'created' | 'visible' | 'pending' | 'in_progress' | 'resolved' | 'dismissed' | 're_opened';
  created_at: string;
  resolved_at: string | null;
  resolution_outcome: string | null;
  actor: string;
}

export interface GovernanceConsequenceItem {
  consequence_id: string;
  document_id: string;
  consequence_type: 'hard_blocker' | 'soft_blocker' | 'warning' | 'informational';
  source_description: string;
  blocks_drafting: boolean;
  blocks_export: boolean;
  blocks_lock: boolean;
  blocks_approval: boolean;
  requires_acknowledgment: boolean;
  requires_reconcile: boolean;
  can_be_deferred: boolean;
}

export interface GovernanceProjectSummary {
  project_id: string;
  document_id: string | null;
  total_dependencies: number;
  stale_count: number;
  impacted_count: number;
  conflicting_count: number;
  blocking_count: number;
  warning_count: number;
  informational_count: number;
  unresolved_reconcile_count: number;
  open_impact_reports: number;
  export_blocked: boolean;
  draft_blocked: boolean;
  lock_blocked: boolean;
  next_actions: string[];
  last_evaluated: string;
}

export interface GovernanceReadiness {
  ready: boolean;
  blocking_reasons: string[];
}

/** A recommended surface for the user to navigate to next. */
export interface RecommendedSurface {
  surface: 'workflow' | 'writing-studio' | 'planning-studio' | 'blueprint' | 'export' | 'dashboard';
  label: string;
  reason: string;
  priority: number;
  params: Record<string, string | number | boolean>;
}

/** A blocker preventing the project from progressing. */
export interface HandoffBlocker {
  type: 'export' | 'draft' | 'governance' | 'editorial';
  message: string;
}

/** Comprehensive project handoff state for cross-surface navigation. */
export interface ProjectHandoffState {
  project_id: string;
  title: string;
  status: string;
  workflow_mode: string | null;
  run_id: string | null;
  spec_id: string | null;
  workflow_status: 'not_started' | 'running' | 'completed' | 'failed';
  workflow_phase?: string;
  workflow_substatus?: string;
  spec_locked: boolean;
  qa_passed: boolean | null;
  revision_applied: boolean;
  planning_ready: boolean;
  has_editorial_issues: boolean;
  project_lifecycle?: string;
  release_ready?: boolean;
  release_blockers?: string[];
  release_state?: ReleaseState;
  approved_chapter_count?: number;
  total_chapter_count?: number;
  progress?: {
    completed: number;
    total: number;
    percent: number;
    current_stage: string;
    stages: Array<{ key: string; label: string; done: boolean }>;
    chapters?: { approved: number; total: number };
  };
  actions?: Record<
    string,
    {
      allowed: boolean;
      reasons: string[];
      surface: string;
    }
  >;
  persistence?: Record<string, 'explicit_save' | 'read_only' | 'blocked'>;
  export_ready: boolean;
  export_blockers: string[];
  draft_ready: boolean;
  draft_blockers: string[];
  governance_next_actions: string[];
  recommended_surfaces: RecommendedSurface[];
  blockers: HandoffBlocker[];
  is_workflow_complete: boolean;
  is_export_ready: boolean;
}

export interface GovernanceGraphResponse {
  project_id: string;
  nodes: Record<string, { document_type: string }>;
  edges: GovernanceDependencyEdge[];
}

// ---------------------------------------------------------------------------
// Phase 5 — Child Document types
// ---------------------------------------------------------------------------

/** Canonical child document type identifiers. */
export type ChildDocumentType =
  | 'market_positioning'
  | 'story_structure'
  | 'character_document'
  | 'world_setting'
  | 'chapter_outline_document'
  | 'revision_plan';

/** Lightweight reference to a governed child document held by the Blueprint shell. */
export interface ChildDocumentSummary {
  document_id: string;
  document_type: ChildDocumentType;
  version: string;
  freshness_state: 'fresh' | 'impacted' | 'stale' | 'conflicting';
  summary: string;
}

/** Base metadata shared by all child documents. */
export interface ChildDocumentMetadata {
  id: string;
  type: string;
  status: string;
  version: string;
  created: string;
  updated: string;
  depends_on: string[];
  tags: string[];
  provenance: { source: string; rights: string };
  summary: string;
}

/** Market-positioning child document. */
export interface MarketPositioningDocument {
  metadata: ChildDocumentMetadata;
  parent_blueprint_id: string;
  governance: GovernanceStateSnapshot | null;
  dependencies: DocumentDependency[];
  genre: string;
  subgenre: string;
  audience_segment: string;
  promise_statement: string;
  trope_bundle: { must: string[]; prefer: string[]; avoid: string[] };
  comps_shape: string[];
  series_strategy: string;
}

/** Story-structure child document. */
export interface StoryStructureDocument {
  metadata: ChildDocumentMetadata;
  parent_blueprint_id: string;
  governance: GovernanceStateSnapshot | null;
  dependencies: DocumentDependency[];
  beat_model: string;
  framework_id: string | null;
  framework_notes: string | null;
  act_summaries: string[];
  midpoint_turn: string;
  climax_design: string;
  theme_statement: string;
  twist_budget: number;
}

/** Character child document. */
export interface CharacterDocumentType {
  metadata: ChildDocumentMetadata;
  parent_blueprint_id: string;
  governance: GovernanceStateSnapshot | null;
  dependencies: DocumentDependency[];
  characters: Array<{
    character_id: string;
    name: string;
    role: string;
    wants: string;
    needs: string;
    wound: string;
    arc: string;
  }>;
  relationships: Array<{
    relationship_id: string;
    character_ids: string[];
    label: string;
    dynamic: string;
    public_face: string;
    hidden_tension: string;
    constraints: string[];
  }>;
}

/** World-and-setting child document. */
export interface WorldSettingDocumentType {
  metadata: ChildDocumentMetadata;
  parent_blueprint_id: string;
  governance: GovernanceStateSnapshot | null;
  dependencies: DocumentDependency[];
  setting_overview: string;
  rules: string[];
  locations: string[];
  world_rules: Array<{
    rule_id: string;
    domain: string;
    rule: string;
    cost: string;
    exception: string;
    enforcement_notes: string;
  }>;
}

/** Chapter-outline child document. */
export interface ChapterOutlineDocumentType {
  metadata: ChildDocumentMetadata;
  parent_blueprint_id: string;
  governance: GovernanceStateSnapshot | null;
  dependencies: DocumentDependency[];
  chapter_count: number;
  target_word_count: number;
  chapter_targets: string[];
  pov_plan: string;
  cliffhanger_cadence: string;
}

/** Revision-plan child document. */
export interface RevisionPlanDocumentType {
  metadata: ChildDocumentMetadata;
  parent_blueprint_id: string;
  governance: GovernanceStateSnapshot | null;
  dependencies: DocumentDependency[];
  priorities: Array<{
    priority: string;
    goal: string;
    guardrail: string;
  }>;
  non_regression_constraints: string[];
}

/** Union type for any child document. */
export type ChildDocument =
  | MarketPositioningDocument
  | StoryStructureDocument
  | CharacterDocumentType
  | WorldSettingDocumentType
  | ChapterOutlineDocumentType
  | RevisionPlanDocumentType;

/** Response from listing child documents. */
export interface ChildDocumentListResponse {
  project_id: string;
  documents: Record<string, unknown>[];
  total: number;
}

/** Response from retrieving a single child document. */
export interface ChildDocumentResponse {
  project_id: string;
  document_type: ChildDocumentType;
  document: Record<string, unknown>;
}

/** Response from Blueprint migration. */
export interface MigrateResponse {
  project_id: string;
  migrated: boolean;
  child_document_types: string[];
  field_ownership: Record<string, string>;
}

/** Response from field ownership query. */
export interface FieldOwnershipResponse {
  project_id: string;
  ownership: Record<string, string>;
  is_legacy: boolean;
}

/** Response from child document types listing. */
export interface ChildDocumentTypesResponse {
  types: ChildDocumentType[];
  field_ownership_map: Record<string, string[]>;
}

/** Response from governance registration. */
export interface RegisterGovernanceResponse {
  project_id: string;
  edges_registered: number;
  child_types: string[];
}

/** Export readiness response with child document status. */
export interface ChildDocumentExportReadiness {
  project_id: string;
  ready: boolean;
  blocking_reasons: string[];
  child_status: Record<string, string>;
}

/** Display labels for child document types. */
export const CHILD_DOCUMENT_LABELS: Record<ChildDocumentType, string> = {
  market_positioning: 'Market Positioning',
  story_structure: 'Story Structure',
  character_document: 'Characters',
  world_setting: 'World & Setting',
  chapter_outline_document: 'Chapter Outline',
  revision_plan: 'Revision Plan',
};

/** Display descriptions for child document types. */
export const CHILD_DOCUMENT_DESCRIPTIONS: Record<ChildDocumentType, string> = {
  market_positioning: 'Genre, audience, tropes, comp titles, and series strategy.',
  story_structure: 'Beat model, act structure, theme, and plot design.',
  character_document: 'Character profiles and inter-character relationships.',
  world_setting: 'Setting overview, locations, world rules, and constraints.',
  chapter_outline_document: 'Chapter count, targets, POV plan, and pacing.',
  revision_plan: 'Revision priorities, goals, guardrails, and constraints.',
};

// ---------------------------------------------------------------------------
// Governed content system types
// ---------------------------------------------------------------------------

export interface GovernedBundleItem {
  asset_id: string;
  family: string;
  subfamily: string;
  kind: string;
  label: string;
  summary: string;
  visibility: string;
  runtime_roles: string[];
  source_asset_path: string;
  data: Record<string, unknown>;
}

export interface GovernedSurfaceBundle {
  bundle_id: string;
  surface: string;
  schema_version: string;
  description: string;
  compactness_model: Record<string, unknown>;
  items: GovernedBundleItem[];
}

export interface GovernedFrameworkEntry {
  id: string;
  label: string;
  summary: string;
}

export interface GovernedFrameworkRegistry {
  frameworks: GovernedFrameworkEntry[];
  legacy_id_map: Record<string, string>;
}

// ---------------------------------------------------------------------------
// Composition infrastructure — first-class types for AI chapter composition
// initiated from Planning Studio (ADR 0003, docs 13-15).
// ---------------------------------------------------------------------------

/**
 * Request body for POST /api/planning-studio/compose-chapter.
 *
 * Either chapter_id or packet_id must be provided.  chapter_id is preferred;
 * packet_id is accepted as a compatibility mirror during migration.
 */
export interface ComposeChapterRequest {
  /** Chapter to compose.  Must belong to the project. */
  chapter_id?: string | null;
  /** Chapter packet identifier (compatibility mirror — used when chapter_id is unavailable). */
  packet_id?: string | null;
  /** Optional note recorded in the composition run audit trail. */
  note?: string | null;
}

/**
 * Response from POST /api/planning-studio/compose-chapter.
 *
 * A failed gateway check or composition error is returned as a 200 response
 * with status: "failed".  The chapter draft is not modified on failure.
 */
export interface ComposeChapterResponse {
  run_id: string;
  snapshot_id: string;
  project_id: string;
  chapter_id: string;
  /** Chapter packet identifier (compatibility mirror). */
  packet_id: string;
  /** Terminal status of the composition run. */
  status: 'succeeded' | 'failed';
  /**
   * Resulting chapter draft version ID — populated on success, null on failure.
   * This is the canonical stable identifier used by Writing Studio.
   */
  version_id: string | null;
  operation_receipt_id: string;
  initiated_at: string;
  completed_at: string;
  /** Error detail if status is "failed", otherwise null. */
  error: string | null;
  /**
   * Deep-link path into Writing Studio for the composed chapter version.
   * Format: /workstation?chapter_id=<CHAPTER_ID>&compose_run_id=<RUN_ID>&focus=provenance
   * Null when status is "failed".
   */
  writing_studio_path: string | null;
}

/** Immutable snapshot of upstream document versions captured at compose initiation. */
export interface CompositionSnapshotRecord {
  document_type: 'composition_snapshot';
  snapshot_id: string;
  project_id: string;
  snapshot_scope?: 'chapter' | 'project';
  chapter_id: string | null;
  target_chapter_ids?: string[];
  target_packet_ids?: string[];
  created_at: string;
  initiated_by: string;
  blueprint_revision_id: string | null;
  planning_packet_revision_id: string | null;
  workflow_mode: string | null;
  /** Pack IDs selected at snapshot time, keyed by pack family. */
  pack_references: Record<string, string>;
  upstream_versions?: Record<string, string>;
  load_health?: string;
  load_warnings?: string[];
  description: string;
}

/**
 * Record of one Chapter Composition run.
 *
 * Returned by GET /api/planning-studio/compose-runs/{run_id}, augmented with
 * the associated snapshot.
 *
 * Lifecycle: queued → running → succeeded | failed | cancelled.
 * The serial (first-pass) backbone immediately transitions to a terminal state.
 */
export interface CompositionRunRecord {
  document_type: 'composition_run';
  run_id: string;
  snapshot_id: string;
  project_id: string;
  chapter_id: string;
  /** Chapter packet identifier (compatibility mirror). */
  packet_id: string | null;
  operation_family: 'chapter_composition' | 'chapter_refresh';
  /** Run lifecycle status. */
  status: 'queued' | 'running' | 'succeeded' | 'failed' | 'cancelled';
  /**
   * Resulting chapter draft version ID (populated on success).
   * This is the canonical stable identifier used by Writing Studio.
   */
  version_id: string | null;
  operation_receipt_id: string;
  initiated_at: string;
  completed_at: string | null;
  error: string | null;
  /**
   * Deep-link path into Writing Studio for the composed chapter version.
   * Null on failure.
   */
  writing_studio_path: string | null;
  /** Full snapshot record embedded for convenience. */
  snapshot: CompositionSnapshotRecord | null;
}

/**
 * Response from GET /api/planning-studio/chapters/{chapter_id}/compose-run.
 *
 * Returns the chapter's currently running compose run when one exists;
 * otherwise returns the latest terminal run.
 */
export interface ChapterComposeRunLookupResponse extends CompositionRunRecord {
  lookup_mode: 'running' | 'latest_terminal';
}

export interface RefreshRunRecord {
  document_type: 'composition_run';
  run_id: string;
  snapshot_id: string;
  project_id: string;
  chapter_id: string;
  packet_id: string | null;
  operation_family: 'chapter_refresh';
  status: 'queued' | 'running' | 'succeeded' | 'failed' | 'cancelled' | 'committed_pending_finalization';
  version_id: string | null;
  operation_receipt_id: string;
  initiated_at: string;
  completed_at: string | null;
  error: string | null;
  writing_studio_path: string | null;
  snapshot: CompositionSnapshotRecord | null;
}

export interface ChapterRefreshRunLookupResponse extends RefreshRunRecord {
  lookup_mode: 'running' | 'latest_terminal';
}

export interface PlanningStaleQueueChapter {
  chapter_id: string;
  packet_id: string;
  chapter_number: number;
  title: string;
  state: 'impacted' | 'stale' | 'conflicting';
  active_version_id: string | null;
  active_version_source: 'ai_composition' | 'ai_refresh' | string;
  changes: ChapterStaleStateResponse['changes'];
  queue_state: ChapterPacket['queue_state'];
  approval_status: ChapterPacket['approval_status'];
}

export interface PlanningStaleQueueResponse {
  project_id: string;
  count: number;
  chapters: PlanningStaleQueueChapter[];
}

// -----------------------------------------------------------------------
// Batch Refresh (Multi-chapter Flow Through) Types
// -----------------------------------------------------------------------

/** Request body for batch refresh preflight check. */
export interface BatchRefreshPreflightRequest {
  chapter_ids: string[];
}

/** Request body for batch refresh launch. */
export interface BatchRefreshLaunchRequest {
  chapter_ids: string[];
  note?: string;
}

/** Preflight result for a single chapter within a batch. */
export interface BatchRefreshPreflightItem {
  chapter_id: string;
  packet_id: string;
  eligible: boolean;
  reason: string | null;
  state?: string | null;
  title?: string | null;
  chapter_number?: number | null;
  requires_manual_edit_loss_warning: boolean;
  manual_word_count: number;
  manual_added_words: number;
  active_version_source: string | null;
  active_version_id: string | null;
  ai_base_version_id: string | null;
}

/** Response for batch refresh preflight check. */
export interface BatchRefreshPreflightResponse {
  project_id: string;
  requested_chapter_ids: string[];
  requested_count: number;
  eligible_count: number;
  ineligible_count: number;
  eligible_chapter_ids: string[];
  ineligible: Array<{ chapter_id: string; reason: string }>;
  chapter_preflights: BatchRefreshPreflightItem[];
  requires_confirmation: boolean;
}

/** Record of a single target chapter within a batch refresh run. */
export interface BatchRefreshTargetRecord {
  document_type: 'batch_refresh_target';
  target_id: string;
  run_id: string;
  project_id: string;
  requested_order_index: number;
  chapter_id: string;
  packet_id: string | null;
  status: 'queued' | 'running' | 'succeeded' | 'failed' | 'cancelled' | 'committed_pending_finalization';
  version_id: string | null;
  operation_receipt_id: string | null;
  prior_version_id: string | null;
  compare_version_id: string | null;
  writing_studio_path: string | null;
  error: string | null;
}

/** Record of a batch refresh (Flow Through) run. */
export interface BatchRefreshRunRecord {
  document_type: 'batch_refresh_run';
  run_id: string;
  snapshot_id: string | null;
  project_id: string;
  operation_family: 'batch_chapter_refresh';
  status:
    | 'queued'
    | 'running'
    | 'succeeded'
    | 'failed'
    | 'cancelled'
    | 'partially_succeeded'
    | 'committed_pending_finalization';
  initiated_at: string;
  completed_at: string | null;
  requested_chapter_ids: string[];
  target_ids: string[];
  target_count: number;
  succeeded_count: number;
  failed_count: number;
  successful_targets: string[];
  failed_targets: string[];
  writing_studio_path: string | null;
  snapshot: CompositionSnapshotRecord | null;
  targets: BatchRefreshTargetRecord[];
}

export interface BatchRefreshLaunchResponse {
  run: BatchRefreshRunRecord;
}

export interface BatchRefreshRunLookupResponse {
  document_type: 'batch_refresh_run';
  run_id: string;
  snapshot_id: string | null;
  project_id: string;
  operation_family: 'batch_chapter_refresh';
  status:
    | 'queued'
    | 'running'
    | 'succeeded'
    | 'failed'
    | 'cancelled'
    | 'partially_succeeded'
    | 'committed_pending_finalization';
  initiated_at: string;
  completed_at: string | null;
  requested_chapter_ids: string[];
  target_ids: string[];
  target_count: number;
  succeeded_count: number;
  failed_count: number;
  successful_targets: string[];
  failed_targets: string[];
  writing_studio_path: string | null;
  snapshot: CompositionSnapshotRecord | null;
  targets: BatchRefreshTargetRecord[];
  lookup_mode: 'running' | 'latest_terminal';
}

export interface BatchRefreshReviewContext {
  runId: string;
  successfulChapterIds: string[];
  currentIndex: number;
  compareVersionByChapterId: Record<string, string>;
  failedChapterIds: string[];
}
