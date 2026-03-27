import type {
  ArtifactDetailResponse,
  ArtifactEditorProfile,
  ArtifactListResponse,
  ArtifactSaveRequest,
  ArtifactSaveResponse,
  AnalyticsSummary,
  DashboardResponse,
  DiffResponse,
  HealthResponse,
  HistoryResponse,
  LineageResponse,
  QATrend,
  SearchResponse,
  ValidationResponse,
  ValidateAndLockResponse,
  RunDetail,
  GoldenPathRunDetail,
  RunSummary,
  ProviderConfig,
  BenchmarkRun,
  ExportFile,
  PlanningGridResponse,
  PlanningBoardIndexEntry,
  PlanningBoardState,
  WorkstationGraphResponse,
  WorkflowState,
} from '../types/api';

class ApiError extends Error {
  status: number;
  constructor(
    status: number,
    message: string,
  ) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const resp = await fetch(path, {
    headers: { 'Content-Type': 'application/json', ...options.headers as Record<string, string> },
    ...options,
  });
  const data = await resp.json();
  if (!resp.ok) {
    throw new ApiError(resp.status, data.error || data.detail || 'Request failed');
  }
  return data as T;
}

// Health
export const getHealth = () => request<HealthResponse>('/api/health');

// Dashboard
export const getDashboard = () => request<DashboardResponse>('/api/dashboard');

// Runs
export const getRuns = (params?: { status?: string; project_id?: string }) => {
  const qs = new URLSearchParams();
  if (params?.status) qs.set('status', params.status);
  if (params?.project_id) qs.set('project_id', params.project_id);
  const q = qs.toString();
  return request<{ runs: RunSummary[] }>(`/api/runs${q ? '?' + q : ''}`);
};

export const createRun = (pipeline: string, projectId: string) =>
  request<{ run_id: string; status: string }>('/api/runs', {
    method: 'POST',
    body: JSON.stringify({ pipeline, project_id: projectId }),
  });

export const createGoldenPathRun = (body: {
  seed_idea: string;
  title: string;
  genre: string;
  chapter_count: number;
  target_word_count: number;
}) =>
  request<GoldenPathRunDetail>('/api/golden-path/runs', {
    method: 'POST',
    body: JSON.stringify(body),
  });

export const getGoldenPathRun = (runId: string) =>
  request<GoldenPathRunDetail>(`/api/golden-path/runs/${encodeURIComponent(runId)}`);

export const getPlanningBoard = (runId: string) =>
  request<PlanningBoardState>(`/api/golden-path/runs/${encodeURIComponent(runId)}/planning-board`);

export const reorderPlanningBoard = (
  runId: string,
  chapterIds: string[],
  selectedChapterId: string | null,
  boardId?: string,
) =>
  request<PlanningBoardState>(
    `/api/golden-path/runs/${encodeURIComponent(runId)}/planning-board/reorder`,
    {
      method: 'POST',
      body: JSON.stringify({
        chapter_ids: chapterIds,
        selected_chapter_id: selectedChapterId,
        board_id: boardId,
      }),
    },
  );

export const getWorkflowState = (runId: string) =>
  request<WorkflowState>(`/api/golden-path/runs/${encodeURIComponent(runId)}/workflow-state`);

export const getPlanningBoards = () =>
  request<{ planning_boards: PlanningBoardIndexEntry[] }>('/api/planning-boards');

export const greenlightGoldenPathConcept = (runId: string, conceptId: string) =>
  request<GoldenPathRunDetail>(`/api/golden-path/runs/${encodeURIComponent(runId)}/greenlight`, {
    method: 'POST',
    body: JSON.stringify({ concept_id: conceptId }),
  });

export const lockAndContinueGoldenPath = (runId: string) =>
  request<GoldenPathRunDetail>(`/api/golden-path/runs/${encodeURIComponent(runId)}/lock-and-continue`, {
    method: 'POST',
  });

export const getRunDetail = (checkpointId: string) =>
  request<RunDetail>(`/api/runs/${encodeURIComponent(checkpointId)}`);

// Artifacts
export const getArtifacts = (params?: { query?: string; artifact_type?: string }) => {
  const qs = new URLSearchParams();
  if (params?.query) qs.set('query', params.query);
  if (params?.artifact_type) qs.set('artifact_type', params.artifact_type);
  const q = qs.toString();
  return request<ArtifactListResponse>(`/api/artifacts${q ? '?' + q : ''}`);
};

export const getArtifactDetail = (id: string) =>
  request<ArtifactDetailResponse>(`/api/artifacts/${encodeURIComponent(id)}`);
export const getArtifactEditorProfile = (id: string) =>
  request<ArtifactEditorProfile>(`/api/artifacts/${encodeURIComponent(id)}/editor-profile`);

export const saveArtifact = (id: string, body: ArtifactSaveRequest) =>
  request<ArtifactSaveResponse>(`/api/artifacts/${encodeURIComponent(id)}`, {
    method: 'POST',
    body: JSON.stringify(body),
  });

