import type {
  ArtifactDetailResponse,
  ArtifactEditorProfile,
  ArtifactListResponse,
  ArtifactSaveRequest,
  ArtifactSaveResponse,
  AnalyticsSummary,
  ChapterPacketActionResponse,
  ChapterPacketBootstrapResponse,
  ChapterPacketListResponse,
  DashboardResponse,
  DiffResponse,
  EvaluationFinding,
  EvaluationScorecard,
  HealthResponse,
  HistoryResponse,
  LineageResponse,
  QATrend,
  RepairPlan,
  RuntimeControlCatalogResponse,
  RuntimeControlDetailResponse,
  RuntimeControlUpdateResponse,
  SearchResponse,
  ValidationResponse,
  ValidateAndLockResponse,
  RunDetail,
  GoldenPathRunDetail,
  RunSummary,
  ProjectRecord,
  ProviderConfig,
  BenchmarkRun,
  ExportFile,
  PlanningGridResponse,
  PlanningBoardIndexEntry,
  PlanningBoardState,
  WorkstationExportResponse,
  WorkstationGraphResponse,
  WritingStudioChapterListResponse,
  WorkflowState,
  GovernanceProjectSummary,
  GovernanceImpactReport,
  GovernanceReconcileRecord,
  GovernanceConsequenceItem,
  GovernanceReadiness,
  GovernanceGraphResponse,
  ProjectHandoffState,
  ModePolicyListResponse,
  ProjectModeResponse,
  ModeTransitionResponse,
  ModeWarningsResponse,
  ModeReadinessResponse,
  ModePolicyRecord,
  ChildDocumentListResponse,
  ChildDocumentResponse,
  ChildDocumentTypesResponse,
  MigrateResponse,
  FieldOwnershipResponse,
  RegisterGovernanceResponse,
  ChildDocumentExportReadiness,
  GovernedSurfaceBundle,
  GovernedFrameworkRegistry,
  ComposeChapterRequest,
  ComposeChapterResponse,
  ChapterComposeRunLookupResponse,
  CompositionRunRecord,
  RefreshRunRecord,
  ChapterRefreshRunLookupResponse,
  BatchRefreshPreflightRequest,
  BatchRefreshPreflightResponse,
  BatchRefreshLaunchRequest,
  BatchRefreshLaunchResponse,
  BatchRefreshRunRecord,
  ProjectBatchRefreshRunLookupResponse,
  WritingStudioProvenanceSummaryResponse,
  WritingStudioProvenanceRecordsResponse,
  WritingStudioOperationReceiptResponse,
  ChapterStaleStateResponse,
  RefreshPreflightResponse,
  PlanningStaleQueueResponse,
} from '../types/api';

import type { ChildDocumentType } from '../types/api';

import type {
  ChapterPacketPlanningPayload,
  PlanningNotesPayload,
  SceneCardPlanningPayload,
} from '../planning/authority';

export class ApiError extends Error {
  status: number;
  payload?: unknown;
  endpoint?: string;
  method?: string;
  errorCode?: string;
  constructor(
    status: number,
    message: string,
    payload?: unknown,
    endpoint?: string,
    method?: string,
    errorCode?: string,
  ) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.payload = payload;
    this.endpoint = endpoint;
    this.method = method;
    this.errorCode = errorCode;
  }
}

type GovernanceBlocker = {
  reason?: string;
  source_doc_state?: string;
  required_action?: string;
};

type GovernanceErrorPayload = {
  operation?: 'draft' | 'export' | 'lock' | string;
  project_id?: string;
  document_id?: string | null;
  blockers?: GovernanceBlocker[];
  warnings?: GovernanceBlocker[];
  mode_context?: {
    active_mode?: string;
    posture?: string;
  };
};

function formatGovernanceError(detail: GovernanceErrorPayload): string {
  const operationLabel = detail.operation ? `${detail.operation} blocked by governance` : 'Governance blocked operation';
  const blockers = (detail.blockers ?? [])
    .map((blocker) => {
      const reason = blocker.reason ?? 'Governance blocker';
      const action = blocker.required_action ? `Action: ${blocker.required_action}` : '';
      const source = blocker.source_doc_state ? `Source: ${blocker.source_doc_state}` : '';
      return [reason, action, source].filter(Boolean).join(' · ');
    })
    .filter(Boolean);
  if (blockers.length === 0) return operationLabel;
  return `${operationLabel}: ${blockers.join(' | ')}`;
}

function withProjectQuery(path: string, projectId?: string | null): string {
  if (!projectId) return path;
  const separator = path.includes('?') ? '&' : '?';
  return `${path}${separator}project_id=${encodeURIComponent(projectId)}`;
}

