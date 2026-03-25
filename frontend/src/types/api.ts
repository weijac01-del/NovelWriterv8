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
  artifact: Artifact;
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
  diff: string;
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
}