export const validateArtifact = (id: string, payload: Record<string, unknown>) =>
  request<ValidationResponse>(`/api/artifacts/${encodeURIComponent(id)}/validate`, {
    method: 'POST',
    body: JSON.stringify({ payload }),
  });

export const lockArtifact = (id: string) =>
  request<ArtifactDetailResponse>(`/api/artifacts/${encodeURIComponent(id)}/lock`, {
    method: 'POST',
  });

export const validateAndLockArtifact = (id: string) =>
  request<ValidateAndLockResponse>(
    `/api/artifacts/${encodeURIComponent(id)}/validate-lock`,
    {
      method: 'POST',
    },
  );

export const unlockArtifact = (id: string) =>
  request<ArtifactDetailResponse>(`/api/artifacts/${encodeURIComponent(id)}/unlock`, {
    method: 'POST',
  });

// Workstation
export const getWorkstationGraph = (projectId = 'PROJ-001') =>
  request<WorkstationGraphResponse>(`/api/workstation/project-graph?project_id=${encodeURIComponent(projectId)}`);

export const renameBinderNode = (nodeId: string, title: string, projectId = 'PROJ-001') =>
  request<{ ok: boolean; node_id: string; title: string }>(
    `/api/workstation/project-graph/rename?project_id=${encodeURIComponent(projectId)}`,
    {
      method: 'PATCH',
      body: JSON.stringify({ node_id: nodeId, title }),
    },
  );

export const reorderBinderNodes = (
  parentId: string,
  orderedIds: string[],
  options?: { projectId?: string; sortedMode?: boolean; filteredMode?: boolean },
) =>
  request<{ ok: boolean }>(
    `/api/workstation/project-graph/reorder?project_id=${encodeURIComponent(options?.projectId ?? 'PROJ-001')}`,
    {
      method: 'PATCH',
      body: JSON.stringify({
        parent_id: parentId,
        ordered_ids: orderedIds,
        sorted_mode: options?.sortedMode ?? false,
        filtered_mode: options?.filteredMode ?? false,
      }),
    },
  );

export const getPlanningGrid = (params?: { projectId?: string; specId?: string; sortBy?: string; filterStatus?: string }) => {
  const query = new URLSearchParams();
  query.set('project_id', params?.projectId ?? 'PROJ-001');
  if (params?.specId) query.set('spec_id', params.specId);
  if (params?.sortBy) query.set('sort_by', params.sortBy);
  if (params?.filterStatus) query.set('filter_status', params.filterStatus);
  return request<PlanningGridResponse>(`/api/workstation/planning-grid?${query.toString()}`);
};

export const updatePlanningRow = (
  rowId: string,
  payload: Record<string, unknown>,
  params?: { projectId?: string; specId?: string },
) => {
  const query = new URLSearchParams();
  query.set('project_id', params?.projectId ?? 'PROJ-001');
  if (params?.specId) query.set('spec_id', params.specId);
  return request<{ ok: boolean }>(`/api/workstation/planning-grid/${encodeURIComponent(rowId)}?${query.toString()}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  });
};

export const reorderPlanningRows = (
  orderedIds: string[],
  options?: { projectId?: string; specId?: string; sortedMode?: boolean; filteredMode?: boolean },
) => {
  const query = new URLSearchParams();
  query.set('project_id', options?.projectId ?? 'PROJ-001');
  if (options?.specId) query.set('spec_id', options.specId);
  return request<{ ok: boolean }>(`/api/workstation/planning-grid/reorder?${query.toString()}`, {
    method: 'POST',
    body: JSON.stringify({
      ordered_ids: orderedIds,
      sorted_mode: options?.sortedMode ?? false,
      filtered_mode: options?.filteredMode ?? false,
    }),
  });
};

export const getArtifactHistory = (id: string) =>
  request<HistoryResponse>(`/api/artifacts/${encodeURIComponent(id)}/history`);

export const getArtifactLineage = (id: string) =>
  request<LineageResponse>(`/api/artifacts/${encodeURIComponent(id)}/lineage`);

export const getArtifactDiff = (id: string, otherRevision: string) =>
  request<DiffResponse>(
    `/api/artifacts/${encodeURIComponent(id)}/diff/${encodeURIComponent(otherRevision)}`,
  );

// Search
export const globalSearch = (q: string) =>
  request<SearchResponse>(`/api/search?q=${encodeURIComponent(q)}`);

// Providers
export const getProviders = () =>
  request<{ providers: ProviderConfig[] }>('/api/providers');

// Benchmarks
export const getBenchmarks = () =>
  request<{ scenarios: Record<string, unknown>[]; runs: BenchmarkRun[] }>('/api/benchmarks');

// Export center
export const getExportCenter = () =>
  request<{ exports: ExportFile[] }>('/api/export-center');

// Examples
export const getExampleNovelSpec = () =>
  request<Record<string, unknown>>('/api/examples/novel-spec');

// Pipeline Analytics
export const getPipelineAnalytics = () =>
  request<AnalyticsSummary>('/api/analytics/pipeline');

export const getQATrends = () =>
  request<{ trends: QATrend[]; overall_pass_rate: number; revision_rate: number }>(
    '/api/analytics/qa-trends',
  );

export { ApiError };