function requireProjectId(projectId: string | null | undefined, endpoint: string, method = 'GET'): string {
  if (typeof projectId === 'string' && projectId.trim().length > 0) return projectId;
  throw new ApiError(
    400,
    'Missing project_id for project-scoped endpoint.',
    { detail: 'project_id is required', error_code: 'missing_project', endpoint },
    endpoint,
    method,
    'missing_project',
  );
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  const resp = await fetch(path, {
    ...options,
    headers,
  });
  const text = await resp.text();
  let data: Record<string, unknown> | null = null;
  if (text) {
    try {
      data = JSON.parse(text) as Record<string, unknown>;
    } catch {
      data = { detail: text };
    }
  }
  if (!resp.ok) {
    const detail = data?.error ?? data?.detail ?? `${resp.status} ${resp.statusText}`;
    const structuredDetail = detail && typeof detail === 'object'
      ? detail as Record<string, unknown>
      : null;
    const errorCode = typeof data?.error_code === 'string'
      ? data.error_code
      : (
        typeof structuredDetail?.error_code === 'string'
          ? structuredDetail.error_code
          : (typeof structuredDetail?.code === 'string' ? structuredDetail.code : undefined)
      );
    const endpoint = typeof data?.endpoint === 'string' ? data.endpoint : path;
    const method = typeof data?.method === 'string' ? data.method : (options.method ?? 'GET');
    if (detail && typeof detail === 'object') {
      const governancePayload = detail as GovernanceErrorPayload;
      const message = Array.isArray(governancePayload.blockers)
        ? formatGovernanceError(governancePayload)
        : JSON.stringify(detail);
      throw new ApiError(resp.status, message, detail, endpoint, method, errorCode);
    }
    throw new ApiError(resp.status, String(detail || 'Request failed'), detail, endpoint, method, errorCode);
  }
  return (data ?? {}) as T;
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

export const getProjects = () =>
  request<{ projects: ProjectRecord[] }>('/api/projects');

export const createProject = (body: {
  title: string;
  workflow_mode: 'hybrid' | 'quick_draft';
  context: Record<string, string>;
}) =>
  request<ProjectRecord>('/api/projects', {
    method: 'POST',
    body: JSON.stringify(body),
  });

export const getProject = (projectId: string) =>
  request<ProjectRecord>(`/api/projects/${encodeURIComponent(projectId)}`);

export const provisionProjectBlueprint = (projectId: string) =>
  request<{
    project_id: string;
    spec_id: string | null;
    created: boolean;
    artifact: Record<string, unknown>;
  }>(`/api/projects/${encodeURIComponent(projectId)}/blueprint/provision`, {
    method: 'POST',
  });

export const getProjectHandoffState = (projectId: string) =>
  request<ProjectHandoffState>(`/api/projects/${encodeURIComponent(projectId)}/handoff-state`);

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
  use_ai_drafting?: boolean;
  structure_model_id?: string;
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

export const getPlanningBoards = (projectId?: string | null) =>
  request<{ planning_boards: PlanningBoardIndexEntry[] }>(
    withProjectQuery('/api/planning-boards', projectId),
  );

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
export const getArtifacts = (params?: {
  query?: string;
  artifact_type?: string;
  project_id?: string;
  run_id?: string;
  lock_status?: string;
  has_revisions?: boolean;
}) => {
  const qs = new URLSearchParams();
  if (params?.query) qs.set('query', params.query);
  if (params?.artifact_type) qs.set('artifact_type', params.artifact_type);
  if (params?.project_id) qs.set('project_id', params.project_id);
  if (params?.run_id) qs.set('run_id', params.run_id);
  if (params?.lock_status) qs.set('lock_status', params.lock_status);
  if (params?.has_revisions != null) qs.set('has_revisions', String(params.has_revisions));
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
export const getWorkstationGraph = (projectId: string) =>
  request<WorkstationGraphResponse>(
    `/api/workstation/project-graph?project_id=${encodeURIComponent(requireProjectId(projectId, '/api/workstation/project-graph'))}`,
  );

export const renameBinderNode = (nodeId: string, title: string, projectId : string) =>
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
    `/api/workstation/project-graph/reorder?project_id=${encodeURIComponent(options?.projectId ?? '')}`,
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

export const updateCheckpointDecision = (
  checkpointId: string,
  payload: { status: 'approved' | 'rejected' | 'pending' | 'defaulted'; note?: string | null },
  projectId : string,
) =>
  request<{ ok: boolean }>(
    `/api/workstation/checkpoints/${encodeURIComponent(checkpointId)}?project_id=${encodeURIComponent(projectId)}`,
    {
      method: 'PATCH',
      body: JSON.stringify(payload),
    },
  );

export const getRuntimeControlCatalog = (projectId : string) =>
  request<RuntimeControlCatalogResponse>(
    `/api/workstation/runtime-controls/catalog?project_id=${encodeURIComponent(projectId)}`,
  );

export const getRuntimeControlDetail = (controlPath: string, projectId : string) =>
  request<RuntimeControlDetailResponse>(
    `/api/workstation/runtime-controls/detail?control_path=${encodeURIComponent(controlPath)}&project_id=${encodeURIComponent(projectId)}`,
  );

export const updateRuntimeControl = (
  controlPath: string,
  payload: { selectedId: string; note?: string | null },
  projectId : string,
) =>
  request<RuntimeControlUpdateResponse>(
    `/api/workstation/runtime-controls/${encodeURIComponent(controlPath)}?project_id=${encodeURIComponent(projectId)}`,
    {
      method: 'PATCH',
      body: JSON.stringify({
        selected_id: payload.selectedId,
        note: payload.note ?? null,
      }),
    },
  );

export const createSpecChangeRequest = (
  payload: { rationale: string; requestedChanges: Array<Record<string, unknown>> },
  projectId : string,
) =>
  request<{ ok: boolean; request_id: string; artifact: Record<string, unknown> }>(
    `/api/workstation/spec-change-requests?project_id=${encodeURIComponent(projectId)}`,
    {
      method: 'POST',
      body: JSON.stringify({
        rationale: payload.rationale,
        requested_changes: payload.requestedChanges,
      }),
    },
  );

export const bootstrapChapterPackets = (projectId : string) =>
  request<ChapterPacketBootstrapResponse>(
    `/api/workstation/chapter-packets/bootstrap?project_id=${encodeURIComponent(requireProjectId(projectId, '/api/workstation/chapter-packets/bootstrap', 'POST'))}`,
    { method: 'POST' },
  );

export const getChapterPackets = (params?: { projectId?: string; packetId?: string }) => {
  const projectId = requireProjectId(params?.projectId, '/api/workstation/chapter-packets');
  const query = new URLSearchParams();
  query.set('project_id', projectId);
  if (params?.packetId) query.set('packet_id', params.packetId);
  return request<ChapterPacketListResponse>(`/api/workstation/chapter-packets?${query.toString()}`);
};

export const getChapterPacketDetail = (packetRef: string, projectId : string) =>
  request<{ project_id: string; packet: ChapterPacketListResponse['packets'][number]; release_state: ChapterPacketListResponse['release_state'] }>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}?project_id=${encodeURIComponent(projectId)}`,
  );

export const updateChapterPacket = (
  packetRef: string,
  payload: { manuscriptHtml: string; note?: string | null },
  projectId : string,
) =>
  request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}?project_id=${encodeURIComponent(projectId)}`,
    {
      method: 'PATCH',
      body: JSON.stringify({
        manuscript_html: payload.manuscriptHtml,
        note: payload.note ?? null,
      }),
    },
);

