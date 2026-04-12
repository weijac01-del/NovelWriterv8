import { useEffect, useMemo, useState, type ComponentProps, type ReactElement, type ReactNode } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Tree } from 'react-arborist';
import { AgGridReact } from '@ag-grid-community/react';
import { ClientSideRowModelModule } from '@ag-grid-community/client-side-row-model';
import type { ColDef, RowDragEndEvent } from '@ag-grid-community/core';
import { Group, Panel, Separator } from 'react-resizable-panels';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  approveChapterPacket,
  bootstrapChapterPackets,
  createSpecChangeRequest,
  draftChapterPacket,
  exportWorkstationPackage,
  getArtifactDetail,
  getArtifactDiff,
  getArtifactEditorProfile,
  getArtifactHistory,
  getArtifactLineage,
  getChapterPackets,
  getPlanningGrid,
  getRuntimeControlDetail,
  getWorkstationGraph,
  getWorkflowState,
  regenerateChapterPacket,
  renameBinderNode,
  reorderBinderNodes,
  reorderPlanningRows,
  rerunChapterPacketQa,
  reviewChapterPacketContinuity,
  reviseChapterPacket,
  saveArtifact,
  setProjectMode,
  unlockArtifact,
  updateChapterPacket,
  updateCheckpointDecision,
  updatePlanningRow,
  updateRuntimeControl,
  validateArtifact,
  getArtifacts,
  validateAndLockArtifact
} from '../api/client';
import type {
  ChapterPacket,
  GoverningObligation,
  GoverningReference,
  PlanningRow,
  RuntimeControlSurface,
  ValidationError,
  WorkstationBinderNode,
  WorkstationCheckpointState,
} from '../types/api';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { Badge } from '../components/shared/Badge';
import { DiffPanel } from '../components/shared/DiffPanel';
import { EmptyState } from '../components/shared/EmptyState';
import { GovernanceSummary } from '../components/shared/GovernanceSummary';
import { ImpactSummary } from '../components/shared/ImpactSummary';
import { GovernancePanel } from '../components/shared/GovernancePanel';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import ModeIndicator from '../components/shared/ModeIndicator';
import ModeTransitionDialog from '../components/shared/ModeTransitionDialog';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { RevisionTimeline } from '../components/shared/RevisionTimeline';
import { ValidationCallout } from '../components/shared/ValidationCallout';
import { BlueprintGuidedEditor } from '../components/editor/BlueprintGuidedEditor';
import { JsonFormsArtifactEditor } from '../components/editor/JsonFormsArtifactEditor';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';
import { EditorialPostureSummary } from '../components/workstation/EditorialPostureSummary';
import { RuntimeControlDetailSummary } from '../components/workstation/RuntimeControlDetailSummary';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { buildReferenceArtifacts } from '../utils/workstationReferences';
import {
  formatApprovalStatus,
  formatArtifactType,
  formatLockStatus,
  formatPlanningModel,
  formatProposalStatus,
  formatQAStatus,
  formatQueueState,
  formatReviewStatus,
  formatRevisionLane,
  formatRevisionTaskStatus,
  formatSpecLockLabel,
  formatWorkflowStatus,
} from '../utils/displayLabels';
import { buildProjectPath } from '../utils/projectRoutes';
import { classifyApiError, describeApiError } from '../utils/apiErrors';
import '../styles/workspace-density.css';

/** Inline disclosure widget used inside the chapter console — replaces <details> */
function ConsoleDisclosure({ title, children }: { title: string; children: ReactNode }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="ws-console-section ws-console-disclosure">
      <button
        type="button"
        className="ws-console-disclosure-trigger"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
      >
        <span>{title}</span>
        <span className="ws-disclosure-chevron" aria-hidden="true" style={{ transform: open ? 'rotate(180deg)' : 'rotate(0)' }}>▾</span>
      </button>
      {open && <div className="ws-console-disclosure-body">{children}</div>}
    </div>
  );
}

interface BinderNodeData extends WorkstationBinderNode {
  children?: BinderNodeData[];
}

type PanelGroupProps = Omit<ComponentProps<typeof Group>, 'orientation'> & {
  direction: 'horizontal' | 'vertical';
};

function PanelGroup({ direction, ...props }: PanelGroupProps): ReactElement {
  return <Group orientation={direction} {...props} />;
}

function PanelResizeHandle(props: ComponentProps<typeof Separator>): ReactElement {
  return <Separator {...props} />;
}

function WorkstationDisclosureCard({
  title,
  summary,
  detail,
  badge,
  open,
  onToggle,
  children,
}: {
  title: string;
  summary?: string | null;
  detail?: string | null;
  badge?: ReactNode;
  open: boolean;
  onToggle: () => void;
  children: ReactNode;
}) {
  return (
    <div className="card ws-disclosure-card ws-density-card">
      <button
        type="button"
        className="ws-disclosure-trigger"
        aria-label={title}
        aria-expanded={open}
        onClick={onToggle}
      >
        <span className="ws-disclosure-copy">
          <span className="ws-disclosure-title">{title}</span>
          {summary || detail ? (
            <span className="ws-disclosure-summary">
              {summary ? <span>{summary}</span> : null}
              {detail ? <span>{detail}</span> : null}
            </span>
          ) : null}
        </span>
        <span className="ws-disclosure-meta">
          {badge}
          <span className="ws-disclosure-chevron" aria-hidden="true" style={{ transform: open ? 'rotate(180deg)' : 'rotate(0)' }}>▾</span>
        </span>
      </button>
      {open && (
        <div className="ws-disclosure-body">
          {children}
        </div>
      )}
    </div>
  );
}

const VALID_WORKSPACE_TABS = ['overview', 'artifact', 'planning'] as const;
type WorkspaceTab = (typeof VALID_WORKSPACE_TABS)[number];
const VALID_INSPECTOR_TABS = ['checkpoint', 'history', 'lineage', 'diff', 'export', 'reference'] as const;
type InspectorTab = (typeof VALID_INSPECTOR_TABS)[number];
type WorkstationFocus = 'editorial' | 'revision' | 'export';
type ArtifactDraftState = {
  artifactId: string;
  rawText: string;
  jsonError: string | null;
  createRevision: boolean;
  validationErrors: ValidationError[];
};
type ChapterDraftState = {
  packetId: string;
  chapterDraftBuffer: string;
  proposalDecisions: Record<string, 'commit' | 'reject'>;
};

function isOutstandingRevisionTask(task: { status?: string } | null | undefined): boolean {
  return !!task && task.status !== 'completed';
}

function packetMatchesFocus(packet: ChapterPacket, focus: WorkstationFocus): boolean {
  if (focus === 'editorial') {
    return (
      packet.blocking_reasons.length > 0
      || packet.release_blockers.length > 0
      || packet.qa_gate_results.some((gate) => gate.status !== 'pass')
      || packet.queue_state === 'qa_blocked'
      || packet.queue_state === 'revision_required'
    );
  }
  if (focus === 'revision') {
    return (
      packet.revision_tasks.some(isOutstandingRevisionTask)
      || packet.queue_state === 'revision_required'
      || packet.release_blockers.length > 0
    );
  }
  return packet.release_blockers.length > 0 || packet.approval_status !== 'approved';
}

function findFocusedPacketId(
  packets: ChapterPacket[] | undefined,
  focus: WorkstationFocus,
): string | null {
  if (!packets?.length) return null;
  const prioritizedMatchers: Array<(packet: ChapterPacket) => boolean> = focus === 'editorial'
    ? [
      (packet) => packet.queue_state === 'revision_required' || packet.queue_state === 'qa_blocked',
      (packet) => packet.qa_gate_results.some((gate) => gate.status === 'fail'),
      (packet) => packet.release_blockers.length > 0,
      (packet) => packet.blocking_reasons.length > 0,
    ]
    : focus === 'revision'
      ? [
        (packet) => packet.revision_tasks.some(isOutstandingRevisionTask),
        (packet) => packet.queue_state === 'revision_required',
        (packet) => packet.release_blockers.length > 0,
      ]
      : [
        (packet) => packet.release_blockers.length > 0,
        (packet) => packet.approval_status !== 'approved',
      ];
  for (const matcher of prioritizedMatchers) {
    const match = packets.find(matcher);
    if (match) return match.packet_id;
  }
  const fallback = packets.find((packet) => packetMatchesFocus(packet, focus));
  return fallback?.packet_id ?? null;
}

function formatFocusPacketLabel(packet: ChapterPacket): string {
  return `${packet.chapter_number}. ${packet.title}`;
}

function focusSummary(focus: WorkstationFocus | null, selectedPacket: ChapterPacket | null): string | null {
  if (focus === 'editorial') {
    return selectedPacket
      ? `Workflow handoff opened ${formatFocusPacketLabel(selectedPacket)} so you can resolve editorial blockers and findings in project context.`
      : null;
  }
  if (focus === 'revision') {
    return selectedPacket
      ? `Workflow handoff opened ${formatFocusPacketLabel(selectedPacket)} so you can work through the active editorial pass in the governed project flow.`
      : null;
  }
  if (focus === 'export') {
    return 'Workflow handoff opened release readiness so you can review export blockers, approvals, and provenance before packaging.';
  }
  return null;
}

function workspaceKickerLabel(workspaceTab: WorkspaceTab, selectedPacket: ChapterPacket | null): string {
  if (workspaceTab === 'overview') return 'Studio overview';
  if (workspaceTab === 'planning') return EMBEDDED_PLANNING_LABEL;
  if (selectedPacket) return 'Chapter console';
  return 'Active document';
}

function buildTree(nodes: WorkstationBinderNode[], rootId: string): BinderNodeData[] {
  const map = new Map<string, BinderNodeData>();
  nodes.forEach((node) => map.set(node.id, { ...node, children: [] }));
  const roots: BinderNodeData[] = [];
  map.forEach((node) => {
    if (node.id === rootId) return;
    if (node.parent_id && map.has(node.parent_id)) {
      map.get(node.parent_id)?.children?.push(node);
    } else {
      roots.push(node);
    }
  });
  return map.get(rootId)?.children ?? roots;
}

function getBinderErrorMessage(error: unknown, malformedPayload: boolean): string {
  if (malformedPayload) return 'Binder data is incomplete. You can still use Writing Studio while retrying.';
  if (typeof error === 'object' && error && 'status' in error && Number((error as { status?: number }).status) === 404) {
    return 'Project context is invalid or stale. Re-select your project and retry binder loading.';
  }
  return 'Binder failed to load. Writing Studio remains available.';
}

function reorderWithinParent(ids: string[], moving: string[], index: number): string[] {
  const movingSet = new Set(moving);
  const withoutMoving = ids.filter((id) => !movingSet.has(id));
  const insertionIndex = Math.max(0, Math.min(index, withoutMoving.length));
  return [
    ...withoutMoving.slice(0, insertionIndex),
    ...moving,
    ...withoutMoving.slice(insertionIndex),
  ];
}

function isPlanningNode(node: WorkstationBinderNode | null | undefined): boolean {
  if (!node) return false;
  if (node.planning_row_id) return true;
  if (node.kind === 'folder' && node.metadata?.checkpoint_id === 'planning') return true;
  if (node.metadata?.type === 'scene_plan') return true;
  if (node.metadata?.type === 'planning_board' || node.metadata?.type === 'interim_planning_board') return true;
  if (node.artifact_id?.startsWith('SCENES-')) return true;
  if (node.artifact_id?.startsWith('PLAN-')) return true;
  return false;
}

function isChapterPacketNode(node: WorkstationBinderNode | null | undefined): boolean {
  if (!node) return false;
  return node.metadata?.type === 'chapter_packet' || String(node.id).startsWith('chapter-packet::');
}

function isPredraftArtifactType(artifactType: string | undefined): boolean {
  return [
    'structure_model',
    'scene_plan',
    'character_map',
    'relationship_map',
    'world_rules',
    'planning_notes',
    'planning_board',
    'interim_planning_board',
  ].includes(String(artifactType ?? ''));
}

function normalizeRevisionIds(
  revisions: Array<string | { revision_id: string }> | undefined,
  fallback: string[],
): string[] {
  const normalized = (revisions ?? [])
    .map((revision) => (typeof revision === 'string' ? revision : revision.revision_id))
    .filter(Boolean);
  return normalized.length > 0 ? normalized : fallback;
}

function setPayloadField(
  payload: Record<string, unknown>,
  path: string,
  value: unknown,
): Record<string, unknown> {
  const next = JSON.parse(JSON.stringify(payload)) as Record<string, unknown>;
  const keys = path.split('.');
  let cursor: Record<string, unknown> = next;
  for (const key of keys.slice(0, -1)) {
    const child = cursor[key];
    if (!child || typeof child !== 'object' || Array.isArray(child)) {
      cursor[key] = {};
    }
    cursor = cursor[key] as Record<string, unknown>;
  }
  cursor[keys[keys.length - 1]] = value;
  return next;
}

function artifactIcon(kind: string): string {
  if (kind === 'folder') return '📁';
  if (kind === 'chapter') return '🧭';
  if (kind === 'scene') return '📝';
  if (kind === 'spec') return '📘';
  return '📄';
}

function statusVariant(status: string): 'info' | 'success' | 'warning' | 'error' | 'locked' | 'unlocked' {
  if (status === 'approved' || status === 'completed' || status === 'pass') return 'success';
  if (status === 'revision_required' || status === 'rejected' || status === 'fail') return 'error';
  if (status === 'continuity_review' || status === 'qa_blocked') return 'warning';
  return 'info';
}

function summarizeReference(ref: GoverningReference): string {
  const locator = ref.artifact_id ?? ref.revision_id ?? ref.ref_id;
  const posture = [ref.governance_mode, ref.rights_posture].filter(Boolean).join(' | ');
  return `${ref.label}${locator ? ` (${locator})` : ''}${posture ? ` - ${posture}` : ''}`;
}

function summarizeObligation(obligation: GoverningObligation): string {
  return `${obligation.label}: ${obligation.summary}`;
}

