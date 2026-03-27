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
  status?: string;
  providers?: string[];
  token_total?: number;
  cost_total?: number;
}

export interface RunDetail {
  checkpoint: Record<string, unknown>;
  timeline: Record<string, unknown>[];
  graph: { nodes: GraphNode[]; edges: GraphEdge[] };
  issues: Issue[];
  continuity: GraphNode[];
  artifacts: string[];
}

export interface GoldenPathStage {
  stage: string;
  status: string;
  artifact_ids: string[];
  summary: string;
  error?: string | null;
  duration_ms?: number;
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

export interface PlanningBoardChapter extends GoldenPathPlanningChapter {}

export interface PlanningBoardState {
  run_id: string;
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
}

export interface PlanningBoardIndexEntry {
  artifact_id: string;
  run_id: string;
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
  tokens: number;
  cost: number;
}

export interface GraphEdge {
  source: string;
  target: string;
}

export interface Issue {
  id: string;
  severity: string;
  description: string;
}

export interface ArtifactSummary {
  artifact_id: string;
  type: string;
  producer_step: string;
  checkpoint_id: string;
  project_id: string;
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
  [key: string]: unknown;
}

export interface ArtifactListResponse {
  artifacts: ArtifactSummary[];
}

export interface ArtifactDetailResponse {
  artifact_id?: string;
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
  manuscript_field?: string | null;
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
  revisions: string[];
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

export interface WorkstationGraphResponse {
  project_id: string;
  root_id: string;
  nodes: WorkstationBinderNode[];
  canonical_order: string[];
  revision: number;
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
  rows: PlanningRow[];
  canonical_order: string[];
  reorder_enabled: boolean;
  reorder_disabled_reason?: string | null;
  lock_status?: string;
  revision_id?: string;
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

// Pipeline Analytics types
export interface StageAggregate {
  stage: string;
  total_runs: number;
  pass_count: number;
  fail_count: number;
  pass_rate: number;
  avg_duration_ms: number;
  min_duration_ms: number;
  max_duration_ms: number;
  p95_duration_ms: number;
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
}