export const getWritingStudioChapters = (params?: { projectId?: string | null }) => {
  const projectId = requireProjectId(params?.projectId, '/api/writing-studio/chapters');
  return request<WritingStudioChapterListResponse>(
    `/api/writing-studio/chapters?project_id=${encodeURIComponent(projectId)}`,
  );
};

export const saveWritingStudioChapter = (
  chapterId: string,
  payload: { prose: string; note?: string },
  projectId?: string | null,
) => {
  const resolvedProjectId = requireProjectId(
    projectId,
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}`,
    'PATCH',
  );
  return request<{ ok: boolean }>(
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}?project_id=${encodeURIComponent(resolvedProjectId)}`,
    {
      method: 'PATCH',
      body: JSON.stringify(payload),
    },
  );
};

export const revertWritingStudioChapter = (
  chapterId: string,
  payload: { version_id: string; note?: string },
  projectId?: string | null,
) => {
  const resolvedProjectId = requireProjectId(
    projectId,
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}/revert`,
    'POST',
  );
  return request<{ ok: boolean }>(
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}/revert?project_id=${encodeURIComponent(resolvedProjectId)}`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    },
  );
};

export const getWritingStudioProvenanceSummary = (
  chapterId: string,
  params?: { projectId?: string | null; versionId?: string | null },
) => {
  const projectId = requireProjectId(
    params?.projectId,
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}/provenance-summary`,
  );
  const query = new URLSearchParams();
  query.set('project_id', projectId);
  if (params?.versionId) query.set('version_id', params.versionId);
  return request<WritingStudioProvenanceSummaryResponse>(
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}/provenance-summary?${query.toString()}`,
  );
};

export const getWritingStudioProvenanceRecords = (
  chapterId: string,
  params?: { projectId?: string | null; versionId?: string | null },
) => {
  const projectId = requireProjectId(
    params?.projectId,
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}/provenance-records`,
  );
  const query = new URLSearchParams();
  query.set('project_id', projectId);
  if (params?.versionId) query.set('version_id', params.versionId);
  return request<WritingStudioProvenanceRecordsResponse>(
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}/provenance-records?${query.toString()}`,
  );
};

export const getWritingStudioOperationReceipt = (
  chapterId: string,
  params?: { projectId?: string | null; versionId?: string | null },
) => {
  const projectId = requireProjectId(
    params?.projectId,
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}/operation-receipt`,
  );
  const query = new URLSearchParams();
  query.set('project_id', projectId);
  if (params?.versionId) query.set('version_id', params.versionId);
  return request<WritingStudioOperationReceiptResponse>(
    `/api/writing-studio/chapters/${encodeURIComponent(chapterId)}/operation-receipt?${query.toString()}`,
  );
};

export const getPlanningStudioChapterStaleState = (
  chapterId: string,
  projectId?: string | null,
) => {
  const resolvedProjectId = requireProjectId(
    projectId,
    `/api/planning-studio/chapters/${encodeURIComponent(chapterId)}/stale-state`,
  );
  return request<ChapterStaleStateResponse>(
    `/api/planning-studio/chapters/${encodeURIComponent(chapterId)}/stale-state?project_id=${encodeURIComponent(resolvedProjectId)}`,
  );
};

export const getPlanningStudioRefreshPreflight = (
  chapterId: string,
  projectId?: string | null,
) => {
  const resolvedProjectId = requireProjectId(
    projectId,
    `/api/planning-studio/chapters/${encodeURIComponent(chapterId)}/refresh-preflight`,
  );
  return request<RefreshPreflightResponse>(
    `/api/planning-studio/chapters/${encodeURIComponent(chapterId)}/refresh-preflight?project_id=${encodeURIComponent(resolvedProjectId)}`,
  );
};

export interface ChapterDraftImportPreviewResponse {
  ok: boolean;
  filename: string;
  file_type: string;
  preview_content: string;
  word_count: number;
  warnings: string[];
}

export const importChapterDraftPreview = async (
  file: File,
  projectId: string,
): Promise<ChapterDraftImportPreviewResponse> => {
  const endpoint = '/api/workstation/chapter-import/preview';
  const resolvedProjectId = requireProjectId(projectId, endpoint, 'POST');
  const url = `${endpoint}?project_id=${encodeURIComponent(resolvedProjectId)}`;
  const formData = new FormData();
  formData.append('file', file);
  return request<ChapterDraftImportPreviewResponse>(url, { method: 'POST', body: formData });
};

export const updateChapterPacketPlanning = (
  packetRef: string,
  payload: ChapterPacketPlanningPayload,
  projectId : string,
) =>
  request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/planning?project_id=${encodeURIComponent(requireProjectId(projectId, `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/planning`, 'PATCH'))}`,
    {
      method: 'PATCH',
      body: JSON.stringify(payload),
    },
  );