export function WorkstationPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const queryClient = useQueryClient();
  const addToast = useAppStore((s) => s.addToast);
  const openInspector = useAppStore((s) => s.openInspector);
  const {
    currentProjectId: resolvedProjectId,
    requestedProjectId,
    resolution,
    hasProject,
    setCurrentProject,
  } = useResolvedProject();
  const requestedWorkspaceTab = searchParams.get('tab');
  const requestedFocus = searchParams.get('focus');
  const workstationFocus: WorkstationFocus | null = requestedFocus === 'editorial'
    || requestedFocus === 'revision'
    || requestedFocus === 'export'
    ? requestedFocus
    : null;
  const requestedInspectorTab = searchParams.get('inspector');
  const initialWorkspaceTab: WorkspaceTab | null = requestedWorkspaceTab
    && VALID_WORKSPACE_TABS.includes(requestedWorkspaceTab as WorkspaceTab)
    ? requestedWorkspaceTab as WorkspaceTab
    : null;
  const initialInspectorTab: InspectorTab = requestedInspectorTab
    && VALID_INSPECTOR_TABS.includes(requestedInspectorTab as InspectorTab)
    ? requestedInspectorTab as InspectorTab
    : workstationFocus === 'export'
      ? 'export'
      : workstationFocus === 'editorial' || workstationFocus === 'revision'
        ? 'checkpoint'
        : 'reference';

  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedSpecIdOverride, setSelectedSpecIdOverride] = useState<string | null>(null);
  const [manualPacketKey, setManualPacketKey] = useState<string | null>(null);
  const [sortBy, setSortBy] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [planningView, setPlanningView] = useState<'binder' | 'outliner' | 'corkboard'>('binder');
  const [artifactDraft, setArtifactDraft] = useState<ArtifactDraftState | null>(null);
  const [workspaceTabOverride, setWorkspaceTabOverride] = useState<WorkspaceTab | null>(initialWorkspaceTab ?? null);
  const [inspectorTab, setInspectorTab] = useState<InspectorTab>(initialInspectorTab);
  const [diffRevision, setDiffRevision] = useState('');
  const [latestExport, setLatestExport] = useState<{ label: string; download_url: string } | null>(null);
  const [selectedControlPathOverride, setSelectedControlPathOverride] = useState<string | null>(null);
  const [selectedCheckpointIdOverride, setSelectedCheckpointIdOverride] = useState<string | null>(null);
  const [chapterDraftState, setChapterDraftState] = useState<ChapterDraftState | null>(null);
  const [binderSearch, setBinderSearch] = useState('');
  const [showDocLibrary, setShowDocLibrary] = useState(false);
  const [docLibSearch, setDocLibSearch] = useState('');
  const [docLibTypeFilter, setDocLibTypeFilter] = useState('');
  const [docLibLockFilter, setDocLibLockFilter] = useState('');
  const [docLibSort, setDocLibSort] = useState('id-asc');
  // Reference pane: track the user-pinned reference document
  const [pinnedReferenceArtifactId, setPinnedReferenceArtifactId] = useState<string | null>(null);
  const [refDocFilter, setRefDocFilter] = useState<'all' | 'chapters' | 'planning' | 'blueprint'>('all');

  // Resolve project ID: URL param takes precedence (deep link), then store context
  const projectId = hasProject ? (resolvedProjectId ?? '') : '';

  // Canonical project state — single source of truth for lifecycle, action gates, and persistence.
  const {
    handoff: handoffState,
    isSpecLocked,
    draftAllowed,
  } = useProjectHandoffState(projectId || null);

  useEffect(() => {
    setWorkspaceTabOverride(initialWorkspaceTab ?? null);
  }, [initialWorkspaceTab]);

  useEffect(() => {
    setInspectorTab(initialInspectorTab);
  }, [initialInspectorTab]);

  const graphQuery = useQuery({
    queryKey: ['workstation-graph', projectId],
    queryFn: () => getWorkstationGraph(projectId),
    enabled: hasProject,
  });
  const graphData = useMemo(() => {
    const payload = graphQuery.data;
    if (!payload) return null;
    if (!Array.isArray(payload.nodes) || typeof payload.root_id !== 'string') return null;
    return payload;
  }, [graphQuery.data]);
  const binderMalformed = !!graphQuery.data && !graphData;
  const binderError = graphQuery.isError || binderMalformed;

  useEffect(() => {
    if (graphQuery.isError) {
      console.error('[WorkstationPage] binder graph query failed:', graphQuery.error);
    }
  }, [graphQuery.isError, graphQuery.error]);

  const workflowQuery = useQuery({
    queryKey: ['workflow-state', projectId, graphData?.run_id ?? graphData?.flagship_run_id],
    queryFn: () => getWorkflowState((graphData?.run_id ?? graphData?.flagship_run_id)!),
    enabled: !!(graphData?.run_id ?? graphData?.flagship_run_id),
  });

  const hasBlueprint = graphData?.runtime_control_catalog?.spec_id != null;

  const chapterPacketsQuery = useQuery({
    queryKey: ['chapter-packets', projectId],
    queryFn: () => getChapterPackets({ projectId }),
    enabled: hasProject && hasBlueprint,
  });

  const docLibQuery = useQuery({
    queryKey: ['workstation-doc-library', projectId, docLibSearch, docLibTypeFilter],
    queryFn: () => getArtifacts({
      project_id: projectId || undefined,
      query: docLibSearch || undefined,
      artifact_type: docLibTypeFilter || undefined,
    }),
    enabled: hasProject && showDocLibrary,
  });

  const docLibArtifacts = useMemo(() => {
    const artifacts = docLibQuery.data?.artifacts ?? [];
    let result = artifacts;
    if (docLibLockFilter === 'locked') result = result.filter(a => a.lock_status === 'locked');
    if (docLibLockFilter === 'unlocked') result = result.filter(a => a.lock_status !== 'locked');
    result = [...result].sort((a, b) => {
      if (docLibSort === 'id-desc') return b.artifact_id.localeCompare(a.artifact_id);
      if (docLibSort === 'type') return a.type.localeCompare(b.type);
      return a.artifact_id.localeCompare(b.artifact_id);
    });
    return result;
  }, [docLibQuery.data?.artifacts, docLibLockFilter, docLibSort]);
  const docLibTypeOptions = useMemo(
    () => Array.from(new Set((docLibQuery.data?.artifacts ?? []).map((artifact) => artifact.type).filter(Boolean))).sort(),
    [docLibQuery.data?.artifacts],
  );

  // Fetch pinned reference document content when user pins one
  const pinnedRefQuery = useQuery({
    queryKey: ['workstation-pinned-ref', pinnedReferenceArtifactId],
    queryFn: () => getArtifactDetail(pinnedReferenceArtifactId!),
    enabled: !!pinnedReferenceArtifactId,
    staleTime: 30_000,
  });

  // Reference document list: all project artifacts, filtered by refDocFilter
  const refDocArtifacts = useMemo(() => {
    const all = buildReferenceArtifacts(docLibQuery.data?.artifacts, graphData?.nodes);
    if (refDocFilter === 'chapters') return all.filter(a => a.type === 'chapter_draft' || a.type === 'chapter_packet');
    if (refDocFilter === 'planning') return all.filter(a => [
      'beat_sheet',
      'character_summary',
      'chapter_outline',
      'world_notes',
      'theme_statement',
      'scene_cards',
      'scene_plan',
      'market_positioning',
      'story_structure',
      'character_document',
      'world_setting',
      'chapter_outline_document',
      'revision_plan',
    ].includes(a.type));
    if (refDocFilter === 'blueprint') return all.filter(a => a.type === 'novel_spec');
    return all;
  }, [docLibQuery.data?.artifacts, graphData?.nodes, refDocFilter]);

  const runtimeCatalog = graphData?.runtime_control_catalog;
  const runtimeControls = useMemo(
    () => runtimeCatalog?.controls ?? graphData?.surfaced_runtime_controls ?? [],
    [runtimeCatalog?.controls, graphData?.surfaced_runtime_controls],
  );
  const explicitArtifactId = searchParams.get('artifact_id');
  const explicitRowId = searchParams.get('row_id');
  const shouldPreferWritingFirstLanding = !requestedWorkspaceTab
    && !requestedFocus
    && !requestedInspectorTab
    && !explicitArtifactId
    && !explicitRowId;
  const selectedControlPath = useMemo<string | null>(() => {
    if (
      selectedControlPathOverride
      && runtimeControls.some((control) => control.control_path === selectedControlPathOverride)
    ) {
      return selectedControlPathOverride;
    }
    return null;
  }, [runtimeControls, selectedControlPathOverride]);

  const runtimeControlDetailQuery = useQuery({
    queryKey: ['runtime-control-detail', projectId, selectedControlPath],
    queryFn: () => {
      if (!selectedControlPath) {
        throw new Error('Runtime control selection is required.');
      }
      return getRuntimeControlDetail(selectedControlPath, projectId);
    },
    enabled: hasProject && selectedControlPath != null,
  });

  const treeData = useMemo(() => {
    if (!graphData) return [];
    return buildTree(graphData.nodes, graphData.root_id);
  }, [graphData]);

  const filteredTreeData = useMemo(() => {
    if (!binderSearch.trim()) return treeData;
    const q = binderSearch.toLowerCase();
    function filterNode(nodes: BinderNodeData[]): BinderNodeData[] {
      return nodes.reduce<BinderNodeData[]>((acc, node) => {
        const titleMatch = node.title?.toLowerCase().includes(q);
        const typeMatch = typeof node.metadata?.type === 'string'
          && formatArtifactType(node.metadata.type).toLowerCase().includes(q);
        const childFiltered = node.children ? filterNode(node.children) : [];
        if (titleMatch || typeMatch || childFiltered.length > 0) {
          acc.push({ ...node, children: childFiltered.length > 0 ? childFiltered : node.children });
        }
        return acc;
      }, []);
    }
    return filterNode(treeData);
  }, [treeData, binderSearch]);

  const routeSelectedNode = useMemo(() => {
    if (!graphData) return null;
    if (explicitRowId) {
      return graphData.nodes.find((candidate) => candidate.planning_row_id === explicitRowId) ?? null;
    }
    if (!explicitArtifactId) return null;
    return graphData.nodes.find((candidate) =>
      candidate.artifact_id === explicitArtifactId,
    ) ?? null;
  }, [explicitArtifactId, explicitRowId, graphData]);
  const defaultLandingNode = useMemo(() => {
    if (!graphData || !shouldPreferWritingFirstLanding) return null;
    const landingArtifactId = graphData.default_artifact_id ?? runtimeCatalog?.spec_id ?? null;
    if (!landingArtifactId) return null;
    return graphData.nodes.find((candidate) => candidate.artifact_id === landingArtifactId) ?? null;
  }, [graphData, runtimeCatalog?.spec_id, shouldPreferWritingFirstLanding]);

  const selectedNode = useMemo(() => {
    if (!graphData) return null;
    if (selectedNodeId) {
      return graphData.nodes.find((candidate) => candidate.id === selectedNodeId) ?? routeSelectedNode;
    }
    return routeSelectedNode ?? defaultLandingNode;
  }, [defaultLandingNode, graphData, routeSelectedNode, selectedNodeId]);

  const focusedPacketKey = useMemo(() => {
    if (!workstationFocus || manualPacketKey || selectedNode?.metadata?.packet_id != null) return null;
    return findFocusedPacketId(chapterPacketsQuery.data?.packets, workstationFocus);
  }, [chapterPacketsQuery.data?.packets, manualPacketKey, selectedNode?.metadata?.packet_id, workstationFocus]);
  const selectedPacketKey = manualPacketKey ?? focusedPacketKey ?? (selectedNode?.metadata?.packet_id != null
    ? String(selectedNode.metadata.packet_id)
    : null);

  const selectedPacket = useMemo(() => {
    const packetId = selectedPacketKey ?? String(selectedNode?.metadata?.packet_id ?? '');
    if (!packetId) return null;
    return chapterPacketsQuery.data?.packets.find((packet) => packet.packet_id === packetId) ?? null;
  }, [chapterPacketsQuery.data?.packets, selectedNode?.metadata, selectedPacketKey]);
  const activeBinderSelectionId = useMemo(() => {
    if (!graphData) return undefined;
    if (selectedPacket) {
      return graphData.nodes.find((candidate) => String(candidate.metadata?.packet_id ?? '') === selectedPacket.packet_id)?.id;
    }
    if (selectedNode?.id) return selectedNode.id;
    if (explicitRowId) {
      return graphData.nodes.find((candidate) => candidate.planning_row_id === explicitRowId)?.id;
    }
    return defaultLandingNode?.id;
  }, [defaultLandingNode?.id, explicitRowId, graphData, selectedNode?.id, selectedPacket]);

  const selectedSpecId = useMemo(() => {
    if (selectedSpecIdOverride) return selectedSpecIdOverride;
    if (selectedPacket?.spec_id) return selectedPacket.spec_id;
    const selectedNodeSpecId = typeof selectedNode?.metadata?.spec_id === 'string'
      ? selectedNode.metadata.spec_id
      : null;
    if (selectedNodeSpecId) return selectedNodeSpecId;
    if (selectedNode?.artifact_id?.startsWith('SPEC-')) return selectedNode.artifact_id;
    if (explicitArtifactId?.startsWith('SPEC-')) return explicitArtifactId;
    return runtimeCatalog?.spec_id ?? '';
  }, [
    explicitArtifactId,
    runtimeCatalog?.spec_id,
    selectedNode?.artifact_id,
    selectedNode?.metadata?.spec_id,
    selectedPacket?.spec_id,
    selectedSpecIdOverride,
  ]);

  const artifactId = selectedPacket?.artifact_id
    ?? selectedNode?.artifact_id
    ?? explicitArtifactId
    ?? '';
  const selectedNodeCheckpointId = typeof selectedNode?.metadata?.checkpoint_id === 'string'
    && selectedNode.metadata.checkpoint_id.length > 0
    ? selectedNode.metadata.checkpoint_id
    : null;
  const selectedCheckpointId = selectedPacket?.checkpoint_id
    ?? selectedNodeCheckpointId
    ?? selectedCheckpointIdOverride
    ?? (workspaceTabOverride === 'planning' ? 'planning' : '');
  const workflowCheckpointId = useMemo(() => {
    const candidate = workflowQuery.data?.active_checkpoint_id ?? graphData?.active_checkpoint_id ?? null;
    return typeof candidate === 'string' && candidate.length > 0 ? candidate : null;
  }, [graphData?.active_checkpoint_id, workflowQuery.data?.active_checkpoint_id]);

  const planningQuery = useQuery({
    queryKey: ['planning-grid', projectId, selectedSpecId, sortBy, filterStatus],
    queryFn: () =>
      getPlanningGrid({
        projectId,
        specId: selectedSpecId,
        sortBy: sortBy || undefined,
        filterStatus: filterStatus || undefined,
      }),
    enabled: hasProject && !!selectedSpecId,
  });

  const artifactQuery = useQuery({
    queryKey: ['artifact-workstation', artifactId],
    queryFn: () => getArtifactDetail(artifactId),
    enabled: hasProject && !!artifactId,
  });

  const editorProfileQuery = useQuery({
    queryKey: ['artifact-editor-profile', artifactId],
    queryFn: () => getArtifactEditorProfile(artifactId),
    enabled: hasProject && !!artifactId,
  });

  const historyQuery = useQuery({
    queryKey: ['artifact-history', artifactId],
    queryFn: () => getArtifactHistory(artifactId),
    enabled: hasProject && !!artifactId,
  });

  const lineageQuery = useQuery({
    queryKey: ['artifact-lineage', artifactId],
    queryFn: () => getArtifactLineage(artifactId),
    enabled: hasProject && !!artifactId,
  });

  const diffQuery = useQuery({
    queryKey: ['artifact-diff', artifactId, diffRevision],
    queryFn: () => getArtifactDiff(artifactId, diffRevision),
    enabled: hasProject && !!artifactId && !!diffRevision,
  });

  useEffect(() => {
    if (!graphData?.project_id) return;
    setCurrentProject(
      graphData.project_id,
      graphData.project_title ?? graphData.project_id,
    );
  }, [graphData?.project_id, graphData?.project_title, setCurrentProject]);

  const checkpointStates: WorkstationCheckpointState[] =
    workflowQuery.data?.checkpoints ?? graphData?.checkpoint_states ?? [];
  const currentCheckpointId = selectedCheckpointId || workflowCheckpointId || '';
  const currentCheckpoint = currentCheckpointId
    ? checkpointStates.find((item) => item.checkpoint_id === currentCheckpointId) ?? null
    : null;
  const currentCheckpointIndex = currentCheckpointId
    ? Math.max(0, checkpointStates.findIndex((item) => item.checkpoint_id === currentCheckpoint?.checkpoint_id))
    : -1;
  const exportActions = graphData?.export_actions ?? [];
  const artifactPayload = artifactQuery.data?.artifact as Record<string, unknown> | undefined;
  const artifactType = artifactQuery.data?.artifact?.metadata?.type;
  const artifactGovernance = selectedPacket?.governance ?? artifactQuery.data?.artifact?.governance;
  const artifactDependencies = selectedPacket?.dependencies ?? artifactQuery.data?.artifact?.dependencies ?? [];
  const workflowMode = selectedPacket?.mode_metadata?.workflow_mode
    ?? artifactQuery.data?.artifact?.mode_metadata?.workflow_mode;
  const selectedFrameworkLabel = useMemo(() => {
    const frameworkId = runtimeCatalog?.selected_framework_id;
    if (frameworkId) {
      return runtimeCatalog.framework_registry.find(
        (framework) => framework.id === frameworkId,
      )?.label ?? 'Framework details unavailable';
    }
    return runtimeControls.find(
      (control) => control.control_path === 'story_architecture.framework_id',
    )?.label ?? null;
  }, [runtimeCatalog?.framework_registry, runtimeCatalog?.selected_framework_id, runtimeControls]);
  const specNode = selectedSpecId
    ? graphData?.nodes.find((node) => node.artifact_id === selectedSpecId) ?? null
    : null;
  const isSpec = artifactType === 'novel_spec' || artifactId.startsWith('SPEC-');
  const isManuscript = editorProfileQuery.data?.canonical_mode === 'manuscript';
  const isStructuredArtifact = editorProfileQuery.data?.canonical_mode === 'structured';
  const showRuntimeControls = !selectedPacket
    && runtimeControls.length > 0
    && (
      workspaceTabOverride === 'overview'
      || (!workspaceTabOverride && shouldPreferWritingFirstLanding)
      || isSpec
      || selectedCheckpointId === 'planning'
      || workspaceTabOverride === 'planning'
      || isPredraftArtifactType(artifactType)
    );
  // Canonical source: backend handoff state (consistent with Blueprint, Dashboard, PlanningBoard).
  // Falls back to workstation graph while handoff is loading.
  const specLockStatus = handoffState !== null
    ? (isSpecLocked ? 'locked' : 'unlocked')
    : (typeof specNode?.lock_status === 'string' ? specNode.lock_status : 'unknown');
  const releaseState = chapterPacketsQuery.data?.release_state ?? graphData?.release_state;
  const chapterPackets = useMemo(() => chapterPacketsQuery.data?.packets ?? [], [chapterPacketsQuery.data?.packets]);
  const activeArtifactTitle = selectedPacket?.title
    ?? (artifactType ? formatArtifactType(artifactType) : selectedNode?.title ?? (artifactId || 'Writing Studio'));
  const planningNode = useMemo(() => (
    graphData?.nodes.find((node) => node.metadata?.type === 'planning_board' || node.metadata?.type === 'interim_planning_board')
      ?? graphData?.nodes.find((node) => isPlanningNode(node))
      ?? null
  ), [graphData?.nodes]);
  const actionablePacket = useMemo(() => (
    chapterPackets.find((packet) => packet.queue_state === 'revision_required' || packet.queue_state === 'qa_blocked')
      ?? chapterPackets.find((packet) => packet.approval_status !== 'approved')
      ?? chapterPackets[0]
      ?? null
  ), [chapterPackets]);
  const exportFocusPacket = useMemo(() => (
    chapterPackets.find((packet) => packet.release_blockers.length > 0)
      ?? chapterPackets.find((packet) => packet.approval_status !== 'approved')
      ?? chapterPackets[0]
      ?? null
  ), [chapterPackets]);
  const planningValidationState = (
    currentCheckpoint?.validation_state
    ?? planningQuery.data?.validation_state
    ?? selectedNode?.metadata?.validation_state
    ?? null
  ) as WorkstationCheckpointState['validation_state'];
  const nextCheckpoint = checkpointStates
    .slice(currentCheckpointIndex + 1)
    .find((item) =>
      !['approved', 'defaulted'].includes(item.review_status ?? '')
      || item.stage_status !== 'completed'
    ) ?? checkpointStates[currentCheckpointIndex + 1]
    ?? currentCheckpoint;

  const revisionIds = normalizeRevisionIds(
    historyQuery.data?.revisions as Array<string | { revision_id: string }> | undefined,
    artifactQuery.data?.revision?.history ?? [],
  );

  const defaultArtifactDraft = useMemo<ArtifactDraftState | null>(() => {
    if (!artifactPayload) return null;
    return {
      artifactId,
      rawText: JSON.stringify(artifactPayload, null, 2),
      jsonError: null,
      createRevision: false,
      validationErrors: [],
    };
  }, [artifactId, artifactPayload]);
  const currentArtifactDraft = artifactDraft?.artifactId === artifactId
    ? artifactDraft
    : defaultArtifactDraft;
  const rawText = currentArtifactDraft?.rawText ?? '';
  const jsonError = currentArtifactDraft?.jsonError ?? null;
  const createRevision = currentArtifactDraft?.createRevision ?? false;
  const validationErrors = currentArtifactDraft?.validationErrors ?? [];

  const defaultChapterDraft = useMemo<ChapterDraftState | null>(() => {
    if (!selectedPacket) return null;
    const next: Record<string, 'commit' | 'reject'> = {};
    selectedPacket.continuity_proposals
      .filter((proposal) => proposal.status === 'pending')
      .forEach((proposal) => {
        next[proposal.proposal_id] = 'commit';
      });
    return {
      packetId: selectedPacket.packet_id,
      chapterDraftBuffer: selectedPacket.manuscript_html ?? '',
      proposalDecisions: next,
    };
  }, [selectedPacket]);
  const currentChapterDraft = chapterDraftState?.packetId === selectedPacket?.packet_id
    ? chapterDraftState
    : defaultChapterDraft;
  const chapterDraftBuffer = currentChapterDraft?.chapterDraftBuffer ?? '';
  const proposalDecisions = currentChapterDraft?.proposalDecisions ?? {};

  const derivedWorkspaceTab: WorkspaceTab = selectedPacket
    ? 'artifact'
    : isPlanningNode(selectedNode) || artifactType === 'scene_plan' || artifactType === 'planning_board' || artifactType === 'interim_planning_board'
      ? 'planning'
      : 'artifact';
  const workspaceTab = workstationFocus === 'export'
    ? 'artifact'
    : workspaceTabOverride ?? derivedWorkspaceTab;
  const handoffFocusSummary = focusSummary(workstationFocus, selectedPacket);
  const currentWorkspaceTitle = workspaceTab === 'overview'
    ? 'Writing Studio overview'
    : workspaceTab === 'planning'
      ? EMBEDDED_PLANNING_LABEL
      : activeArtifactTitle;
  const currentCheckpointLabel = currentCheckpoint?.label ?? 'Checkpoint details pending';
  const nextCheckpointLabel = nextCheckpoint?.label ?? currentCheckpoint?.label ?? 'Checkpoint details pending';
  const planningSourceLabel = planningQuery.data?.planning_source ?? 'Planning details pending';
  const selectedBlueprintLabel = selectedSpecId || 'Choose a Blueprint to continue';
  const selectedDocumentLabel = artifactId || 'Choose a document to continue';
  const currentWorkspaceMeta = workspaceTab === 'overview'
    ? `${currentCheckpointLabel} · Governed project status and next actions`
    : workspaceTab === 'planning'
      ? `${planningSourceLabel} · ${selectedBlueprintLabel}`
      : `${currentCheckpointLabel} · ${selectedDocumentLabel}`;
  const binderArtifactCount = graphData?.nodes.filter((node) => node.artifact_id).length ?? 0;
  const libraryDocumentCount = docLibQuery.data?.artifacts.length ?? binderArtifactCount;
  const stageRailSummary = releaseState?.ready
    ? `${currentCheckpointLabel} · export ready`
    : `${currentCheckpointLabel} · ${nextCheckpointLabel}`;
  const stageRailDetail = workflowQuery.data?.next_required_action ?? 'Workflow status, next action, and checkpoint progress';
  const docLibrarySummary = `${libraryDocumentCount} document${libraryDocumentCount === 1 ? '' : 's'}`;
  const docLibraryDetail = 'Search, preview, and open documents without leaving Writing Studio';
  const writerActionsSummary = selectedPacket
    ? `Chapter ${selectedPacket.chapter_number} selected`
    : 'Draft, review, approve, and export';
  const writerActionsDetail = selectedPacket
    ? `${formatQueueState(selectedPacket.queue_state)} · ${formatApprovalStatus(selectedPacket.approval_status)}`
    : 'Actions stay ready when you open the right chapter or document';
  const chapterSummary = chapterPackets.length > 0
    ? `${chapterPackets.length} chapter${chapterPackets.length === 1 ? '' : 's'}`
    : hasBlueprint
      ? 'No chapter packets yet'
      : 'Available after Blueprint generation';
  const chapterDetail = selectedPacket
    ? `${selectedPacket.chapter_number}. ${selectedPacket.title}`
    : actionablePacket
      ? `Next: ${formatFocusPacketLabel(actionablePacket)}`
      : 'Queue, chapter console, and approvals';
  const storyControlsSummary = runtimeControls.length > 0
    ? `${selectedFrameworkLabel ?? 'No framework selected'} · ${runtimeControls.length} surfaced control${runtimeControls.length === 1 ? '' : 's'}`
    : 'Available after Blueprint generation';
  const storyControlsDetail = runtimeControls.length > 0
    ? 'Blueprint-level structure, genre, style, and pack controls'
    : null;
  const inspectorLabels: Record<InspectorTab, string> = {
    reference: 'Reference',
    checkpoint: 'Readiness',
    history: 'History',
    lineage: 'Version Tree',
    diff: 'Compare',
    export: 'Export',
  };
  const inspectorDescriptions: Record<InspectorTab, string> = {
    reference: 'Keep source documents, packs, and writing context beside the active document.',
    checkpoint: 'Review gate posture, readiness blockers, and required documents.',
    history: 'Review saved versions for the current document.',
    lineage: 'Trace version lineage and derived drafts.',
    diff: 'Compare the current document against another version.',
    export: 'Prepare governed export packages without leaving Writing Studio.',
  };
  const [showArtifactSource, setShowArtifactSource] = useState(false);
  useEffect(() => {
    setShowArtifactSource(false);
  }, [artifactId, editorProfileQuery.data?.guided_surface]);

  let parsedPayload: Record<string, unknown> | null = null;
  try {
    parsedPayload = rawText ? JSON.parse(rawText) as Record<string, unknown> : null;
  } catch {
    parsedPayload = null;
  }

  function updateArtifactDraft(
    updater: (current: ArtifactDraftState) => ArtifactDraftState,
  ) {
    if (!defaultArtifactDraft) return;
    setArtifactDraft((current) => {
      const base = current?.artifactId === artifactId ? current ?? defaultArtifactDraft : defaultArtifactDraft;
      return updater(base);
    });
  }

  function updateChapterDraft(
    updater: (current: ChapterDraftState) => ChapterDraftState,
  ) {
    if (!defaultChapterDraft) return;
    setChapterDraftState((current) => {
      const base = current?.packetId === selectedPacket?.packet_id ? current ?? defaultChapterDraft : defaultChapterDraft;
      return updater(base);
    });
  }

  const selectNode = (node: WorkstationBinderNode) => {
    setSelectedCheckpointIdOverride(null);
    setSelectedNodeId(node.id);
    if (node.artifact_id?.startsWith('SPEC-')) setSelectedSpecIdOverride(node.artifact_id);
    if (isChapterPacketNode(node)) {
      setManualPacketKey(String(node.metadata?.packet_id ?? ''));
      setWorkspaceTabOverride('artifact');
      return;
    }
    setManualPacketKey(null);
    setWorkspaceTabOverride(isPlanningNode(node) ? 'planning' : 'artifact');
  };

  const selectPacket = (packet: ChapterPacket) => {
    setSelectedCheckpointIdOverride(null);
    const node = graphData?.nodes.find((candidate) => String(candidate.metadata?.packet_id ?? '') === packet.packet_id);
    if (node) {
      selectNode(node);
      return;
    }
    setManualPacketKey(packet.packet_id);
    setWorkspaceTabOverride('artifact');
  };

  const saveStructuredPayload = (nextPayload: Record<string, unknown>) => {
    updateArtifactDraft((current) => ({
      ...current,
      rawText: JSON.stringify(nextPayload, null, 2),
      jsonError: null,
    }));
  };

  const applyRuntimeControlSelection = (
    controlPath: string,
    selectedId: string,
    label: string,
    summary?: string,
  ) => {
    const current = runtimeControls.find((control) => control.control_path === controlPath);
    const activeProjectLabel = graphData?.project_title ?? projectId ?? 'the active project';
    if (current?.selected_id === selectedId) return;
    if (specLockStatus === 'locked') {
      specChangeRequestMutation.mutate({
        rationale: `Change ${current?.group ?? controlPath} from ${current?.selected_id ?? 'default'} to ${selectedId} for ${activeProjectLabel}.`,
        requestedChanges: [{
          field_path: controlPath,
          current_value: current?.selected_id ?? null,
          requested_value: selectedId,
          rationale: summary ?? `${label} selected from the surfaced runtime control layer for ${activeProjectLabel}.`,
        }],
      });
      return;
    }
    runtimeControlMutation.mutate({ controlPath, selectedId });
  };

  const renameMutation = useMutation({
    mutationFn: ({ nodeId, title }: { nodeId: string; title: string }) => renameBinderNode(nodeId, title, projectId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      addToast('Binder rename saved', 'success');
    },
    onError: (error) => addToast(`Rename failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const specChangeRequestMutation = useMutation({
    mutationFn: ({ rationale, requestedChanges }: { rationale: string; requestedChanges: Array<{ field_path: string; current_value: string | null; requested_value: string; rationale: string }> }) =>
      createSpecChangeRequest({ rationale, requestedChanges }, projectId),
    onSuccess: (result) => addToast(`Blueprint change request ${result.request_id} created`, 'success'),
    onError: (error) => addToast(`Blueprint change request failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const reorderMutation = useMutation({
    mutationFn: (payload: { parentId: string; orderedIds: string[]; sortedMode?: boolean; filteredMode?: boolean }) =>
      reorderBinderNodes(payload.parentId, payload.orderedIds, { ...payload, projectId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      addToast('Binder order persisted', 'success');
    },
    onError: (error) => addToast(`Reorder blocked: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'warning'),
  });

  const rowUpdateMutation = useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Record<string, unknown> }) =>
      updatePlanningRow(id, patch, { projectId, specId: selectedSpecId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-grid', projectId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
    },
    onError: (error) => addToast(describeApiError(error, `Planning update failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`), 'error'),
  });

  const planningReorderMutation = useMutation({
    mutationFn: (orderedIds: string[]) =>
      reorderPlanningRows(orderedIds, {
        projectId,
        specId: selectedSpecId,
        sortedMode: !!sortBy,
        filteredMode: !!filterStatus,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-grid', projectId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      addToast('Canonical manuscript order saved', 'success');
    },
    onError: (error) => addToast(`Canonical reorder blocked: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'warning'),
  });

  const saveMutation = useMutation({
    mutationFn: async () => {
      let parsed: Record<string, unknown>;
      try {
        parsed = JSON.parse(rawText) as Record<string, unknown>;
      } catch {
        updateArtifactDraft((current) => ({
          ...current,
          jsonError: 'The document source has a formatting error. Fix the issue in Source view before saving.',
        }));
        throw new Error('Document source has a formatting error');
      }
      const validation = await validateArtifact(artifactId, parsed);
      updateArtifactDraft((current) => ({
        ...current,
        validationErrors: validation.errors ?? [],
      }));
      if (!validation.ok) throw new Error('Backend validation failed');
      return saveArtifact(artifactId, {
        payload: parsed,
        editor: 'archive-siege-workstation',
        parent_revision: artifactQuery.data?.revision?.revision_id ?? null,
        create_revision: createRevision,
      });
    },
    onSuccess: (result) => {
      addToast(createRevision ? `Saved as new version (${result.artifact_id})` : 'Document saved', 'success');
      queryClient.invalidateQueries({ queryKey: ['artifact-workstation', artifactId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      queryClient.invalidateQueries({ queryKey: ['planning-grid', projectId] });
      queryClient.invalidateQueries({ queryKey: ['chapter-packets', projectId] });
      updateArtifactDraft((current) => ({
        ...current,
        createRevision: false,
      }));
    },
    onError: (error) => addToast(describeApiError(error, `Save failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`), 'error'),
  });

  const lockSpecMutation = useMutation({
    mutationFn: () => validateAndLockArtifact(artifactId),
    onSuccess: (result) => {
      updateArtifactDraft((current) => ({
        ...current,
        validationErrors: result.errors ?? [],
      }));
      if (!result.ok) {
        addToast(`Readiness check blocked lock with ${result.errors?.length ?? 0} issue(s)`, 'warning');
        return;
      }
      queryClient.invalidateQueries({ queryKey: ['artifact-workstation', artifactId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      addToast('Blueprint checked and locked', 'success');
    },
    onError: (error) => addToast(`Blueprint lock failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const unlockMutation = useMutation({
    mutationFn: () => unlockArtifact(artifactId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['artifact-workstation', artifactId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      addToast('Document unlocked', 'success');
    },
    onError: (error) => addToast(`Unlock failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const checkpointDecisionMutation = useMutation({
    mutationFn: ({ status, note }: { status: 'approved' | 'rejected' | 'pending' | 'defaulted'; note?: string | null }) => {
      if (!selectedCheckpointId) throw new Error('No review gate selected');
      return updateCheckpointDecision(selectedCheckpointId, { status, note }, projectId);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      queryClient.invalidateQueries({ queryKey: ['workflow-state', projectId] });
      addToast('Review gate updated', 'success');
    },
    onError: (error) => addToast(`Review gate update failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const exportMutation = useMutation({
    mutationFn: ({
      scope,
      artifactIdOverride,
      checkpointIdOverride,
    }: {
      scope: 'artifact' | 'checkpoint' | 'project' | 'release';
      artifactIdOverride?: string | null;
      checkpointIdOverride?: string | null;
    }) => {
      const resolvedArtifactId = artifactIdOverride ?? artifactId ?? null;
      const resolvedCheckpointId = checkpointIdOverride ?? selectedCheckpointId ?? workflowCheckpointId ?? null;
      if (scope === 'artifact' && !resolvedArtifactId) throw new Error('No document selected');
      if ((scope === 'checkpoint' || scope === 'release') && !resolvedCheckpointId) {
        throw new Error('No review gate selected');
      }
      return exportWorkstationPackage(
        {
          scope,
          artifactId: resolvedArtifactId,
          checkpointId: resolvedCheckpointId,
        },
        projectId,
      );
    },
    onSuccess: (result) => {
      setLatestExport({ label: result.label, download_url: result.download_url });
      addToast(`${result.label} ready`, 'success');
    },
    onError: (error) => {
      const raw = error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection';
      const writerMsg = raw
        .replace(/\bArtifact not found\b/gi, 'Document not found')
        .replace(/\bartifact\b/gi, 'document');
      addToast(`Export failed: ${writerMsg}`, 'error');
    },
  });

  const runtimeControlMutation = useMutation({
    mutationFn: ({ controlPath, selectedId }: { controlPath: string; selectedId: string }) =>
      updateRuntimeControl(controlPath, { selectedId }, projectId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      queryClient.invalidateQueries({ queryKey: ['artifact-workstation', selectedSpecId] });
      queryClient.invalidateQueries({ queryKey: ['planning-grid', projectId] });
      queryClient.invalidateQueries({ queryKey: ['chapter-packets', projectId] });
      queryClient.invalidateQueries({ queryKey: ['runtime-control-detail', projectId] });
      addToast('Story control updated', 'success');
    },
    onError: (error) => addToast(`Control update failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const handleChapterMutationSuccess = (message: string) => {
    queryClient.invalidateQueries({ queryKey: ['chapter-packets', projectId] });
    queryClient.invalidateQueries({ queryKey: ['artifact-workstation'] });
    queryClient.invalidateQueries({ queryKey: ['artifact-history'] });
    queryClient.invalidateQueries({ queryKey: ['artifact-lineage'] });
    queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
    queryClient.invalidateQueries({ queryKey: ['workflow-state', projectId] });
    addToast(message, 'success');
  };

  const chapterSaveMutation = useMutation({
    mutationFn: () => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return updateChapterPacket(selectedPacket.packet_id, { manuscriptHtml: chapterDraftBuffer }, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Chapter text saved'),
    onError: (error) => addToast(`Chapter save failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const chapterDraftMutation = useMutation({
    mutationFn: () => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return draftChapterPacket(selectedPacket.packet_id, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Chapter drafted from the locked blueprint'),
    onError: (error) => addToast(`Draft failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const continuityMutation = useMutation({
    mutationFn: () => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      const pending = selectedPacket.continuity_proposals.filter((proposal) => proposal.status === 'pending');
      return reviewChapterPacketContinuity(selectedPacket.packet_id, {
        decisions: pending.map((proposal) => ({
          proposalId: proposal.proposal_id,
          decision: proposalDecisions[proposal.proposal_id] ?? 'commit',
        })),
      }, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Continuity review applied'),
    onError: (error) => addToast(`Continuity review failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const chapterQaMutation = useMutation({
    mutationFn: () => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return rerunChapterPacketQa(selectedPacket.packet_id, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Editorial check completed'),
    onError: (error) => addToast(`Editorial check failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const chapterRevisionMutation = useMutation({
    mutationFn: (lane: 'developmental' | 'continuity' | 'line') => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      const taskIds = selectedPacket.revision_tasks
        .filter((task) => task.lane === lane && task.status !== 'completed')
        .map((task) => task.task_id);
      return reviseChapterPacket(selectedPacket.packet_id, { lane, taskIds }, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Editorial pass applied'),
    onError: (error) => addToast(`Editorial pass failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const chapterRegenerateMutation = useMutation({
    mutationFn: () => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return regenerateChapterPacket(selectedPacket.packet_id, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Redraft created a new chapter version'),
    onError: (error) => addToast(`Regeneration failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const chapterApprovalMutation = useMutation({
    mutationFn: (status: 'approved' | 'rejected') => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return approveChapterPacket(selectedPacket.packet_id, { status }, projectId);
    },
    onSuccess: (result) => handleChapterMutationSuccess(`Chapter ${result.packet.approval_status}`),
    onError: (error) => addToast(`Approval failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error'),
  });

  const onTreeMove = (args: { dragIds: string[]; parentId: string | null; index: number }) => {
    if (!args.parentId || !graphData) return;
    const siblingIds = graphData.nodes
      .filter((node) => node.parent_id === args.parentId)
      .map((node) => node.id);
    const nextOrder = reorderWithinParent(siblingIds, args.dragIds, args.index);
    reorderMutation.mutate({
      parentId: args.parentId,
      orderedIds: nextOrder,
      sortedMode: false,
      filteredMode: false,
    });
  };

  const onPlanningDragEnd = (event: RowDragEndEvent<PlanningRow>) => {
    if (!planningQuery.data?.reorder_enabled || planningQuery.data.lock_status === 'locked' || !event.api) return;
    const ordered: string[] = [];
    event.api.forEachNode((node) => {
      if (node.data?.id) ordered.push(node.data.id);
    });
    if (ordered.length) planningReorderMutation.mutate(ordered);
  };

  const columnDefs: ColDef<PlanningRow>[] = [
    { field: 'chapter_number', headerName: '#', width: 80, rowDrag: true },
    { field: 'title', headerName: 'Title', editable: true },
    { field: 'structure_role', headerName: 'Story Function', editable: true, filter: true },
    { field: 'pov', headerName: 'POV', editable: true, filter: true },
    { field: 'target_words', headerName: 'Target Words', editable: true, filter: true },
    { field: 'status', headerName: 'Status', editable: true, filter: true },
    { field: 'notes', headerName: 'Notes', editable: true },
  ];

  const [showSystemDetail, setShowSystemDetail] = useState(false);
  const [showModeDialog, setShowModeDialog] = useState(false);
  const [lastRefreshedAt, setLastRefreshedAt] = useState<number>(() => Date.now());
  const [chapterQueueOpen, setChapterQueueOpen] = useState(false);
  const [storyControlsOpen, setStoryControlsOpen] = useState(false);
  const [stageRailOpen, setStageRailOpen] = useState(false);
  const [writerActionsOpen, setWriterActionsOpen] = useState(false);

  useEffect(() => {
    if (graphQuery.data || chapterPacketsQuery.data || workflowQuery.data) {
      setLastRefreshedAt(Date.now());
    }
  }, [graphQuery.data, chapterPacketsQuery.data, workflowQuery.data]);

  useEffect(() => {
    if (workstationFocus === 'editorial' || workstationFocus === 'revision') {
      setChapterQueueOpen(true);
      setWriterActionsOpen(true);
      return;
    }
    if (workstationFocus === 'export') {
      setStageRailOpen(true);
      setWriterActionsOpen(true);
      setChapterQueueOpen(true);
    }
  }, [workstationFocus]);

  const modeTransitionMutation = useMutation({
    mutationFn: (targetMode: 'hybrid' | 'quick_draft') => {
      if (!projectId) throw new Error('No project selected');
      return setProjectMode(projectId, targetMode);
    },
    onSuccess: (result) => {
      useModeStore.getState().setMode(result.new_mode, result.policy);
      if (resolvedProjectId) {
        queryClient.invalidateQueries({ queryKey: ['project-record', resolvedProjectId] });
      }
      queryClient.invalidateQueries({ queryKey: ['workflow-state', projectId] });
      queryClient.invalidateQueries({ queryKey: ['planning-boards', projectId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      setShowModeDialog(false);
      addToast(`Switched to ${result.policy.label} mode`, 'success');
    },
    onError: (error) => {
      addToast(`Mode change failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`, 'error');
    },
  });

  const chapterBootstrapMutation = useMutation({
    mutationFn: () => {
      if (!projectId) throw new Error('No project selected');
      return bootstrapChapterPackets(projectId);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chapter-packets', projectId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      queryClient.invalidateQueries({ queryKey: ['workflow-state', projectId] });
      addToast('Chapter packets initialized', 'success');
    },
    onError: (error) => addToast(
      `Chapter packet initialization failed: ${error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection'}`,
      'error',
    ),
  });

  const handleModeTransitionConfirm = (targetMode: 'hybrid' | 'quick_draft') => {
    modeTransitionMutation.mutate(targetMode);
  };

  const refreshWorkstationData = () => {
    queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
    queryClient.invalidateQueries({ queryKey: ['chapter-packets', projectId] });
    queryClient.invalidateQueries({ queryKey: ['workflow-state', projectId] });
    queryClient.invalidateQueries({ queryKey: ['planning-grid', projectId] });
    queryClient.invalidateQueries({ queryKey: ['runtime-control-detail', projectId] });
  };

  const renderStageRail = () => (
    <div className="card ws-stage-rail" style={{ minHeight: 0 }}>
      {/* Mode indicator — real mode truth from store */}
      <div className="flex items-center gap-2 flex-wrap">
        <ModeIndicator mode={workflowMode} compact onRequestTransition={() => setShowModeDialog(true)} />
        {workflowQuery.data?.status && <Badge label={formatWorkflowStatus(workflowQuery.data.status)} variant="neutral" />}
      </div>

      {/* Mode-aware guidance */}
      <ModeAwareGuidance showGuidance={false} />

      <ConsoleDisclosure title="Document Health">
        <GovernanceSummary
          freshnessState={artifactGovernance?.freshness_state}
          reconcileState={artifactGovernance?.reconcile_state}
          governingState={artifactGovernance?.governing_state}
          workflowMode={workflowMode}
          compact
        />
      </ConsoleDisclosure>

      {/* Next action call-out */}
      <div className="ws-next-action">
        <div className="ws-next-action-label">Next step</div>
        <div className="ws-next-action-text">
          {workflowQuery.data?.next_required_action ?? 'Open a document from the Binder, or use the Overview to find your next action.'}
        </div>
        {planningValidationState?.blocking_reasons?.slice(0, 2).map((reason) => (
          <p key={reason} className="text-xs text-muted" style={{ marginTop: 4 }}>{reason}</p>
        ))}
      </div>

      {/* Review gate progress */}
      <div>
        <div className="ws-section-title" style={{ marginBottom: 8 }}>Progress</div>
        <div className="ws-progress-list">
          {checkpointStates.map((checkpoint) => {
            const targetArtifactId = checkpoint.default_artifact_id ?? null;
            const target = targetArtifactId
              ? graphData?.nodes.find((node) => node.artifact_id === targetArtifactId) ?? null
              : null;
            return (
              <button
                key={checkpoint.checkpoint_id}
                type="button"
                className={`ws-progress-item ${checkpoint.checkpoint_id === currentCheckpoint?.checkpoint_id ? 'current' : ''}`}
                onClick={() => {
                  if (target) {
                    selectNode(target);
                  } else {
                    setSelectedNodeId(null);
                    setManualPacketKey(null);
                    setSelectedCheckpointIdOverride(checkpoint.checkpoint_id);
                  }
                  setInspectorTab('checkpoint');
                }}
              >
                <span>{checkpoint.label}</span>
                <span className="ws-progress-status">
                  {checkpoint.checkpoint_id === 'planning' && checkpoint.validation_state
                    ? checkpoint.validation_state.ready
                      ? `Ready ${checkpoint.validation_state.validated_count}/${checkpoint.validation_state.required_count}`
                      : `Blocked ${checkpoint.validation_state.validated_count}/${checkpoint.validation_state.required_count}`
                    : formatReviewStatus(checkpoint.review_status ?? checkpoint.stage_status ?? 'unknown')}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Export readiness — only when relevant */}
      {releaseState && (
        <Badge
          label={releaseState.ready ? `Export ready (${releaseState.approved_count}/${releaseState.total_count})` : `${releaseState.approved_count} of ${releaseState.total_count} approved`}
          variant={releaseState.ready ? 'success' : 'warning'}
        />
      )}

      {/* Collapsible system details */}
      <button
        type="button"
        className="btn btn-ghost btn-sm"
        style={{ fontSize: 11, justifyContent: 'flex-start', gap: 4 }}
        onClick={() => setShowSystemDetail((prev) => !prev)}
      >
        <span style={{ transform: showSystemDetail ? 'rotate(0)' : 'rotate(-90deg)', transition: 'transform 0.15s', display: 'inline-block' }}>▼</span>
        Workflow Details
      </button>
      {showSystemDetail && (
        <div className="flex flex-col gap-1 text-xs text-muted">
          <p>Open document: {activeArtifactTitle}</p>
          <p>Document status: {selectedPacket ? formatQueueState(selectedPacket.queue_state) : formatLockStatus(artifactQuery.data?.lock?.status ?? 'unknown')}</p>
          <p>Current review gate: {currentCheckpointLabel}</p>
          <p>Next review gate: {nextCheckpointLabel}</p>
          <p>Review status: {formatReviewStatus(currentCheckpoint?.review_status ?? 'unknown')}</p>
          <p>Exports available: {exportActions.filter((action) => action.available !== false).length}</p>
          {planningValidationState && (
            <p>
              Pre-draft readiness: {planningValidationState.ready
                ? `Ready (${planningValidationState.validated_count}/${planningValidationState.required_count})`
                : `Blocked (${planningValidationState.validated_count}/${planningValidationState.required_count})`}
            </p>
          )}
        </div>
      )}
    </div>
  );

  const renderRuntimeControls = (controls: RuntimeControlSurface[]) => (
    <div style={{ minHeight: 0 }}>
      <div className="ws-section-header" style={{ paddingBottom: 'var(--space-2)', marginBottom: 'var(--space-2)', borderBottom: '1px solid var(--color-border)' }}>
        <div className="ws-section-subtitle">Blueprint-level story settings</div>
        {selectedFrameworkLabel ? (
          <Badge label={selectedFrameworkLabel} variant="info" />
        ) : runtimeCatalog?.framework_registry.length ? (
          <Badge label="No framework selected" variant="neutral" />
        ) : null}
      </div>
      <div className="flex gap-2 flex-wrap" style={{ marginBottom: 12 }}>
        {runtimeCatalog?.framework_registry.map((framework) => {
          const isActive = framework.id === runtimeCatalog.selected_framework_id;
          return (
            <button
              key={framework.id}
              className={`btn ${isActive ? 'btn-primary' : 'btn-secondary'} btn-sm`}
              onClick={() => applyRuntimeControlSelection('story_architecture.framework_id', framework.id, framework.label, framework.summary)}
              title={framework.summary}
              style={{ maxWidth: 160, overflow: 'hidden', textOverflow: 'ellipsis' }}
            >
              {framework.label}
            </button>
          );
        })}
      </div>
      {runtimeCatalog?.governance_note && <p className="text-xs text-muted" style={{ marginBottom: 12 }}>{runtimeCatalog.governance_note}</p>}
      {!runtimeCatalog?.selected_framework_id && runtimeCatalog?.framework_registry.length ? (
        <p className="text-xs text-muted" style={{ marginBottom: 12 }}>
          No framework is selected yet. Choose one when you want the Blueprint and planning labels to follow a named structure.
        </p>
      ) : null}
      <div className="flex flex-col gap-2">
        {controls.map((control) => (
          <button
            key={control.control_path}
            type="button"
            className={`ws-control-chip ${selectedControlPath === control.control_path ? 'selected' : ''}`}
            onClick={() => setSelectedControlPathOverride(control.control_path)}
          >
            <div style={{ minWidth: 0, overflow: 'hidden' }}>
              <div className="ws-control-chip-label truncate">{control.group}</div>
              <div className="ws-control-chip-value truncate">
                {control.selected_id
                  ? `${control.label}: ${control.selected_id}`
                  : control.control_path === 'story_architecture.framework_id'
                    ? 'No framework selected'
                    : control.label}
              </div>
            </div>
          </button>
        ))}
      </div>
      {selectedControlPath && runtimeControlDetailQuery.data && (
        <>
          {runtimeControlDetailQuery.data.options && runtimeControlDetailQuery.data.options.length > 0 && selectedControlPath !== 'story_architecture.framework_id' && (
            <div className="flex gap-2 flex-wrap" style={{ marginTop: 10 }}>
              {runtimeControlDetailQuery.data.options.map((option) => {
                const isActive = option.id === runtimeControlDetailQuery.data?.selected_id;
                return (
                  <button
                    key={option.id}
                    className={`btn ${isActive ? 'btn-primary' : 'btn-secondary'} btn-sm`}
                    onClick={() => applyRuntimeControlSelection(selectedControlPath, option.id, option.label, option.summary)}
                    disabled={runtimeControlMutation.isPending || isActive}
                    title={option.summary}
                    style={{ maxWidth: 180, overflow: 'hidden', textOverflow: 'ellipsis' }}
                  >
                    {option.label}
                  </button>
                );
              })}
            </div>
          )}
          <RuntimeControlDetailSummary detail={runtimeControlDetailQuery.data} />
        </>
      )}
    </div>
  );

  const renderChapterQueue = () => {
    if (!hasBlueprint) {
      return (
        <p className="text-sm text-muted">
          Chapter packets will appear after Blueprint generation.
        </p>
      );
    }
    if (chapterPacketsQuery.isError) {
      const unavailable = classifyApiError(chapterPacketsQuery.error) === 'feature_unavailable';
      return (
        <div className="card" style={{ padding: 'var(--space-4)' }}>
          <p className="text-sm text-danger">
            {unavailable ? 'Chapter queue is unavailable for this project.' : 'Couldn&apos;t load the chapter queue.'}
          </p>
          <p className="text-xs text-muted">
            {unavailable ? 'Feature unavailable (endpoint not present), not an empty queue.' : 'Retry to restore chapter packet data.'}
          </p>
        </div>
      );
    }
    if (!chapterPacketsQuery.data) return <LoadingSpinner size="sm" message="Loading chapters…" />;
    if (chapterPacketsQuery.data.packets.length === 0) {
      // Canonical gate: backend governs whether drafting is allowed (includes blueprint lock requirements).
      const blockedByLock = !draftAllowed;
      return (
        <div className="card" style={{ padding: 'var(--space-4)' }}>
          <div className="ws-section-header">
            <div>
              <h3 className="ws-section-title">Chapters</h3>
              <p className="text-xs text-muted">
                {blockedByLock
                  ? 'Blueprint must be locked before chapters can be initialized in this mode. Lock the Blueprint first.'
                  : 'Your project has no chapters yet. Initialize chapter packets from the locked Blueprint to start planning and drafting.'}
              </p>
            </div>
          </div>
          <button
            className="btn btn-secondary btn-sm"
            onClick={() => chapterBootstrapMutation.mutate()}
            disabled={chapterBootstrapMutation.isPending || blockedByLock}
            title={blockedByLock ? 'Lock the Blueprint before initializing chapters' : undefined}
          >
            {chapterBootstrapMutation.isPending ? 'Initializing…' : 'Initialize chapter packets'}
          </button>
        </div>
      );
    }
    return (
      <div className="card" style={{ padding: 'var(--space-4)' }}>
        <div className="ws-section-header">
          <div>
            <div className="ws-section-title">Chapters</div>
            <div className="ws-section-subtitle">Write, review, revise, and approve each chapter</div>
          </div>
          {releaseState && (
            <Badge
              label={releaseState.ready ? 'Ready to export' : `${releaseState.approved_count}/${releaseState.total_count} approved`}
              variant={releaseState.ready ? 'success' : 'neutral'}
            />
          )}
        </div>
        <div className="flex flex-col gap-1">
          {chapterPacketsQuery.data.packets.map((packet) => (
            <button
              key={packet.packet_id}
              type="button"
              className={`ws-chapter-item ${selectedPacket?.packet_id === packet.packet_id ? 'selected' : ''}`}
              onClick={() => selectPacket(packet)}
            >
              <div style={{ minWidth: 0 }}>
                <div className="ws-chapter-title">{packet.chapter_number}. {packet.title}</div>
                <div className="ws-chapter-hint">
                  {packet.blocking_reasons[0] ?? formatQueueState(packet.queue_state)}
                </div>
              </div>
              <Badge label={formatApprovalStatus(packet.approval_status)} variant={packet.approval_status === 'approved' ? 'success' : packet.approval_status === 'rejected' ? 'error' : 'neutral'} />
            </button>
          ))}
        </div>
      </div>
    );
  };

  const renderWriterActionBar = () => (
    <div className="card ws-writer-action-bar" data-testid="workstation-writer-actions">
      <div className="ws-action-bar-header">
        <div className="ws-section-title">Actions</div>
        <div className="text-xs text-muted" style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
          Updated {new Date(lastRefreshedAt).toLocaleTimeString()}
          <button className="btn btn-ghost btn-sm" onClick={refreshWorkstationData} style={{ padding: '2px 8px' }}>↻</button>
        </div>
      </div>
      <div className="flex gap-2 flex-wrap writer-action-zone">
        <button
          className="btn btn-primary btn-sm"
          onClick={() => chapterDraftMutation.mutate()}
          disabled={!selectedPacket || chapterDraftMutation.isPending}
        >
          Draft Chapter
        </button>
        <button
          className="btn btn-secondary btn-sm"
          onClick={() => chapterQaMutation.mutate()}
          disabled={!selectedPacket || chapterQaMutation.isPending}
        >
          Editorial Check
        </button>
        <button
          className="btn btn-secondary btn-sm"
          onClick={() => chapterApprovalMutation.mutate('approved')}
          disabled={!selectedPacket || chapterApprovalMutation.isPending}
        >
          Approve Chapter
        </button>
        <button
          className="btn btn-ghost btn-sm"
          onClick={() => exportMutation.mutate({ scope: 'release' })}
          disabled={exportMutation.isPending || !currentCheckpointId}
        >
          Export Package
        </button>
      </div>
      {!selectedPacket && (
        <p className="text-xs text-muted" style={{ marginTop: 8 }}>
          Select a chapter from the queue to enable draft, editorial check, and approval actions.
        </p>
      )}
    </div>
  );

  const renderChapterConsole = () => {
    if (!selectedPacket) return <EmptyState message="Choose a chapter from the list above to open the writing console — where you draft, review, and approve each chapter." />;
    const pendingProposals = selectedPacket.continuity_proposals.filter((proposal) => proposal.status === 'pending');
    const openLanes = (['developmental', 'continuity', 'line'] as const).filter((lane) =>
      selectedPacket.revision_tasks.some((task) => task.lane === lane && task.status !== 'completed'),
    );
    const governingMatrix = selectedPacket.governing_matrix;
    const predraftRefs = Object.values(governingMatrix?.predraft_refs ?? {});
    const runtimeControlRefs = governingMatrix?.runtime_control_obligations ?? [];
    const editorialPosture = (governingMatrix?.editorial_posture ?? {}) as Record<string, unknown>;
    const releaseClearance = selectedPacket.release_clearance;
    const renderReferenceLines = (refs: GoverningReference[], emptyLabel: string) => {
      if (refs.length === 0) return <p className="ws-console-section-row">{emptyLabel}</p>;
      return refs.map((ref) => (
        <p key={ref.ref_id} className="ws-console-section-row">{summarizeReference(ref)}</p>
      ));
    };
    const renderObligationLines = (obligations: GoverningObligation[], emptyLabel: string) => {
      if (obligations.length === 0) return <p className="ws-console-section-row">{emptyLabel}</p>;
      return obligations.map((obligation) => (
        <p key={obligation.obligation_id} className="ws-console-section-row">{summarizeObligation(obligation)}</p>
      ));
    };
    return (
      <div className="flex flex-col gap-3">
        {/* Status and actions */}
        <div className="flex items-center gap-2 flex-wrap">
          <Badge label={formatQueueState(selectedPacket.queue_state)} variant={statusVariant(selectedPacket.queue_state)} />
          <Badge label={formatApprovalStatus(selectedPacket.approval_status)} variant={selectedPacket.approval_status === 'approved' ? 'success' : 'neutral'} />
          <span className="text-xs text-muted">{selectedPacket.regeneration_budget - selectedPacket.regeneration_used} redrafts remaining</span>
        </div>
        <div className="flex gap-2 flex-wrap writer-action-zone">
          <button className="btn btn-primary" onClick={() => chapterSaveMutation.mutate()} disabled={chapterSaveMutation.isPending}>Save Changes</button>
          {(selectedPacket.queue_state === 'planned' || selectedPacket.queue_state === 'ready_to_draft') && (
            <button className="btn btn-secondary" onClick={() => chapterDraftMutation.mutate()} disabled={chapterDraftMutation.isPending}>Generate Draft</button>
          )}
          <button className="btn btn-secondary" onClick={() => chapterRegenerateMutation.mutate()} disabled={chapterRegenerateMutation.isPending || selectedPacket.regeneration_used >= selectedPacket.regeneration_budget}>Redraft Chapter</button>
          <button className="btn btn-secondary" onClick={() => chapterQaMutation.mutate()} disabled={chapterQaMutation.isPending}>Run Editorial Assessment</button>
          <button className="btn btn-secondary" onClick={() => chapterApprovalMutation.mutate('approved')} disabled={chapterApprovalMutation.isPending}>Approve</button>
          <button className="btn btn-ghost" onClick={() => chapterApprovalMutation.mutate('rejected')} disabled={chapterApprovalMutation.isPending}>Reject</button>
        </div>

        {/* Manuscript editor */}
        <TiptapManuscriptEditor
          content={chapterDraftBuffer}
          disabled={false}
          onChange={(next) => updateChapterDraft((current) => ({ ...current, chapterDraftBuffer: next }))}
        />

        {/* Chapter brief — consolidated from multiple cards */}
        <div className="ws-console-section">
          <div className="ws-console-section-title">Chapter Brief</div>
          <div className="ws-console-section-row">Blueprint Version: {governingMatrix?.spec_revision_id ?? selectedPacket.governed_by_spec_revision_id ?? '—'}</div>
          {selectedFrameworkLabel && <div className="ws-console-section-row">Framework: {selectedFrameworkLabel}</div>}
          <div className="ws-console-section-row">Role: {String(selectedPacket.planning_snapshot.structure_role ?? '—')}</div>
          <div className="ws-console-section-row">POV: {String(selectedPacket.planning_snapshot.pov ?? '—')} · Target: {String(selectedPacket.planning_snapshot.target_words ?? '—')} words</div>
          {selectedPacket.planning_snapshot.summary != null && (
            <div className="ws-console-section-row">{String(selectedPacket.planning_snapshot.summary)}</div>
          )}
          <EditorialPostureSummary editorialPosture={editorialPosture} />
        </div>

        {/* Requirements — proper disclosure */}
        <ConsoleDisclosure title="Requirements &amp; References">
          <p className="ws-console-section-group-label">Planning references</p>
          {renderReferenceLines(predraftRefs, 'No planning references attached.')}
          <p className="ws-console-section-group-label">Story structure</p>
          {renderObligationLines(governingMatrix?.structure_obligations ?? [], 'No story structure requirements.')}
          <p className="ws-console-section-group-label">Scenes</p>
          {renderObligationLines(governingMatrix?.scene_obligations ?? [], 'No scene requirements.')}
          <p className="ws-console-section-group-label">Cast</p>
          {renderObligationLines(governingMatrix?.cast_obligations ?? [], 'No cast requirements.')}
          <p className="ws-console-section-group-label">Relationships</p>
          {renderObligationLines(governingMatrix?.relationship_obligations ?? [], 'No relationship requirements.')}
          <p className="ws-console-section-group-label">World rules</p>
          {renderObligationLines(governingMatrix?.world_rule_obligations ?? [], 'No world rules.')}
          <p className="ws-console-section-group-label">Story controls</p>
          {renderReferenceLines(runtimeControlRefs, 'No story controls attached.')}
        </ConsoleDisclosure>

        {/* Continuity updates */}
        <div className="ws-console-section">
          <div className="flex items-center justify-between">
            <div className="ws-console-section-title">Continuity Updates</div>
            {pendingProposals.length > 0 && <button className="btn btn-secondary btn-sm" onClick={() => continuityMutation.mutate()} disabled={continuityMutation.isPending}>Review continuity updates</button>}
          </div>
          {selectedPacket.continuity_proposals.length === 0 && <p className="ws-console-section-row">Continuity checks will appear here after drafting. Run a continuity review to detect timeline and factual inconsistencies.</p>}
          {selectedPacket.continuity_proposals.map((proposal) => (
            <div key={proposal.proposal_id} className="ws-console-divider-item">
              <div className="flex items-center gap-2">
                <Badge label={formatProposalStatus(proposal.status)} variant={proposal.status === 'committed' ? 'success' : proposal.status === 'rejected' ? 'error' : 'neutral'} />
                <span className="text-sm" style={{ fontWeight: 500 }}>{proposal.label}</span>
              </div>
              <p className="ws-console-section-row">{proposal.value}</p>
              {proposal.status === 'pending' && (
                <div className="flex gap-2" style={{ marginTop: 6 }}>
                  <button className={`btn ${proposalDecisions[proposal.proposal_id] === 'commit' ? 'btn-primary' : 'btn-secondary'} btn-sm`} onClick={() => updateChapterDraft((current) => ({ ...current, proposalDecisions: { ...current.proposalDecisions, [proposal.proposal_id]: 'commit' } }))}>Commit</button>
                  <button className={`btn ${proposalDecisions[proposal.proposal_id] === 'reject' ? 'btn-primary' : 'btn-secondary'} btn-sm`} onClick={() => updateChapterDraft((current) => ({ ...current, proposalDecisions: { ...current.proposalDecisions, [proposal.proposal_id]: 'reject' } }))}>Reject</button>
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Editorial checks */}
        <div className="ws-console-section">
          <div className="ws-console-section-title">Editorial Checks</div>
          {selectedPacket.blocking_reasons.length > 0 && (
            <div style={{ marginBottom: 8 }}>
              {selectedPacket.blocking_reasons.map((reason) => (
                <p key={reason} className="ws-console-section-row" style={{ color: 'var(--color-error)' }}>{reason}</p>
              ))}
            </div>
          )}
          {selectedPacket.qa_gate_results.length === 0 && <p className="ws-console-section-row">Editorial checks will appear here after an Editorial Assessment. Run Editorial Assessment to assess narrative quality.</p>}
          {selectedPacket.qa_gate_results.map((gate) => (
            <div key={gate.gate_id} className="ws-console-divider-item">
              <div className="flex items-center gap-2">
                <Badge label={formatQAStatus(gate.status)} variant={statusVariant(gate.status)} />
                <span className="text-sm" style={{ fontWeight: 500 }}>{gate.label}</span>
              </div>
              <p className="ws-console-section-row">{gate.notes}</p>
              {gate.remediation && <p className="ws-console-section-row">Fix: {gate.remediation}</p>}
            </div>
          ))}
        </div>

        {/* Editorial passes */}
        <div className="ws-console-section">
          <div className="flex items-center justify-between">
            <div className="ws-console-section-title">Revision Plan</div>
            <div className="flex gap-2 flex-wrap">
              {openLanes.map((lane) => (
                <button key={lane} className="btn btn-secondary btn-sm" onClick={() => chapterRevisionMutation.mutate(lane)} disabled={chapterRevisionMutation.isPending}>Run {formatRevisionLane(lane)}</button>
              ))}
            </div>
          </div>
          {selectedPacket.revision_tasks.length === 0 && <p className="ws-console-section-row">Revision tasks will appear here after editorial assessment. Run editorial checks first, then generate a revision plan to address any findings.</p>}
          {selectedPacket.release_blockers.length > 0 && (
            <div style={{ marginBottom: 8 }}>
              <p className="text-xs text-muted" style={{ fontWeight: 600 }}>Release blockers</p>
              {selectedPacket.release_blockers.map((blocker) => (
                <p key={blocker} className="ws-console-section-row">{blocker}</p>
              ))}
            </div>
          )}
          {selectedPacket.revision_tasks.map((task) => (
            <div key={task.task_id} className="ws-console-divider-item">
              <div className="flex items-center gap-2">
                <Badge label={formatRevisionLane(task.lane)} variant="info" />
                <Badge label={formatRevisionTaskStatus(task.status)} variant={task.status === 'completed' ? 'success' : task.status === 'rejected' ? 'error' : 'neutral'} />
                <span className="text-sm" style={{ fontWeight: 500 }}>{task.title}</span>
              </div>
              <p className="ws-console-section-row">{task.description}</p>
              {task.proposed_fix && <p className="ws-console-section-row">Proposed fix: {task.proposed_fix}</p>}
            </div>
          ))}
        </div>

        {/* Export readiness — disclosure */}
        <ConsoleDisclosure title="Export Readiness">
          <div className="ws-console-section-row">Source record: {releaseClearance?.provenance_complete ? '✓ Complete' : '✗ Incomplete'}</div>
          <div className="ws-console-section-row">Continuity: {releaseClearance?.continuity_cleared ? '✓ Cleared' : '⏳ Pending'}</div>
          <div className="ws-console-section-row">Editorial check: {releaseClearance?.qa_cleared ? '✓ Cleared' : '✗ Blocked'}</div>
          <div className="ws-console-section-row">Revision plan: {releaseClearance?.revision_cleared ? '✓ Complete' : '⏳ Pending'}</div>
          {releaseClearance?.blockers?.map((blocker) => (
            <div key={blocker} className="ws-console-section-row" style={{ color: 'var(--color-error)' }}>{blocker}</div>
          ))}
        </ConsoleDisclosure>

        {/* Status history — disclosure */}
        <ConsoleDisclosure title="Status History">
          {selectedPacket.state_history.length === 0
            ? <div className="ws-console-section-row">State transitions will be recorded as this chapter moves through drafting, review, and approval.</div>
            : selectedPacket.state_history.map((entry) => (
              <div key={`${entry.state}-${entry.changed_at}`} className="ws-console-section-row">{entry.state}: {entry.note}</div>
            ))}
        </ConsoleDisclosure>
      </div>
    );
  };

  const renderArtifactWorkspace = () => {
    if (workspaceTab === 'overview') {
      // Compute per-card status for left-accent and badge
      const blueprintStatus = specNode
        ? (specLockStatus === 'locked' ? 'success' : 'warning')
        : 'neutral';
      const planningStatus = planningValidationState
        ? (planningValidationState.ready ? 'success' : 'warning')
        : 'neutral';
      const approvedCount = releaseState?.approved_count ?? 0;
      const totalCount = releaseState?.total_count ?? chapterPackets.length;
      const chapterProgressPct = totalCount > 0 ? Math.round((approvedCount / totalCount) * 100) : 0;
      const chapterStatus = chapterPackets.length === 0
        ? 'neutral'
        : chapterProgressPct === 100 ? 'success' : 'info';
      const exportStatus = releaseState
        ? (releaseState.ready ? 'success' : releaseState.blockers.length > 0 ? 'error' : 'warning')
        : 'neutral';

      // Status border accent helper
      const accentBorder = (status: 'success' | 'warning' | 'error' | 'info' | 'neutral') => {
        const map = {
          success: 'var(--color-success)',
          warning: 'var(--color-warning)',
          error:   'var(--color-error)',
          info:    'var(--color-primary)',
          neutral: 'var(--color-border)',
        };
        return { borderLeft: `3px solid ${map[status]}` };
      };

      return (
        <div className="flex flex-col gap-3" data-testid="writing-studio-overview">
          {/* Header — project + stage + lock status */}
          <div className="card" style={{ padding: 'var(--space-4)' }}>
            <div className="ws-section-header">
              <div>
                <div className="ws-section-title">Writing Studio</div>
                <div className="ws-section-subtitle">
                  {graphData?.project_title ?? 'Current project'}
                  {currentCheckpoint?.label ? ` · ${currentCheckpoint.label}` : ''}
                </div>
              </div>
              <div className="flex gap-2 flex-wrap">
                <Badge
                  label={`Blueprint ${formatSpecLockLabel(specLockStatus === 'locked').toLowerCase()}`}
                  variant={specLockStatus === 'locked' ? 'locked' : 'warning'}
                />
                {releaseState?.ready && <Badge label="Export ready" variant="success" />}
              </div>
            </div>
            {currentCheckpoint?.summary && (
              <p className="text-sm text-muted" style={{ margin: 0 }}>{currentCheckpoint.summary}</p>
            )}
          </div>

          {/* Surface cards grid */}
          <div
            style={{
              display: 'grid',
              gap: 'var(--space-3)',
              gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
            }}
          >
            {/* Blueprint governance */}
            <div className="card" style={{ padding: 'var(--space-4)', ...accentBorder(blueprintStatus) }}>
              <div className="flex items-center justify-between gap-2" style={{ marginBottom: 6 }}>
                <div className="ws-section-title" style={{ marginBottom: 0 }}>Blueprint</div>
                <Badge
                  label={formatSpecLockLabel(specLockStatus === 'locked')}
                  variant={specLockStatus === 'locked' ? 'success' : 'warning'}
                />
              </div>
              <p className="text-xs text-muted">
                {specNode
                  ? currentCheckpoint?.summary ?? 'Review the governing Blueprint and checkpoint posture.'
                  : 'Run a guided workflow to generate your Blueprint — the governing baseline for all downstream work.'}
              </p>
              <button
                className="btn btn-secondary btn-sm"
                style={{ marginTop: 12 }}
                onClick={() => specNode && selectNode(specNode)}
                disabled={!specNode}
              >
                Open Blueprint
              </button>
            </div>

            {/* Scene Planner */}
            <div className="card" style={{ padding: 'var(--space-4)', ...accentBorder(planningStatus) }}>
              <div className="flex items-center justify-between gap-2" style={{ marginBottom: 6 }}>
                <div className="ws-section-title" style={{ marginBottom: 0 }}>{EMBEDDED_PLANNING_LABEL}</div>
                {planningValidationState && (
                  <Badge
                    label={planningValidationState.ready ? 'Ready' : 'Blocked'}
                    variant={planningValidationState.ready ? 'success' : 'warning'}
                  />
                )}
              </div>
              <p className="text-xs text-muted">
                {planningValidationState
                  ? `${planningValidationState.validated_count}/${planningValidationState.required_count} checks passed`
                  : 'Checking planning readiness — this updates once the Blueprint is locked.'}
              </p>
              <button
                className="btn btn-secondary btn-sm"
                style={{ marginTop: 12 }}
                onClick={() => {
                  if (planningNode) selectNode(planningNode);
                  setWorkspaceTabOverride('planning');
                }}
              >
                Open Scene Planner
              </button>
            </div>

            {/* Chapter work */}
            <div className="card" style={{ padding: 'var(--space-4)', ...accentBorder(chapterStatus) }}>
              <div className="flex items-center justify-between gap-2" style={{ marginBottom: 6 }}>
                <div className="ws-section-title" style={{ marginBottom: 0 }}>Chapter work</div>
                {chapterPackets.length > 0 && (
                  <Badge
                    label={`${approvedCount}/${totalCount}`}
                    variant={chapterStatus}
                  />
                )}
              </div>
              {chapterPackets.length > 0 && totalCount > 0 && (
                <div
                  role="progressbar"
                  aria-valuenow={chapterProgressPct}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-label={`Chapter approval progress: ${chapterProgressPct}%`}
                  style={{
                    height: 4,
                    background: 'var(--color-border)',
                    borderRadius: 'var(--radius-full)',
                    overflow: 'hidden',
                    marginBottom: 8,
                  }}
                >
                  <div
                    style={{
                      height: '100%',
                      width: `${chapterProgressPct}%`,
                      background: chapterProgressPct === 100 ? 'var(--color-success)' : 'var(--color-primary)',
                      borderRadius: 'var(--radius-full)',
                      transition: 'width var(--transition-base)',
                    }}
                  />
                </div>
              )}
              <p className="text-xs text-muted">
                {chapterPackets.length
                  ? `${approvedCount}/${totalCount} approved · Next: ${actionablePacket ? formatFocusPacketLabel(actionablePacket) : 'all done'}`
                  : 'Initialize chapters from the locked Blueprint to begin drafting and tracking progress.'}
              </p>
              <button
                className="btn btn-secondary btn-sm"
                style={{ marginTop: 12 }}
                onClick={() => {
                  if (chapterPackets.length === 0) {
                    chapterBootstrapMutation.mutate();
                    return;
                  }
                  if (actionablePacket) selectPacket(actionablePacket);
                }}
                disabled={chapterBootstrapMutation.isPending || (chapterPackets.length > 0 && !actionablePacket)}
              >
                {chapterPackets.length === 0
                  ? (chapterBootstrapMutation.isPending ? 'Initializing…' : 'Initialize chapter packets')
                  : 'Open next chapter'}
              </button>
            </div>

            {/* Export readiness */}
            <div className="card" style={{ padding: 'var(--space-4)', ...accentBorder(exportStatus) }}>
              <div className="flex items-center justify-between gap-2" style={{ marginBottom: 6 }}>
                <div className="ws-section-title" style={{ marginBottom: 0 }}>Export readiness</div>
                {releaseState && (
                  <Badge
                    label={releaseState.ready ? 'Ready' : `${releaseState.blockers.length} blocker${releaseState.blockers.length !== 1 ? 's' : ''}`}
                    variant={exportStatus}
                  />
                )}
              </div>
              <p className="text-xs text-muted">
                {releaseState
                  ? releaseState.ready
                    ? 'Release bundle is ready to export.'
                    : `${releaseState.blockers.length} blocker(s) still need resolution before governed export.`
                  : 'Checking release readiness — complete chapters and editorial checks to unlock export.'}
              </p>
              <button
                className="btn btn-primary btn-sm"
                style={{ marginTop: 12 }}
                onClick={() => {
                  if (exportFocusPacket) selectPacket(exportFocusPacket);
                  setInspectorTab('export');
                  setWorkspaceTabOverride('artifact');
                }}
              >
                Open release readiness
              </button>
            </div>
          </div>

          {/* Readiness blockers list */}
          {planningValidationState?.blocking_reasons?.length ? (
            <div className="card" style={{ padding: 'var(--space-4)', ...accentBorder('error') }}>
              <div className="ws-section-title">Readiness blockers</div>
              <div className="flex flex-col gap-1" style={{ marginTop: 8 }}>
                {planningValidationState.blocking_reasons.map((reason) => (
                  <p key={reason} className="text-xs text-muted">{reason}</p>
                ))}
              </div>
            </div>
          ) : null}
        </div>
      );
    }
    if (selectedPacket && workspaceTab === 'artifact') return renderChapterConsole();
    if (artifactQuery.isLoading) return <LoadingSpinner size="sm" message="Loading document…" />;
    if (!artifactPayload && workspaceTab !== 'planning') return <EmptyState title="Open a document to begin" message="Choose a document from the Binder on the left, or use the Overview tab to find your next action." detail="The Binder shows all project documents — your Blueprint, chapters, and planning boards." />;
    if (workspaceTab === 'planning') {
      const planningRows = planningQuery.data?.rows ?? [];
      const sortedRows = [...planningRows].sort((a, b) => a.order - b.order);
      return (
        <div className="flex flex-col gap-3">
          <div className="card ws-planning-summary">
            <div className="flex items-center justify-between gap-3 flex-wrap">
              <div>
                <p><strong>Scene Planner</strong></p>
                <p className="text-xs text-muted">
                  {planningQuery.data?.planning_source ?? 'Planning board'}
                </p>
              </div>
              <Badge
                label={planningValidationState?.ready
                  ? `Ready ${planningValidationState.validated_count}/${planningValidationState.required_count}`
                  : `Blocked ${planningValidationState?.validated_count ?? 0}/${planningValidationState?.required_count ?? 0}`}
                variant={planningValidationState?.ready ? 'success' : 'warning'}
              />
            </div>
            <div className="flex flex-wrap gap-3 text-xs text-muted" style={{ marginTop: 10 }}>
              {planningQuery.data?.planning_model && (
                <span>Planning method: {formatPlanningModel(planningQuery.data.planning_model)}</span>
              )}
              <span>Story structure framework: {selectedFrameworkLabel ?? 'Choose a framework to continue'}</span>
              <span>Blueprint Version: {planningQuery.data?.governed_by_spec_revision_id ?? '—'}</span>
              <span>Context: Scene Planner inside Writing Studio</span>
            </div>
            {planningValidationState?.required_artifact_ids?.length ? (
              <p className="text-xs text-muted" style={{ marginTop: 10 }}>
                Required planning documents: {planningValidationState.required_artifact_ids.join(', ')}
              </p>
            ) : null}
            {planningValidationState?.missing_control_paths?.map((path) => (
              <p key={path} className="text-xs text-muted" style={{ marginTop: 6 }}>
                Missing Story Control: {path}
              </p>
            ))}
            {planningValidationState?.blocking_reasons?.map((reason) => (
              <p key={reason} className="text-xs text-muted" style={{ marginTop: 6 }}>{reason}</p>
            ))}
          </div>
          <div className="ws-planning-topbar">
            <div className="flex items-center gap-2 flex-wrap">
              <label className="text-xs text-muted" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                Sort
                <select className="select" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
                  <option value="">Master order</option>
                  <option value="chapter_number">Chapter #</option>
                  <option value="target_words">Target words</option>
                </select>
              </label>
              <label className="text-xs text-muted" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                Status
                <select className="select" value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
                  <option value="">All</option>
                  <option value="planned">Outlined</option>
                  <option value="ready_to_draft">Ready to Write</option>
                  <option value="drafting">Writing in Progress</option>
                  <option value="continuity_review">Checking Continuity</option>
                  <option value="qa_blocked">Under Editorial Review</option>
                  <option value="revision_required">Needs Revision</option>
                  <option value="approved">Approved</option>
                </select>
              </label>
            </div>
            <Badge label={formatLockStatus(planningQuery.data?.lock_status ?? 'unknown')} variant={planningQuery.data?.lock_status === 'locked' ? 'locked' : 'warning'} />
          </div>
          <div className="planning-view-tabs" role="tablist" aria-label="Planning view mode">
            <button className={`planning-view-tab ${planningView === 'binder' ? 'active' : ''}`} onClick={() => setPlanningView('binder')}>Binder</button>
            <button className={`planning-view-tab ${planningView === 'outliner' ? 'active' : ''}`} onClick={() => setPlanningView('outliner')}>Outliner</button>
            <button className={`planning-view-tab ${planningView === 'corkboard' ? 'active' : ''}`} onClick={() => setPlanningView('corkboard')}>Corkboard</button>
          </div>
          {planningQuery.isError ? (
            <EmptyState
              variant="error"
              title={classifyApiError(planningQuery.error) === 'feature_unavailable' ? 'Planning grid unavailable' : 'Couldn’t load planning grid'}
              message={classifyApiError(planningQuery.error) === 'feature_unavailable'
                ? 'This project does not expose the planning-grid endpoint yet.'
                : 'Planning data could not be loaded.'}
              detail="This is distinct from an empty plan. Retry when the endpoint is available."
              action={{ label: 'Retry', onClick: () => planningQuery.refetch() }}
            />
          ) : planningQuery.isLoading ? (
            <LoadingSpinner size="sm" message="Loading scene plan…" />
          ) : (
            <>
              {planningQuery.data?.reorder_disabled_reason && <p className="text-xs text-muted">{planningQuery.data.reorder_disabled_reason}</p>}
              {planningQuery.data?.ambiguities?.map((note) => <p key={note} className="text-xs text-muted">{note}</p>)}
              {planningView === 'binder' && (
                <div className="ag-theme-quartz" style={{ width: '100%', height: 360 }}>
                  <AgGridReact<PlanningRow>
                    modules={[ClientSideRowModelModule]}
                    rowData={planningRows}
                    getRowId={(params) => params.data.id}
                    columnDefs={columnDefs}
                    rowDragManaged={planningQuery.data?.reorder_enabled && planningQuery.data?.lock_status !== 'locked'}
                    suppressMoveWhenRowDragging={!planningQuery.data?.reorder_enabled || planningQuery.data?.lock_status === 'locked'}
                    animateRows
                    onRowDragEnd={onPlanningDragEnd}
                    onCellValueChanged={(event) => {
                      if (planningQuery.data?.lock_status === 'locked') return;
                      const field = event.colDef.field;
                      if (!field) return;
                      rowUpdateMutation.mutate({ id: event.data.id, patch: { [field]: event.newValue } });
                    }}
                  />
                </div>
              )}
              {planningView === 'outliner' && (
                <div className="ws-outliner-list">
                  {sortedRows.map((row) => (
                    <button key={row.id} className="ws-outliner-item" onClick={() => setFilterStatus(row.status)}>
                      <span className="ws-outliner-index">Ch. {row.chapter_number}</span>
                      <span className="ws-outliner-main">
                        <span className="ws-outliner-title">{row.title || 'Title still needed'}</span>
                        <span className="ws-outliner-meta">{row.structure_role} · {row.pov} · {row.target_words} words</span>
                      </span>
                      <Badge label={formatQueueState(row.status)} variant={statusVariant(row.status)} />
                    </button>
                  ))}
                </div>
              )}
              {planningView === 'corkboard' && (
                <div className="ws-corkboard-grid">
                  {sortedRows.map((row) => (
                    <article key={row.id} className="ws-corkcard">
                      <div className="ws-corkcard-head">
                        <span className="ws-corkcard-chapter">Chapter {row.chapter_number}</span>
                        <Badge label={formatQueueState(row.status)} variant={statusVariant(row.status)} />
                      </div>
                      <h4>{row.title || 'Title still needed'}</h4>
                      <p>{row.notes?.trim() || 'Add planning notes before this scene is ready.'}</p>
                      <div className="ws-corkcard-meta">{row.structure_role} · {row.pov} · target {row.target_words} words</div>
                    </article>
                  ))}
                </div>
              )}
            </>
          )}
        </div>
      );
    }
    /* ── Profile-driven editor family selection ─────────────────────────────── */
    /* Block editing entirely when profile is missing or errored */
    if (editorProfileQuery.isError || !editorProfileQuery.data) {
      return (
        <div className="structured-data">
          <p className="text-muted text-sm">
            The guided editor could not load for this document type. Open it in the full Editor to view or edit directly, or retry to restore the guided workspace.
          </p>
        </div>
      );
    }
    if (!parsedPayload) {
      return (
        <div className="structured-data">
          <p className="text-muted text-sm">
            The guided editor is blocked because the document source is invalid. Fix the source formatting before returning to guided editing.
          </p>
        </div>
      );
    }
    if (editorProfileQuery.data?.guided_surface === 'blueprint' && parsedPayload) {
      if (showArtifactSource) {
        return (
          <div className="structured-data">
            <p className="text-xs text-muted" style={{ marginBottom: 8 }}>
              Source view shows the raw document data. The Blueprint editor above is the primary workspace — use this for precise changes or debugging.
            </p>
            <textarea
              className="editor-raw"
              value={rawText}
              onChange={(event) =>
                updateArtifactDraft((current) => ({
                  ...current,
                  rawText: event.target.value,
                  jsonError: null,
                }))}
              spellCheck={false}
              rows={28}
            />
          </div>
        );
      }
      return (
        <BlueprintGuidedEditor
          data={parsedPayload}
          readonly={artifactQuery.data?.lock?.status === 'locked'}
          validationErrors={validationErrors}
          profile={editorProfileQuery.data}
          onChange={(next) => saveStructuredPayload(next)}
          onRequestAdvancedMode={() => setShowArtifactSource(true)}
        />
      );
    }
    if (isStructuredArtifact && parsedPayload && editorProfileQuery.data?.json_schema && editorProfileQuery.data?.ui_schema) {
      return (
        <JsonFormsArtifactEditor
          data={parsedPayload}
          schema={editorProfileQuery.data.json_schema}
          uiSchema={editorProfileQuery.data.ui_schema}
          readonly={artifactQuery.data?.lock?.status === 'locked'}
          onChange={(next) => saveStructuredPayload(next)}
        />
      );
    }
    if (isManuscript && parsedPayload) {
      const manuscriptField = editorProfileQuery.data?.manuscript_field;
      if (!manuscriptField) {
        return (
          <div className="structured-data">
            <p className="text-muted text-sm">
              The manuscript editor cannot load — the document is missing a required writing field. Open this document in the full Editor for direct access, or check that the Blueprint is valid.
            </p>
          </div>
        );
      }
      const manuscriptHtml = parsedPayload[manuscriptField];
      if (typeof manuscriptHtml !== 'string') {
        return (
          <div className="structured-data">
            <p className="text-muted text-sm">
              Manuscript content could not be displayed — the expected writing field (<code>{manuscriptField}</code>) is missing or in an unexpected format. Open this document in the full Editor, or check the artifact state.
            </p>
          </div>
        );
      }
      return (
        <TiptapManuscriptEditor
          content={manuscriptHtml}
          disabled={artifactQuery.data?.lock?.status === 'locked' && !createRevision}
          onChange={(next) => saveStructuredPayload(setPayloadField(parsedPayload, manuscriptField, next))}
        />
      );
    }
    return (
      <div className="structured-data">
        <p className="text-muted text-sm">
          This document type does not have a guided editor available. Open it in the full Editor to view or edit its contents directly.
        </p>
      </div>
    );
  };

  const renderInspector = () => {
    if (inspectorTab === 'history') {
      return <RevisionTimeline revisions={revisionIds} current={artifactQuery.data?.revision?.revision_id ?? artifactId} onSelect={setDiffRevision} />;
    }
    if (inspectorTab === 'lineage') {
      return (
        <div className="text-sm">
          <p><strong>Parent version:</strong> {lineageQuery.data?.parent_revision ?? '—'}</p>
          <p><strong>Derived versions:</strong> {(lineageQuery.data?.children ?? []).join(', ') || '—'}</p>
          <p><strong>Version history:</strong> {(lineageQuery.data?.revision_history ?? []).join(' → ') || '—'}</p>
        </div>
      );
    }
    if (inspectorTab === 'diff') {
      return (
        <>
          <select className="select" value={diffRevision} onChange={(e) => setDiffRevision(e.target.value)}>
            <option value="">Select a version…</option>
            {revisionIds.filter((revision) => revision !== artifactQuery.data?.revision?.revision_id).map((revision) => (
              <option key={revision} value={revision}>{revision}</option>
            ))}
          </select>
          {diffQuery.isLoading && <LoadingSpinner size="sm" message="Preparing diff…" />}
          {!diffQuery.isLoading && diffQuery.data?.diff ? <DiffPanel diff={diffQuery.data.diff} /> : (!diffQuery.isLoading && <p className="text-xs text-muted">Choose a version to compare.</p>)}
        </>
      );
    }
    if (inspectorTab === 'export') {
      return (
        <div className="flex flex-col gap-2">
          {exportActions.map((action) => (
            <button
              key={action.scope}
              className={`btn ${action.scope === 'release' || action.scope === 'project' ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => exportMutation.mutate({
                scope: action.scope,
                artifactIdOverride: artifactId ? null : action.artifact_id ?? null,
                checkpointIdOverride: currentCheckpointId ? null : action.checkpoint_id ?? null,
              })}
              disabled={
                exportMutation.isPending
                || action.available === false
                || (action.scope === 'artifact' && !(action.artifact_id ?? artifactId))
                || (
                  (action.scope === 'checkpoint' || action.scope === 'release')
                  && !(action.checkpoint_id ?? currentCheckpointId)
                )
              }
              title={action.blocked_reason ?? action.description}
            >
              {action.label}
            </button>
          ))}
          {latestExport && <a className="text-sm" href={latestExport.download_url}>{latestExport.label}</a>}
          {releaseState && (
            <div className="card" style={{ padding: 12 }}>
              <p><strong>Export readiness</strong></p>
              <p className="text-xs text-muted">Approved chapters: {releaseState.approved_count}/{releaseState.total_count}</p>
              <p className="text-xs text-muted">Blueprint Version: {releaseState.governing_spec_revision_id ?? '—'}</p>
              <p className="text-xs text-muted">Source record: {releaseState.provenance_complete ? 'complete' : 'blocked'}</p>
              {releaseState.provenance_blockers?.map((blocker) => (
                <p key={blocker} className="text-xs text-muted">{blocker}</p>
              ))}
              {Object.entries(releaseState.predraft_revision_ids ?? {}).map(([key, value]) => (
                <p key={key} className="text-xs text-muted">{formatArtifactType(key)}: {value ?? 'No saved version yet'}</p>
              ))}
              {releaseState.runtime_control_audit?.length ? (
                <>
                  <p className="text-xs text-muted" style={{ marginTop: 10 }}>Story controls record</p>
                  {releaseState.runtime_control_audit.map((ref) => (
                    <p key={ref.ref_id} className="text-xs text-muted">{summarizeReference(ref)}</p>
                  ))}
                </>
              ) : null}
              {releaseState.chapter_clearance?.length ? (
                <>
                  <p className="text-xs text-muted" style={{ marginTop: 10 }}>Chapter approvals</p>
                  {releaseState.chapter_clearance.map((chapter) => (
                    <div key={chapter.packet_id} style={{ borderTop: '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: 8 }}>
                      <p className="text-xs text-muted">
                        Chapter {chapter.chapter_number}: {formatQueueState(chapter.queue_state)} | Source Document {chapter.provenance_complete ? 'Complete' : 'Blocked'}
                      </p>
                      {chapter.blockers.map((blocker) => (
                        <p key={`${chapter.packet_id}-${blocker}`} className="text-xs text-muted">{blocker}</p>
                      ))}
                    </div>
                  ))}
                </>
              ) : null}
            </div>
          )}
          {releaseState?.blockers?.map((blocker) => <p key={blocker} className="text-xs text-muted">{blocker}</p>)}
        </div>
      );
    }
    if (inspectorTab === 'reference') {
      const packControls = runtimeControls.filter(
        (c) => c.control_path.startsWith('runtime_controls.selected_packs.'),
      );
      return (
        <div className="flex flex-col gap-3" data-testid="reference-packs-panel">
          {/* ---- Source Documents (pinnable project docs) ---- */}
          <div className="ws-section-header" style={{ paddingBottom: 'var(--space-2)', marginBottom: 0, borderBottom: '1px solid var(--color-border)' }}>
            <div className="ws-section-subtitle">Source Documents</div>
          </div>
          {/* Filter tabs */}
          <div className="flex gap-1 flex-wrap" style={{ marginBottom: 4 }}>
            {(['all', 'blueprint', 'planning', 'chapters'] as const).map((f) => (
              <button
                key={f}
                className={`btn btn-sm ${refDocFilter === f ? 'btn-primary' : 'btn-ghost'}`}
                style={{ fontSize: '0.7rem', padding: '2px 6px' }}
                onClick={() => {
                  setRefDocFilter(f);
                  // Ensure docLibQuery is enabled when user browses reference docs
                  if (!showDocLibrary) setShowDocLibrary(true);
                }}
              >
                {f === 'all' ? 'All' : f === 'blueprint' ? 'Blueprint' : f === 'planning' ? 'Planning' : 'Drafts'}
              </button>
            ))}
          </div>
          {/* Pinned document preview */}
          {pinnedReferenceArtifactId && (
            <div className="card" style={{ padding: 'var(--space-3)', background: 'var(--color-surface-raised, #f9fafb)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 6 }}>
                <div className="ws-section-subtitle" style={{ fontSize: '0.75rem' }}>
                  Pinned: {formatArtifactType(
                    docLibQuery.data?.artifacts.find(a => a.artifact_id === pinnedReferenceArtifactId)?.type
                    ?? graphData?.nodes.find(n => n.artifact_id === pinnedReferenceArtifactId)?.kind
                    ?? '',
                  )}
                </div>
                <button
                  className="btn btn-ghost btn-sm"
                  style={{ fontSize: '0.65rem', padding: '1px 4px' }}
                  onClick={() => setPinnedReferenceArtifactId(null)}
                >
                  Unpin
                </button>
              </div>
              {pinnedRefQuery.isLoading && <p className="text-xs text-muted">Loading…</p>}
              {pinnedRefQuery.data?.artifact && (() => {
                const a = pinnedRefQuery.data.artifact as Record<string, unknown>;
                // Try to show readable text content. Prose artifacts have a `content` or `text` field.
                // Structured artifacts (spec, planning docs) expose design fields directly.
                const prose = (typeof a['content'] === 'string' && a['content'])
                  || (typeof a['text'] === 'string' && a['text']);
                const DESIGN_PREVIEW_KEYS = ['title', 'genre', 'premise', 'logline', 'synopsis', 'structure_model', 'chapter_count', 'themes', 'protagonist', 'setting', 'tone'];
                const structuredLines = DESIGN_PREVIEW_KEYS
                  .filter(k => a[k] != null && a[k] !== '')
                  .map(k => `${k.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}: ${Array.isArray(a[k]) ? (a[k] as string[]).join(', ') : String(a[k])}`);
                const preview = prose
                  ? prose.slice(0, 1200)
                  : structuredLines.length > 0
                    ? structuredLines.join('\n')
                    : 'No readable content available.';
                return (
                  <div style={{ maxHeight: 200, overflowY: 'auto', fontSize: '0.75rem', lineHeight: 1.5, whiteSpace: 'pre-wrap', color: 'var(--color-text-secondary)' }}>
                    {preview}
                  </div>
                );
              })()}
            </div>
          )}
          {/* Document list */}
          <div style={{ maxHeight: 240, overflowY: 'auto' }}>
            {refDocArtifacts.length === 0 && (
              <p className="text-xs text-muted">No project documents found. Generate your Blueprint to create your first documents.</p>
            )}
            {refDocArtifacts.slice(0, 20).map((artifact) => {
              const isPinned = pinnedReferenceArtifactId === artifact.artifact_id;
              return (
                <div
                  key={artifact.artifact_id}
                  style={{ padding: '4px 0', borderBottom: '1px solid var(--color-border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 4 }}
                >
                  <div style={{ minWidth: 0, flex: 1 }}>
                    <div className="text-xs truncate" style={{ fontWeight: 500 }}>{formatArtifactType(artifact.type)}</div>
                    <div className="text-xs text-muted truncate" style={{ maxWidth: 140 }}>{artifact.artifact_id?.slice(0, 12)}</div>
                  </div>
                  <button
                    className={`btn btn-sm ${isPinned ? 'btn-primary' : 'btn-ghost'}`}
                    style={{ fontSize: '0.65rem', padding: '1px 5px', flexShrink: 0 }}
                    onClick={() => setPinnedReferenceArtifactId(isPinned ? null : artifact.artifact_id)}
                    title={isPinned ? 'Unpin reference' : 'Pin as reference while writing'}
                  >
                    {isPinned ? 'Pinned' : 'Pin'}
                  </button>
                </div>
              );
            })}
          </div>

          {/* ---- Style / Diction Packs ---- */}
          {packControls.length > 0 && (
            <>
              <div className="ws-section-header" style={{ paddingBottom: 'var(--space-2)', marginBottom: 0, borderBottom: '1px solid var(--color-border)', marginTop: 8 }}>
                <div className="ws-section-subtitle">Style Packs</div>
                <span className="text-xs text-muted">{packControls.length} pack types</span>
              </div>
              {packControls.map((pack) => {
                const isSelected = selectedControlPath === pack.control_path;
                return (
                  <div key={pack.control_path} className="card" style={{ padding: 'var(--space-3)' }}>
                    <button
                      type="button"
                      className="ws-control-chip"
                      style={{ width: '100%', textAlign: 'left' }}
                      onClick={() => setSelectedControlPathOverride(pack.control_path)}
                      aria-expanded={isSelected}
                    >
                      <div style={{ minWidth: 0, overflow: 'hidden' }}>
                        <div className="ws-control-chip-label truncate">{pack.group}</div>
                        <div className="ws-control-chip-value truncate text-xs text-muted">
                          {pack.selected_id ? pack.label : 'No selection'}
                        </div>
                      </div>
                    </button>
                    {isSelected && runtimeControlDetailQuery.data && (
                      <div style={{ marginTop: 8 }}>
                        {runtimeControlDetailQuery.data.options && runtimeControlDetailQuery.data.options.length > 0 && (
                          <div className="flex gap-2 flex-wrap" style={{ marginBottom: 8 }}>
                            {runtimeControlDetailQuery.data.options.map((option) => {
                              const isActive = option.id === runtimeControlDetailQuery.data?.selected_id;
                              return (
                                <button
                                  key={option.id}
                                  className={`btn ${isActive ? 'btn-primary' : 'btn-secondary'} btn-sm`}
                                  onClick={() => applyRuntimeControlSelection(pack.control_path, option.id, option.label, option.summary)}
                                  disabled={runtimeControlMutation.isPending || isActive}
                                  title={option.summary}
                                  style={{ maxWidth: 180, overflow: 'hidden', textOverflow: 'ellipsis' }}
                                >
                                  {option.label}
                                </button>
                              );
                            })}
                          </div>
                        )}
                        <RuntimeControlDetailSummary detail={runtimeControlDetailQuery.data} />
                      </div>
                    )}
                  </div>
                );
              })}
            </>
          )}
          {packControls.length === 0 && (
            <p className="text-xs text-muted">
              Style packs become available after Blueprint generation.
            </p>
          )}
        </div>
      );
    }
    if (selectedPacket) {
      return (
        <div className="flex flex-col gap-3 text-sm">
          <p><strong>{selectedPacket.title}</strong></p>
          <p>Status: {formatQueueState(selectedPacket.queue_state)}</p>
          <p>Approval: {formatApprovalStatus(selectedPacket.approval_status)}</p>
          <p>Source record: {selectedPacket.release_clearance?.provenance_complete ? 'Complete' : 'Incomplete'}</p>
          <p className="text-xs text-muted">{selectedPacket.blocking_reasons.length > 0 ? selectedPacket.blocking_reasons.join(' ') : '[No blockers]'}</p>
          {selectedPacket.release_clearance?.blockers?.map((blocker) => <p key={blocker} className="text-xs text-muted">{blocker}</p>)}
          {selectedPacket.release_blockers.map((blocker) => <p key={blocker} className="text-xs text-muted">{blocker}</p>)}
        </div>
      );
    }
    if (!currentCheckpoint) {
      return (
        <div className="flex flex-col gap-3 text-sm">
          <p><strong>Review gate details</strong></p>
          <p>Open a document, chapter, or planning surface from the Binder to see its governance checkpoint and approval status here.</p>
        </div>
      );
    }
    return (
      <div className="flex flex-col gap-3 text-sm">
        <p><strong>{currentCheckpoint.label}</strong></p>
        <p>{currentCheckpoint.summary}</p>
        <p className="text-xs text-muted">{currentCheckpoint.default_behavior}</p>
        {currentCheckpoint.required_artifact_ids?.length ? (
          <p className="text-xs text-muted">
            Required documents: {currentCheckpoint.required_artifact_ids.join(', ')}
          </p>
        ) : null}
        {currentCheckpoint.validation_state && (
          <div className="card" style={{ padding: 12 }}>
            <p><strong>Gate readiness</strong></p>
            <p className="text-xs text-muted">
              {currentCheckpoint.validation_state.ready ? 'Ready for approval.' : 'Blocked pending blueprint repair.'}
            </p>
            <p className="text-xs text-muted">
              Checked documents: {currentCheckpoint.validation_state.validated_count}/{currentCheckpoint.validation_state.required_count}
            </p>
            {Object.values(currentCheckpoint.validation_state.artifact_states).map((artifactState) => (
              <p key={artifactState.artifact_id} className="text-xs text-muted">
                {formatArtifactType(artifactState.artifact_type ?? artifactState.artifact_id)}: {artifactState.ok ? 'ready' : `blocked (${artifactState.error_count} issue${artifactState.error_count === 1 ? '' : 's'})`}
              </p>
            ))}
            {currentCheckpoint.validation_state.missing_control_paths?.map((path) => (
              <p key={path} className="text-xs text-muted">Missing Story Control: {path}</p>
            ))}
          </div>
        )}
        {currentCheckpoint.blocking_reasons?.map((reason) => (
          <p key={reason} className="text-xs text-muted">{reason}</p>
        ))}
        <div className="flex gap-2 flex-wrap">
          <button className="btn btn-secondary btn-sm" onClick={() => checkpointDecisionMutation.mutate({ status: 'approved' })} disabled={!selectedCheckpointId || checkpointDecisionMutation.isPending}>Approve</button>
          <button className="btn btn-secondary btn-sm" onClick={() => checkpointDecisionMutation.mutate({ status: 'rejected' })} disabled={!selectedCheckpointId || checkpointDecisionMutation.isPending}>Reject</button>
          <button className="btn btn-ghost btn-sm" onClick={() => checkpointDecisionMutation.mutate({ status: 'defaulted' })} disabled={!selectedCheckpointId || checkpointDecisionMutation.isPending}>Use suggested default</button>
        </div>
        <p className="text-xs text-muted">{currentCheckpoint.review_note ?? 'No explicit review note recorded yet.'}</p>

        <ConsoleDisclosure title="Advanced Details">
          {artifactDependencies.length > 0 && (
            <ImpactSummary dependencies={artifactDependencies} />
          )}
          {projectId && (
            <GovernancePanel projectId={projectId} compact />
          )}
        </ConsoleDisclosure>
      </div>
    );
  };

  if (resolution === 'resolving') {
    return <LoadingSpinner message="Resolving project context…" />;
  }
  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Writing Studio"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }
  if (graphQuery.isLoading) return <LoadingSpinner message="Loading Writing Studio…" />;

  return (
    <div>
      {/* Project context bar - always visible */}
      <div className="project-context-bar" data-testid="ws-context-bar">
        <div className="project-context-bar-title">
          <span aria-hidden="true">📝</span>
          <div>
            <h1 style={{ fontSize: 'inherit', fontWeight: 'inherit', margin: 0 }}>{graphData?.project_title ?? 'Writing Studio'}</h1>
            <p className="text-xs text-muted" style={{ margin: 0 }}>
              Writing Studio
            </p>
          </div>
        </div>
        <div className="project-context-bar-meta">
          {workflowQuery.data?.status && <Badge label={formatWorkflowStatus(workflowQuery.data.status)} variant="neutral" />}
          <button className="btn btn-ghost btn-sm" onClick={() => navigate(buildProjectPath('/dashboard', projectId))}>← Overview</button>
        </div>
      </div>

      {handoffFocusSummary && (
        <div className="card ws-handoff-banner" data-testid="workstation-handoff-focus">
          <p className="text-sm text-muted">{handoffFocusSummary}</p>
        </div>
      )}

    <PanelGroup direction="horizontal" className="ws-layout-panels ws-layout-grid workspace-density">
      {/* Left column: binder first, support second */}
      <Panel defaultSize={20} minSize={18} collapsible className="ws-left-column ws-density-column">
        <div className="card ws-binder-card ws-density-card">
          <div className="ws-binder-header">
            <div className="ws-binder-header-content">
              <div className="ws-section-title">Binder</div>
              <div className="ws-section-subtitle">
                {binderArtifactCount} document{binderArtifactCount === 1 ? '' : 's'}
                {selectedNode ? ` · ${activeArtifactTitle}` : ''}
              </div>
            </div>
          </div>
          <div style={{ padding: '4px 8px 0' }}>
            <label className="text-xs text-muted" htmlFor="binder-search-input" style={{ display: 'block', marginBottom: 4 }}>
              Binder search (current project outline)
            </label>
            <input
              id="binder-search-input"
              type="text"
              className="input"
              placeholder="Search documents…"
              value={binderSearch}
              onChange={(e) => setBinderSearch(e.target.value)}
              style={{ fontSize: 'var(--text-xs)', padding: '4px 8px', width: '100%' }}
              aria-label="Search documents in binder"
            />
          </div>
          <div className="ws-binder-tree">
            {binderError ? (
              <div style={{ padding: 'var(--space-4)' }}>
                <p className="text-sm text-muted" style={{ marginBottom: 8 }}>{getBinderErrorMessage(graphQuery.error, binderMalformed)}</p>
                <button className="btn btn-secondary btn-sm" onClick={() => graphQuery.refetch()}>Retry</button>
              </div>
            ) : !graphData?.nodes?.length ? (
              <p className="text-sm text-muted" style={{ padding: 'var(--space-4)' }}>Start a guided workflow to generate project documents — your Blueprint, chapters, and planning boards will appear here.</p>
            ) : (
            <Tree<BinderNodeData>
              data={filteredTreeData}
              idAccessor="id"
              childrenAccessor="children"
              selection={activeBinderSelectionId}
              width={260}
              height={480}
              indent={16}
              rowHeight={34}
              onMove={(args) => onTreeMove({ dragIds: args.dragIds as string[], parentId: args.parentId as string | null, index: args.index })}
              onRename={({ id, name }) => renameMutation.mutate({ nodeId: String(id), title: name.trim() || 'Untitled' })}
              onSelect={(nodes) => {
                const first = nodes[0]?.data;
                if (!first) return;
                selectNode(first);
              }}
            >
              {({ node, style, dragHandle }) => (
                <div
                  style={{ ...style, display: 'flex', alignItems: 'center', paddingInline: 8, gap: 6 }}
                  ref={dragHandle}
                  className={`binder-node ${node.isSelected ? 'selected' : ''}`}
                >
                  <span style={{ flexShrink: 0, fontSize: '0.95em' }}>{artifactIcon(node.data.kind)}</span>
                  <span className="truncate" style={{ fontSize: 'var(--text-sm)' }}>
                    {typeof node.data.metadata?.type === 'string'
                      ? formatArtifactType(node.data.metadata.type)
                      : node.data.title}
                  </span>
                </div>
              )}
            </Tree>
            )}
          </div>
        </div>
        <WorkstationDisclosureCard
          title="Document Library"
          summary={docLibrarySummary}
          detail={docLibraryDetail}
          open={showDocLibrary}
          onToggle={() => setShowDocLibrary((value) => !value)}
        >
          <div className="workspace-library-shell">
            <div className="workspace-library-header">
              <div className="workspace-library-count text-xs text-muted">
                {docLibArtifacts.length} visible
                {docLibQuery.data?.artifacts && docLibArtifacts.length !== docLibQuery.data.artifacts.length
                  ? ` · ${docLibQuery.data.artifacts.length} total`
                  : ''}
              </div>
            </div>
            <div className="workspace-library-filter-row">
              <label className="text-xs text-muted" htmlFor="doc-library-search-input" style={{ marginRight: 8 }}>
                Library search (project documents)
              </label>
              <input
                id="doc-library-search-input"
                type="text"
                className="input"
                placeholder="Search documents…"
                value={docLibSearch}
                onChange={(event) => setDocLibSearch(event.target.value)}
                style={{ fontSize: 'var(--text-xs)', padding: '4px 8px' }}
              />
              <div className="workspace-library-filters">
                <select
                  aria-label="Filter by document type"
                  className="select"
                  value={docLibTypeFilter}
                  onChange={(event) => setDocLibTypeFilter(event.target.value)}
                  style={{ fontSize: 'var(--text-xs)' }}
                >
                    <option value="">All types</option>
                  {docLibTypeOptions.map((type) => (
                    <option key={type} value={type}>{formatArtifactType(type)}</option>
                  ))}
                </select>
                <select
                  aria-label="Filter by lock status"
                  className="select"
                  value={docLibLockFilter}
                  onChange={(event) => setDocLibLockFilter(event.target.value)}
                  style={{ fontSize: 'var(--text-xs)' }}
                >
                  <option value="">Lock status</option>
                  <option value="locked">Locked</option>
                  <option value="unlocked">Unlocked</option>
                </select>
                <select
                  aria-label="Sort documents by"
                  className="select"
                  value={docLibSort}
                  onChange={(event) => setDocLibSort(event.target.value)}
                  style={{ fontSize: 'var(--text-xs)' }}
                >
                  <option value="id-asc">Name A-Z</option>
                  <option value="id-desc">Name Z-A</option>
                  <option value="type">Type</option>
                </select>
              </div>
            </div>
            <div className="workspace-library-list">
              {docLibQuery.isLoading ? <p className="text-xs text-muted">Loading…</p> : null}
              {docLibArtifacts.length === 0 && !docLibQuery.isLoading ? (
                <p className="text-xs text-muted">No documents match these filters.</p>
              ) : null}
              {docLibArtifacts.map((artifact) => (
                <article
                  key={artifact.artifact_id}
                  className="workspace-library-item"
                  onClick={() => {
                    const node = graphData?.nodes.find((candidate) => candidate.artifact_id === artifact.artifact_id);
                    if (node) {
                      selectNode(node);
                    } else {
                      navigate(buildProjectPath('/workstation', projectId, { artifact_id: artifact.artifact_id }));
                    }
                  }}
                >
                  <div className="workspace-library-item-head">
                    <div style={{ minWidth: 0, flex: 1 }}>
                      <div className="workspace-library-item-title">
                        {formatArtifactType(artifact.type)}
                      </div>
                    </div>
                    {artifact.lock_status ? (
                      <Badge
                        label={formatLockStatus(artifact.lock_status)}
                        variant={artifact.lock_status === 'locked' ? 'locked' : 'neutral'}
                      />
                    ) : null}
                  </div>
                  <div className="workspace-library-item-meta">
                    {artifact.revision_count != null ? <span>Version {artifact.revision_count}</span> : null}
                  </div>
                  <div className="workspace-library-item-actions">
                    <button
                      className="btn btn-ghost btn-sm"
                      onClick={(event) => {
                        event.stopPropagation();
                        openInspector('Document Quick Preview', {
                          artifact_id: artifact.artifact_id,
                          type: artifact.type,
                          project_id: artifact.project_id,
                          lock_status: artifact.lock_status ?? 'unknown',
                        });
                      }}
                    >
                      Preview
                    </button>
                    <button
                      className="btn btn-secondary btn-sm"
                      onClick={(event) => {
                        event.stopPropagation();
                        const node = graphData?.nodes.find((candidate) => candidate.artifact_id === artifact.artifact_id);
                        if (node) {
                          selectNode(node);
                        } else {
                          navigate(buildProjectPath('/workstation', projectId, { artifact_id: artifact.artifact_id }));
                        }
                      }}
                    >
                      Edit
                    </button>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </WorkstationDisclosureCard>
        <WorkstationDisclosureCard
          title="Project Status & Progress"
          summary={stageRailSummary}
          detail={stageRailDetail}
          open={stageRailOpen}
          onToggle={() => setStageRailOpen((value) => !value)}
          badge={releaseState ? (
            <Badge
              label={releaseState.ready ? 'Export ready' : `${releaseState.approved_count}/${releaseState.total_count}`}
              variant={releaseState.ready ? 'success' : 'neutral'}
            />
          ) : null}
        >
          {renderStageRail()}
        </WorkstationDisclosureCard>
      </Panel>
      <PanelResizeHandle className="ws-panel-resize-handle" />

      {/* Center column: document header + tabs + workspace */}
      <Panel defaultSize={60} minSize={48} className="ws-center-column ws-density-column">
        <div className="card ws-density-card ws-center-top-card" style={{ overflow: 'visible' }}>
          <div className="ws-doc-header">
            <div className="ws-doc-header-main">
              <div className="ws-doc-kicker">{workspaceKickerLabel(workspaceTab, selectedPacket)}</div>
              <div className="ws-doc-title" data-testid="ws-doc-title">{currentWorkspaceTitle}</div>
              <div className="ws-doc-meta">{currentWorkspaceMeta}</div>
              {workspaceTab !== 'overview' && (
                <div className="ws-doc-link-row">
                  <button
                    className="btn btn-ghost btn-sm"
                    onClick={() => navigate(buildProjectPath(`/artifacts/${encodeURIComponent(artifactId)}`, projectId))}
                    disabled={!artifactId}
                  >
                    Details
                  </button>
                  {selectedNode?.editor_route?.startsWith('/editor/') && !selectedPacket ? (
                    <button className="btn btn-ghost btn-sm" onClick={() => navigate(buildProjectPath(selectedNode.editor_route!, projectId))}>
                      Full Editor
                    </button>
                  ) : null}
                </div>
              )}
            </div>
            <div className="ws-doc-status">
              {workspaceTab === 'overview' ? (
                <Badge label={currentCheckpointLabel} variant="neutral" />
              ) : selectedPacket ? (
                <>
                  <Badge label={formatQueueState(selectedPacket.queue_state)} variant={statusVariant(selectedPacket.queue_state)} />
                  <Badge label={formatApprovalStatus(selectedPacket.approval_status)} variant={selectedPacket.approval_status === 'approved' ? 'success' : 'neutral'} />
                </>
              ) : (
                <Badge
                  label={formatLockStatus(artifactQuery.data?.lock?.status ?? 'unknown')}
                  variant={artifactQuery.data?.lock?.status === 'locked' ? 'locked' : 'warning'}
                />
              )}
            </div>
          </div>
          <div className="ws-toolbar">
            <div className="ws-tabs">
              <button className={`ws-tab ${workspaceTab === 'overview' ? 'active' : ''}`} onClick={() => setWorkspaceTabOverride('overview')}>Overview</button>
              <button className={`ws-tab ${workspaceTab === 'artifact' ? 'active' : ''}`} onClick={() => setWorkspaceTabOverride('artifact')}>Document</button>
              <button className={`ws-tab ${workspaceTab === 'planning' ? 'active' : ''}`} onClick={() => setWorkspaceTabOverride('planning')}>{EMBEDDED_PLANNING_LABEL}</button>
            </div>
            {workspaceTab !== 'overview' && (
              <div className="ws-toolbar-actions">
                {editorProfileQuery.data?.guided_surface === 'blueprint' && !selectedPacket ? (
                  <div className="ws-toolbar-group">
                    <button
                      className={`btn btn-sm ${showArtifactSource ? 'btn-ghost' : 'btn-secondary'}`}
                      onClick={() => setShowArtifactSource(false)}
                      disabled={!artifactId}
                    >
                      {editorProfileQuery.data?.guided_label ?? 'Guided editor'}
                    </button>
                    <button
                      className={`btn btn-sm ${showArtifactSource ? 'btn-secondary' : 'btn-ghost'}`}
                      onClick={() => setShowArtifactSource(true)}
                      disabled={!artifactId}
                    >
                      {editorProfileQuery.data?.source_mode_label ?? 'Advanced Source'}
                    </button>
                  </div>
                ) : null}
                <label className="ws-revision-toggle">
                  <input
                    type="checkbox"
                    checked={createRevision}
                    onChange={(e) => updateArtifactDraft((current) => ({ ...current, createRevision: e.target.checked }))}
                  />
                  Save as new version
                </label>
                <div className="ws-toolbar-group">
                  {isSpec ? (
                    <button className="btn btn-secondary btn-sm" onClick={() => lockSpecMutation.mutate()} disabled={lockSpecMutation.isPending || !artifactId}>
                      Review & Lock Blueprint
                    </button>
                  ) : null}
                  {artifactQuery.data?.lock?.status === 'locked' ? (
                    <button className="btn btn-ghost btn-sm" onClick={() => unlockMutation.mutate()} disabled={unlockMutation.isPending || !artifactId}>
                      Unlock
                    </button>
                  ) : null}
                  {!selectedPacket ? (
                    <button className="btn btn-primary btn-sm" onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending || !artifactId}>
                      Save
                    </button>
                  ) : null}
                </div>
              </div>
            )}
          </div>
          {graphData?.ambiguities?.map((note) => <p key={note} className="text-xs text-muted" style={{ padding: '4px 20px 8px' }}>{note}</p>)}
        </div>

        <div className="card ws-main-workspace ws-density-card">
          {validationErrors.length > 0 && editorProfileQuery.data?.guided_surface !== 'blueprint' && <div style={{ marginBottom: 12 }}><ValidationCallout errors={validationErrors} isValid={false} /></div>}
          {jsonError && <p className="text-xs text-danger" style={{ marginBottom: 8 }}>{jsonError}</p>}
          {renderArtifactWorkspace()}
        </div>
        <div className="ws-support-grid">
          <WorkstationDisclosureCard
            title="Chapters"
            summary={chapterSummary}
            detail={chapterDetail}
            open={chapterQueueOpen}
            onToggle={() => setChapterQueueOpen((value) => !value)}
            badge={chapterPackets.length > 0 ? (
              <Badge
                label={releaseState?.ready ? 'Ready to export' : `${releaseState?.approved_count ?? 0}/${releaseState?.total_count ?? chapterPackets.length}`}
                variant={releaseState?.ready ? 'success' : 'neutral'}
              />
            ) : null}
          >
            {renderChapterQueue()}
          </WorkstationDisclosureCard>
          <WorkstationDisclosureCard
            title="Writer Actions & Governance"
            summary={writerActionsSummary}
            detail={writerActionsDetail}
            open={writerActionsOpen}
            onToggle={() => setWriterActionsOpen((value) => !value)}
          >
            {renderWriterActionBar()}
          </WorkstationDisclosureCard>
          {showRuntimeControls ? (
            <WorkstationDisclosureCard
              title="Story Controls"
              summary={storyControlsSummary}
              detail={storyControlsDetail}
              open={storyControlsOpen}
              onToggle={() => setStoryControlsOpen((value) => !value)}
            >
              {renderRuntimeControls(runtimeControls)}
            </WorkstationDisclosureCard>
          ) : null}
        </div>
      </Panel>
      <PanelResizeHandle className="ws-panel-resize-handle" />

      {/* Right column: inspector */}
      <Panel defaultSize={20} minSize={15} collapsible className="ws-density-column">
        <div className="card ws-density-card ws-inspector-panel" style={{ minHeight: 0, padding: 'var(--space-4)' }}>
          <div className="ws-inspector-header">
            <div>
              <div className="ws-section-title">{inspectorLabels[inspectorTab]}</div>
              <div className="ws-section-subtitle">{inspectorDescriptions[inspectorTab]}</div>
            </div>
            {inspectorTab === 'reference' ? <Badge label="Default writing support" variant="info" /> : null}
          </div>
          <div className="ws-tabs ws-inspector-primary-tabs">
            {(['reference', 'checkpoint'] as const).map((tab) => (
              <button key={tab} className={`ws-tab ${inspectorTab === tab ? 'active' : ''}`} onClick={() => setInspectorTab(tab)}>
                {inspectorLabels[tab]}
              </button>
            ))}
          </div>
          <div className="ws-tabs ws-inspector-secondary-tabs">
            {(['history', 'lineage', 'diff', 'export'] as const).map((tab) => (
              <button key={tab} className={`ws-tab ws-tab-secondary ${inspectorTab === tab ? 'active' : ''}`} onClick={() => setInspectorTab(tab)}>
                {inspectorLabels[tab]}
              </button>
            ))}
          </div>
          {renderInspector()}
        </div>
      </Panel>
      <ModeTransitionDialog
        open={showModeDialog}
        onClose={() => setShowModeDialog(false)}
        onConfirm={handleModeTransitionConfirm}
        loading={modeTransitionMutation.isPending}
        transitionWarnings={modeTransitionMutation.data?.transition.warnings ?? []}
        governanceImpact={modeTransitionMutation.data?.transition.governance_impact}
      />
    </PanelGroup>
    </div>
  );
}
const EMBEDDED_PLANNING_LABEL = 'Scene Planner';