export const draftChapterPacket = (packetRef: string, projectId : string) =>
  request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/draft?project_id=${encodeURIComponent(projectId)}`,
    { method: 'POST' },
  );

export const reviewChapterPacketContinuity = (
  packetRef: string,
  payload: { decisions: Array<{ proposalId: string; decision: 'commit' | 'reject' }>; note?: string | null },
  projectId : string,
) =>
  request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/continuity/review?project_id=${encodeURIComponent(projectId)}`,
    {
      method: 'POST',
      body: JSON.stringify({
        decisions: payload.decisions.map((item) => ({
          proposal_id: item.proposalId,
          decision: item.decision,
        })),
        note: payload.note ?? null,
      }),
    },
  );

export const rerunChapterPacketQa = (packetRef: string, projectId : string) =>
  request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/qa-rerun?project_id=${encodeURIComponent(projectId)}`,
    { method: 'POST' },
  );

export const reviseChapterPacket = (
  packetRef: string,
  payload: { lane: 'developmental' | 'continuity' | 'line'; taskIds?: string[]; note?: string | null },
  projectId : string,
) =>
  request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/revision?project_id=${encodeURIComponent(projectId)}`,
    {
      method: 'POST',
      body: JSON.stringify({
        lane: payload.lane,
        task_ids: payload.taskIds ?? [],
        note: payload.note ?? null,
      }),
    },
  );

export const regenerateChapterPacket = (packetRef: string, projectId : string) =>
  request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/regenerate?project_id=${encodeURIComponent(projectId)}`,
    { method: 'POST' },
  );

export const approveChapterPacket = (
  packetRef: string,
  payload: { status: 'approved' | 'rejected'; note?: string | null },
  projectId : string,
) =>
  request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/approval?project_id=${encodeURIComponent(projectId)}`,
    {
      method: 'POST',
      body: JSON.stringify({
        status: payload.status,
        note: payload.note ?? null,
      }),
    },
  );

export const revertChapterPacketDraftVersion = (
  packetRef: string,
  payload: { version_id: string; note?: string },
  projectId?: string | null,
) => {
  const resolvedProjectId = requireProjectId(
    projectId,
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/revert`,
    'POST',
  );
  return request<ChapterPacketActionResponse>(
    `/api/workstation/chapter-packets/${encodeURIComponent(packetRef)}/revert?project_id=${encodeURIComponent(resolvedProjectId)}`,
    {
      method: 'POST',
      body: JSON.stringify(payload),
    },
  );
};

export const getPlanningGrid = (params?: { projectId?: string; specId?: string; sortBy?: string; filterStatus?: string }) => {
  const projectId = requireProjectId(params?.projectId, '/api/workstation/planning-grid');
  const query = new URLSearchParams();
  query.set('project_id', projectId);
  if (params?.specId) query.set('spec_id', params.specId);
  if (params?.sortBy) query.set('sort_by', params.sortBy);
  if (params?.filterStatus) query.set('filter_status', params.filterStatus);
  return request<PlanningGridResponse>(`/api/workstation/planning-grid?${query.toString()}`);
};

export const updatePlanningRow = (
  rowId: string,
  payload: SceneCardPlanningPayload,
  params?: { projectId?: string; specId?: string },
) => {
  const projectId = requireProjectId(
    params?.projectId,
    `/api/workstation/planning-grid/${encodeURIComponent(rowId)}`,
    'PATCH',
  );
  const query = new URLSearchParams();
  query.set('project_id', projectId);
  if (params?.specId) query.set('spec_id', params.specId);
  return request<{ ok: boolean }>(`/api/workstation/planning-grid/${encodeURIComponent(rowId)}?${query.toString()}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  });
};

export const updatePlanningDocumentNotes = (
  documentKind: 'sequence_notes' | 'planning_notes',
  payload: PlanningNotesPayload,
  params?: { projectId?: string; specId?: string },
) => {
  const projectId = requireProjectId(
    params?.projectId,
    `/api/workstation/planning-documents/${encodeURIComponent(documentKind)}`,
    'PATCH',
  );
  const query = new URLSearchParams();
  query.set('project_id', projectId);
  if (params?.specId) query.set('spec_id', params.specId);
  return request<{ ok: boolean; document_kind: string; notes: string; revision_id?: string }>(
    `/api/workstation/planning-documents/${encodeURIComponent(documentKind)}?${query.toString()}`,
    {
      method: 'PATCH',
      body: JSON.stringify(payload),
    },
  );
};

export const reorderPlanningRows = (
  orderedIds: string[],
  options?: { projectId?: string; specId?: string; sortedMode?: boolean; filteredMode?: boolean },
) => {
  const projectId = requireProjectId(
    options?.projectId,
    '/api/workstation/planning-grid/reorder',
    'POST',
  );
  const query = new URLSearchParams();
  query.set('project_id', projectId);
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

export const exportWorkstationPackage = (
  payload: {
    scope: 'artifact' | 'checkpoint' | 'project' | 'release';
    artifactId?: string | null;
    checkpointId?: string | null;
  },
  projectId : string,
) =>
  request<WorkstationExportResponse>(`/api/workstation/export-package?project_id=${encodeURIComponent(projectId)}`, {
    method: 'POST',
    body: JSON.stringify({
      scope: payload.scope,
      artifact_id: payload.artifactId ?? null,
      checkpoint_id: payload.checkpointId ?? null,
    }),
  });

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

/** Returns the URL for downloading all project files as a zip. */
export const downloadExportZip = (runId: string): string =>
  `/api/export-center/zip?run_id=${encodeURIComponent(runId)}`;

// Examples
export const getExampleNovelSpec = () =>
  request<Record<string, unknown>>('/api/examples/novel-spec');

// Pipeline Analytics
export const getPipelineAnalytics = () =>
  request<AnalyticsSummary>('/api/analytics/pipeline');

export const getProjectPipelineAnalytics = (projectId: string) =>
  request<AnalyticsSummary>(withProjectQuery('/api/analytics/pipeline', projectId));

export const getQATrends = () =>
  request<{ trends: QATrend[]; overall_pass_rate: number; revision_rate: number }>(
    '/api/analytics/qa-trends',
  );

export const getProjectQATrends = (projectId: string) =>
  request<{ trends: QATrend[]; overall_pass_rate: number; revision_rate: number }>(
    withProjectQuery('/api/analytics/qa-trends', projectId),
  );

// Evaluation & Repair subsystem
export const getEvaluationCategories = () =>
  request<{ categories: Record<string, { evaluator_id: string; required_inputs: string[]; output_schema: string }[]> }>(
    '/api/evaluation/categories',
  );

export const runEvaluation = (body: {
  artifact_id: string;
  artifact_type?: string;
  text?: string;
  artifacts?: Record<string, unknown>;
  context?: Record<string, unknown>;
  categories?: string[];
}) =>
  request<{ scorecard: EvaluationScorecard }>('/api/evaluation/run', {
    method: 'POST',
    body: JSON.stringify(body),
  });

export const getRepairPlan = (body: {
  artifact_id: string;
  artifact_type?: string;
  text?: string;
  artifacts?: Record<string, unknown>;
  context?: Record<string, unknown>;
}) =>
  request<{ scorecard: EvaluationScorecard; repair_plan: RepairPlan }>('/api/evaluation/repair-plan', {
    method: 'POST',
    body: JSON.stringify(body),
  });

export const getScorecard = (artifactId: string) =>
  request<{ scorecard: EvaluationScorecard }>(`/api/evaluation/scorecard/${encodeURIComponent(artifactId)}`);

export const getFindings = (artifactId: string) =>
  request<{ findings: EvaluationFinding[] }>(`/api/evaluation/findings/${encodeURIComponent(artifactId)}`);

export const createRepairPlan = (body: {
  artifact_id: string;
  scorecard?: Record<string, unknown>;
  findings?: Record<string, unknown>[];
}) =>
  request<{ repair_plan: RepairPlan }>('/api/repair/plan', {
    method: 'POST',
    body: JSON.stringify(body),
  });

// ---------------------------------------------------------------------------
// Phase 3 — Governance Engine API
// ---------------------------------------------------------------------------

export const getGovernanceSummary = (projectId: string, documentId?: string) => {
  const params = documentId ? `?document_id=${encodeURIComponent(documentId)}` : '';
  return request<GovernanceProjectSummary>(
    `/api/governance/${encodeURIComponent(projectId)}/summary${params}`,
  );
};

export const getGovernanceImpactReports = (projectId: string) =>
  request<GovernanceImpactReport[]>(
    `/api/governance/${encodeURIComponent(projectId)}/impact-reports`,
  );

export const getGovernanceImpactReport = (projectId: string, reportId: string) =>
  request<GovernanceImpactReport>(
    `/api/governance/${encodeURIComponent(projectId)}/impact-reports/${encodeURIComponent(reportId)}`,
  );

export const getGovernanceReconcileRecords = (projectId: string, documentId?: string) => {
  const params = documentId ? `?document_id=${encodeURIComponent(documentId)}` : '';
  return request<GovernanceReconcileRecord[]>(
    `/api/governance/${encodeURIComponent(projectId)}/reconcile${params}`,
  );
};

export const resolveGovernanceReconcile = (projectId: string, recordId: string, resolutionOutcome: string) =>
  request<GovernanceReconcileRecord>(
    `/api/governance/${encodeURIComponent(projectId)}/reconcile/${encodeURIComponent(recordId)}/resolve`,
    { method: 'POST', body: JSON.stringify({ resolution_outcome: resolutionOutcome, actor: 'user' }) },
  );

export const dismissGovernanceReconcile = (projectId: string, recordId: string) =>
  request<GovernanceReconcileRecord>(
    `/api/governance/${encodeURIComponent(projectId)}/reconcile/${encodeURIComponent(recordId)}/dismiss`,
    { method: 'POST', body: JSON.stringify({ actor: 'user' }) },
  );

export const getGovernanceExportReadiness = (projectId: string) =>
  request<GovernanceReadiness>(
    `/api/governance/${encodeURIComponent(projectId)}/readiness/export`,
  );

export const getGovernanceDraftReadiness = (projectId: string, documentId: string) =>
  request<GovernanceReadiness>(
    `/api/governance/${encodeURIComponent(projectId)}/readiness/draft/${encodeURIComponent(documentId)}`,
  );

export const getGovernanceConsequences = (projectId: string, documentId: string) =>
  request<GovernanceConsequenceItem[]>(
    `/api/governance/${encodeURIComponent(projectId)}/consequences/${encodeURIComponent(documentId)}`,
  );

export const getGovernanceGraph = (projectId: string) =>
  request<GovernanceGraphResponse>(
    `/api/governance/${encodeURIComponent(projectId)}/graph`,
  );

// ---------------------------------------------------------------------------
// Mode policy API
// ---------------------------------------------------------------------------

export const getModePolicies = () =>
  request<ModePolicyListResponse>('/api/mode-policy');

export const getModePolicy = (mode: string) =>
  request<ModePolicyRecord & { requested_mode: string; resolved_to_default: boolean; available: boolean; deferred: boolean }>(
    `/api/mode-policy/${encodeURIComponent(mode)}`,
  );

export const getProjectMode = (projectId: string) =>
  request<ProjectModeResponse>(
    `/api/projects/${encodeURIComponent(projectId)}/mode`,
  );

export const setProjectMode = (
  projectId: string,
  targetMode: string,
  context?: {
    has_planning_work?: boolean;
    has_draft_work?: boolean;
    has_locked_documents?: boolean;
    has_unresolved_governance?: boolean;
  },
) =>
  request<ModeTransitionResponse>(
    `/api/projects/${encodeURIComponent(projectId)}/mode`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ target_mode: targetMode, ...context }),
    },
  );

export const getProjectModeWarnings = (
  projectId: string,
  params?: {
    has_stale_documents?: boolean;
    has_missing_required?: boolean;
    has_unlocked_blueprint?: boolean;
    has_unresolved_governance?: boolean;
  },
) => {
  const searchParams = new URLSearchParams();
  if (params?.has_stale_documents) searchParams.set('has_stale_documents', 'true');
  if (params?.has_missing_required) searchParams.set('has_missing_required', 'true');
  if (params?.has_unlocked_blueprint) searchParams.set('has_unlocked_blueprint', 'true');
  if (params?.has_unresolved_governance) searchParams.set('has_unresolved_governance', 'true');
  const qs = searchParams.toString();
  return request<ModeWarningsResponse>(
    `/api/projects/${encodeURIComponent(projectId)}/mode/warnings${qs ? `?${qs}` : ''}`,
  );
};

export const getProjectModeReadiness = (
  projectId: string,
  params?: { blueprint_locked?: boolean; blueprint_approved?: boolean },
) => {
  const searchParams = new URLSearchParams();
  if (params?.blueprint_locked) searchParams.set('blueprint_locked', 'true');
  if (params?.blueprint_approved) searchParams.set('blueprint_approved', 'true');
  const qs = searchParams.toString();
  return request<ModeReadinessResponse>(
    `/api/projects/${encodeURIComponent(projectId)}/mode/readiness${qs ? `?${qs}` : ''}`,
  );
};

// ---------------------------------------------------------------------------
// Phase 5 — Child Document API
// ---------------------------------------------------------------------------

export const getChildDocumentTypes = () =>
  request<ChildDocumentTypesResponse>('/api/child-documents/types');

export const getChildDocumentLabels = () =>
  request<{ labels: Record<string, string>; descriptions: Record<string, string> }>(
    '/api/child-documents/labels',
  );

export const listChildDocuments = (projectId: string, documentType?: ChildDocumentType) => {
  const qs = documentType ? `?document_type=${encodeURIComponent(documentType)}` : '';
  return request<ChildDocumentListResponse>(
    `/api/child-documents/${encodeURIComponent(projectId)}${qs}`,
  );
};

export const getChildDocument = (projectId: string, documentType: ChildDocumentType) =>
  request<ChildDocumentResponse>(
    `/api/child-documents/${encodeURIComponent(projectId)}/${encodeURIComponent(documentType)}`,
  );

export const saveChildDocument = (
  projectId: string,
  documentType: ChildDocumentType,
  body: Record<string, unknown>,
) =>
  request<ChildDocumentResponse>(
    `/api/child-documents/${encodeURIComponent(projectId)}/${encodeURIComponent(documentType)}`,
    { method: 'PUT', body: JSON.stringify(body), headers: { 'Content-Type': 'application/json' } },
  );

export const migrateBlueprint = (projectId: string, blueprint: Record<string, unknown>) =>
  request<MigrateResponse>(
    `/api/child-documents/${encodeURIComponent(projectId)}/migrate`,
    {
      method: 'POST',
      body: JSON.stringify({ project_id: projectId, blueprint }),
      headers: { 'Content-Type': 'application/json' },
    },
  );

export const getFieldOwnership = (projectId: string) =>
  request<FieldOwnershipResponse>(
    `/api/child-documents/${encodeURIComponent(projectId)}/field-ownership`,
  );

export const registerChildGovernance = (projectId: string, blueprintId: string) =>
  request<RegisterGovernanceResponse>(
    `/api/child-documents/${encodeURIComponent(projectId)}/register-governance`,
    {
      method: 'POST',
      body: JSON.stringify({ project_id: projectId, blueprint_id: blueprintId }),
      headers: { 'Content-Type': 'application/json' },
    },
  );

export const getChildDocumentExportReadiness = (projectId: string) =>
  request<ChildDocumentExportReadiness>(
    `/api/child-documents/${encodeURIComponent(projectId)}/export-readiness`,
  );

// ---------------------------------------------------------------------------
// Governed content system
// ---------------------------------------------------------------------------

export type GovernedSurfaceName =
  | 'blueprint'
  | 'guided_workflow'
  | 'planning_studio'
  | 'writing_studio'
  | 'reference_panels';

export const getGovernedSurfaceBundle = (surface: GovernedSurfaceName) =>
  request<GovernedSurfaceBundle>(
    `/api/governed-content/surface-bundle/${encodeURIComponent(surface)}`,
  );

export const getGovernedFrameworkRegistry = () =>
  request<GovernedFrameworkRegistry>('/api/governed-content/framework-registry');

// ---------------------------------------------------------------------------
// V2 Planning-Document Import (Wave 1: Chapter Packets only)
// ---------------------------------------------------------------------------

export interface V2ImportResponse {
  review_artifact: {
    target_summary: string;
    result_status: string;
    parsed_fields: Record<string, unknown>;
    synthesized_preview: string;
    warnings: string[];
    open_questions: string[];
    unmapped_source_material: string[];
    validation_failures: Array<{
      error_code: string;
      message: string;
      field_path?: string | null;
      severity: string;
    }>;
    classification: string;
  };
  envelope: Record<string, unknown> | null;
  mapped_fields?: Record<string, unknown>;
}

export interface V2CommitResponse {
  success: boolean;
  committed_fields: Record<string, unknown>;
  document_kind: string;
  document_id: string;
  error?: string;
}

export interface V2GeneratePromptResponse {
  content: string;
  filename: string;
}

export const v2ImportFile = async (
  file: File,
  projectId: string,
  documentKind: string,
  documentId: string,
): Promise<V2ImportResponse> => {
  const endpoint = '/api/planning/v2/import';
  const resolvedProjectId = requireProjectId(projectId, endpoint, 'POST');
  const params = new URLSearchParams({
    project_id: resolvedProjectId,
    document_kind: documentKind,
    document_id: documentId,
  });
  const formData = new FormData();
  formData.append('file', file);
  return request<V2ImportResponse>(`${endpoint}?${params}`, { method: 'POST', body: formData });
};

export const v2CommitImport = async (
  projectId: string,
  documentKind: string,
  documentId: string,
  envelope: Record<string, unknown>,
): Promise<V2CommitResponse> => {
  return request<V2CommitResponse>('/api/planning/v2/commit', {
    method: 'POST',
    body: JSON.stringify({
      project_id: projectId,
      document_kind: documentKind,
      document_id: documentId,
      envelope,
    }),
  });
};

export const v2GeneratePrompt = async (
  projectId: string,
  documentKind: string,
  documentId: string,
  targetLabel: string,
  extraContext?: string,
): Promise<V2GeneratePromptResponse> => {
  return request<V2GeneratePromptResponse>('/api/planning/v2/generate-prompt', {
    method: 'POST',
    body: JSON.stringify({
      project_id: projectId,
      document_kind: documentKind,
      document_id: documentId,
      target_label: targetLabel,
      extra_context: extraContext ?? '',
    }),
  });
};

// ---------------------------------------------------------------------------
// Planning Studio — Chapter Composition (first-pass serial backbone)
// ADR 0003 / docs 13-15
// ---------------------------------------------------------------------------

/**
 * Initiate a Chapter Composition run from Planning Studio.
 *
 * Planning Studio is the only canonical surface that may start composition.
 * A failed gateway check or composition error is returned as a successful HTTP
 * response with ``status: "failed"`` and an ``error`` field — never a hard
 * HTTP error — so callers can always inspect the run record.
 */
export const composeChapter = (
  projectId: string,
  body: ComposeChapterRequest,
): Promise<ComposeChapterResponse> => {
  const endpoint = withProjectQuery('/api/planning-studio/compose-chapter', projectId);
  return request<ComposeChapterResponse>(endpoint, {
    method: 'POST',
    body: JSON.stringify(body),
  });
};

/**
 * Retrieve a composition run record with its embedded snapshot.
 *
 * Returns the full run record plus the snapshot captured at initiation.
 * Fails with 404 if the run does not exist or does not belong to the project.
 */
export const getComposeRun = (
  runId: string,
  projectId: string,
): Promise<CompositionRunRecord> => {
  const endpoint = withProjectQuery(
    `/api/planning-studio/compose-runs/${encodeURIComponent(runId)}`,
    projectId,
  );
  return request<CompositionRunRecord>(endpoint);
};

/**
 * Resolve a chapter's currently running compose run, else its latest terminal run.
 *
 * This enables recovery when a compose POST response is lost before the caller
 * receives a run_id.
 */
export const getChapterComposeRun = (
  chapterId: string,
  projectId: string,
): Promise<ChapterComposeRunLookupResponse> => {
  const endpoint = withProjectQuery(
    `/api/planning-studio/chapters/${encodeURIComponent(chapterId)}/compose-run`,
    projectId,
  );
  return request<ChapterComposeRunLookupResponse>(endpoint);
};

export const refreshChapter = (
  projectId: string,
  body: ComposeChapterRequest,
): Promise<ComposeChapterResponse> => {
  const endpoint = withProjectQuery('/api/planning-studio/refresh-chapter', projectId);
  return request<ComposeChapterResponse>(endpoint, {
    method: 'POST',
    body: JSON.stringify(body),
  });
};

export const getRefreshPreflight = (
  chapterId: string,
  projectId: string,
): Promise<RefreshPreflightResponse> => {
  const endpoint = withProjectQuery(
    `/api/planning-studio/chapters/${encodeURIComponent(chapterId)}/refresh-preflight`,
    projectId,
  );
  return request<RefreshPreflightResponse>(endpoint);
};

export const getChapterStaleState = (
  chapterId: string,
  projectId: string,
): Promise<ChapterStaleStateResponse> => {
  const endpoint = withProjectQuery(
    `/api/planning-studio/chapters/${encodeURIComponent(chapterId)}/stale-state`,
    projectId,
  );
  return request<ChapterStaleStateResponse>(endpoint);
};

export const getPlanningStaleQueue = (projectId: string): Promise<PlanningStaleQueueResponse> => {
  const endpoint = withProjectQuery('/api/planning-studio/stale-queue', projectId);
  return request<PlanningStaleQueueResponse>(endpoint);
};

export const getRefreshRun = (
  runId: string,
  projectId: string,
): Promise<RefreshRunRecord> => {
  const endpoint = withProjectQuery(
    `/api/planning-studio/refresh-runs/${encodeURIComponent(runId)}`,
    projectId,
  );
  return request<RefreshRunRecord>(endpoint);
};

export const getChapterRefreshRun = (
  chapterId: string,
  projectId: string,
): Promise<ChapterRefreshRunLookupResponse> => {
  const endpoint = withProjectQuery(
    `/api/planning-studio/chapters/${encodeURIComponent(chapterId)}/refresh-run`,
    projectId,
  );
  return request<ChapterRefreshRunLookupResponse>(endpoint);
};

// -----------------------------------------------------------------------
// Batch Refresh (Multi-chapter Flow Through) API
// -----------------------------------------------------------------------

/**
 * Check batch refresh eligibility and warnings for multiple chapters.
 *
 * Returns per-chapter eligibility, manual-edit-loss warnings, and
 * aggregated confirmation requirements before batch execution.
 */
export const getBatchRefreshPreflight = (
  projectId: string,
  chapterIds: string[],
): Promise<BatchRefreshPreflightResponse> => {
  const endpoint = withProjectQuery('/api/planning-studio/refresh-chapters/preflight', projectId);
  return request<BatchRefreshPreflightResponse>(endpoint, {
    method: 'POST',
    body: JSON.stringify({ chapter_ids: chapterIds } satisfies BatchRefreshPreflightRequest),
  });
};

/**
 * Execute batch refresh (Flow Through) across multiple chapters.
 *
 * Creates one parent batch run, executes refresh per target chapter,
 * and returns per-target success/failure truth with entry path.
 */
export const launchBatchRefresh = (
  projectId: string,
  chapterIds: string[],
  note?: string,
): Promise<BatchRefreshLaunchResponse> => {
  const endpoint = withProjectQuery('/api/planning-studio/refresh-chapters', projectId);
  return request<BatchRefreshLaunchResponse>(endpoint, {
    method: 'POST',
    body: JSON.stringify({ chapter_ids: chapterIds, note } satisfies BatchRefreshLaunchRequest),
  });
};

export const batchRefreshChapters = launchBatchRefresh;

/**
 * Retrieve a batch refresh run by ID with all target details.
 */
export const getBatchRefreshRun = (
  runId: string,
  projectId: string,
): Promise<BatchRefreshRunRecord> => {
  const endpoint = withProjectQuery(
    `/api/planning-studio/batch-refresh-runs/${encodeURIComponent(runId)}`,
    projectId,
  );
  return request<BatchRefreshRunRecord>(endpoint);
};

/**
 * Project-scoped recovery: returns active running batch or latest terminal batch.
 *
 * Use this to recover batch state when a launch POST response was lost.
 */
export const getProjectBatchRefreshRun = (
  projectId: string,
): Promise<ProjectBatchRefreshRunLookupResponse> => {
  const endpoint = withProjectQuery('/api/planning-studio/batch-refresh-run', projectId);
  return request<ProjectBatchRefreshRunLookupResponse>(endpoint);
};
