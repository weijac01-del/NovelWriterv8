import { useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Tree } from 'react-arborist';
import { AgGridReact } from '@ag-grid-community/react';
import { ClientSideRowModelModule } from '@ag-grid-community/client-side-row-model';
import type { ColDef, RowDragEndEvent } from '@ag-grid-community/core';
import Editor from '@monaco-editor/react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  approveChapterPacket,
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
  unlockArtifact,
  updateChapterPacket,
  updateCheckpointDecision,
  updatePlanningRow,
  updateRuntimeControl,
  validateArtifact,
  validateAndLockArtifact,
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
import { Badge } from '../components/shared/Badge';
import { DiffPanel } from '../components/shared/DiffPanel';
import { EmptyState } from '../components/shared/EmptyState';
import { GovernanceSummary } from '../components/shared/GovernanceSummary';
import { ImpactSummary } from '../components/shared/ImpactSummary';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { RevisionTimeline } from '../components/shared/RevisionTimeline';
import { ValidationCallout } from '../components/shared/ValidationCallout';
import { JsonFormsArtifactEditor } from '../components/editor/JsonFormsArtifactEditor';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';
import { EditorialPostureSummary } from '../components/workstation/EditorialPostureSummary';
import { RuntimeControlDetailSummary } from '../components/workstation/RuntimeControlDetailSummary';
import {
  formatApprovalStatus,
  formatQueueState,
  formatReviewStatus,
  formatRevisionLane,
  formatWorkflowMode,
  formatWorkflowModeNote,
  formatWorkflowStatus,
} from '../utils/displayLabels';

interface BinderNodeData extends WorkstationBinderNode {
  children?: BinderNodeData[];
}

const VALID_WORKSPACE_TABS = ['artifact', 'planning', 'raw'] as const;
type WorkspaceTab = (typeof VALID_WORKSPACE_TABS)[number];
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
  const requestedWorkspaceTab = searchParams.get('tab');
  const initialWorkspaceTab: WorkspaceTab | null = requestedWorkspaceTab
    && VALID_WORKSPACE_TABS.includes(requestedWorkspaceTab as WorkspaceTab)
    ? requestedWorkspaceTab as WorkspaceTab
    : null;

  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedSpecIdOverride, setSelectedSpecIdOverride] = useState<string | null>(null);
  const [manualPacketKey, setManualPacketKey] = useState<string | null>(null);
  const [sortBy, setSortBy] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [artifactDraft, setArtifactDraft] = useState<ArtifactDraftState | null>(null);
  const [workspaceTabOverride, setWorkspaceTabOverride] = useState<WorkspaceTab | null>(initialWorkspaceTab);
  const [inspectorTab, setInspectorTab] = useState<'checkpoint' | 'history' | 'lineage' | 'diff' | 'export'>('checkpoint');
  const [diffRevision, setDiffRevision] = useState('');
  const [latestExport, setLatestExport] = useState<{ label: string; download_url: string } | null>(null);
  const [selectedControlPathOverride, setSelectedControlPathOverride] = useState<string | null>(null);
  const [chapterDraftState, setChapterDraftState] = useState<ChapterDraftState | null>(null);
  const projectId = searchParams.get('project_id') ?? 'PROJ-001';

  const graphQuery = useQuery({
    queryKey: ['workstation-graph', projectId],
    queryFn: () => getWorkstationGraph(projectId),
  });

  const workflowQuery = useQuery({
    queryKey: ['workflow-state', projectId, graphQuery.data?.flagship_run_id],
    queryFn: () => getWorkflowState(graphQuery.data!.flagship_run_id!),
    enabled: !!graphQuery.data?.flagship_run_id,
  });

  const chapterPacketsQuery = useQuery({
    queryKey: ['chapter-packets', projectId],
    queryFn: () => getChapterPackets({ projectId }),
  });

  const runtimeCatalog = graphQuery.data?.runtime_control_catalog;
  const selectedControlPath = useMemo(() => {
    const controls = runtimeCatalog?.controls ?? [];
    if (selectedControlPathOverride && controls.some((control) => control.control_path === selectedControlPathOverride)) {
      return selectedControlPathOverride;
    }
    return controls[0]?.control_path ?? selectedControlPathOverride ?? 'story_architecture.framework_id';
  }, [runtimeCatalog?.controls, selectedControlPathOverride]);

  const runtimeControlDetailQuery = useQuery({
    queryKey: ['runtime-control-detail', projectId, selectedControlPath],
    queryFn: () => getRuntimeControlDetail(selectedControlPath, projectId),
    enabled: !!selectedControlPath,
  });

  const treeData = useMemo(() => {
    if (!graphQuery.data) return [];
    return buildTree(graphQuery.data.nodes, graphQuery.data.root_id);
  }, [graphQuery.data]);

  const routeSelectedNode = useMemo(() => {
    if (!graphQuery.data) return null;
    const targetArtifactId = searchParams.get('artifact_id') ?? graphQuery.data.default_artifact_id ?? null;
    const targetRowId = searchParams.get('row_id');
    return graphQuery.data.nodes.find((candidate) =>
      (targetRowId && candidate.planning_row_id === targetRowId)
      || candidate.artifact_id === targetArtifactId,
    ) ?? null;
  }, [graphQuery.data, searchParams]);

  const selectedNode = useMemo(() => {
    if (!graphQuery.data) return null;
    if (selectedNodeId) {
      return graphQuery.data.nodes.find((candidate) => candidate.id === selectedNodeId) ?? routeSelectedNode;
    }
    return routeSelectedNode;
  }, [graphQuery.data, routeSelectedNode, selectedNodeId]);

  const selectedPacketKey = manualPacketKey ?? (selectedNode?.metadata?.packet_id != null
    ? String(selectedNode.metadata.packet_id)
    : null);

  const selectedPacket = useMemo(() => {
    const packetId = selectedPacketKey ?? String(selectedNode?.metadata?.packet_id ?? '');
    if (!packetId) return null;
    return chapterPacketsQuery.data?.packets.find((packet) => packet.packet_id === packetId) ?? null;
  }, [chapterPacketsQuery.data?.packets, selectedNode?.metadata, selectedPacketKey]);

  const selectedSpecId = useMemo(() => {
    if (selectedSpecIdOverride) return selectedSpecIdOverride;
    if (selectedPacket?.spec_id) return selectedPacket.spec_id;
    if (selectedNode?.artifact_id?.startsWith('SPEC-')) return selectedNode.artifact_id;
    const requestedArtifactId = searchParams.get('artifact_id');
    if (requestedArtifactId?.startsWith('SPEC-')) return requestedArtifactId;
    return graphQuery.data?.nodes.find((node) => node.artifact_id?.startsWith('SPEC-'))?.artifact_id ?? '';
  }, [graphQuery.data?.nodes, searchParams, selectedNode?.artifact_id, selectedPacket?.spec_id, selectedSpecIdOverride]);

  const artifactId = selectedPacket?.artifact_id
    ?? selectedNode?.artifact_id
    ?? searchParams.get('artifact_id')
    ?? graphQuery.data?.default_artifact_id
    ?? selectedSpecId;
  const selectedCheckpointId = selectedPacket?.checkpoint_id
    ?? String(selectedNode?.metadata?.checkpoint_id ?? graphQuery.data?.active_checkpoint_id ?? 'spec');

  const planningQuery = useQuery({
    queryKey: ['planning-grid', projectId, selectedSpecId, sortBy, filterStatus],
    queryFn: () =>
      getPlanningGrid({
        projectId,
        specId: selectedSpecId,
        sortBy: sortBy || undefined,
        filterStatus: filterStatus || undefined,
      }),
    enabled: !!selectedSpecId,
  });

  const artifactQuery = useQuery({
    queryKey: ['artifact-workstation', artifactId],
    queryFn: () => getArtifactDetail(artifactId),
    enabled: !!artifactId,
  });

  const editorProfileQuery = useQuery({
    queryKey: ['artifact-editor-profile', artifactId],
    queryFn: () => getArtifactEditorProfile(artifactId),
    enabled: !!artifactId,
  });

  const historyQuery = useQuery({
    queryKey: ['artifact-history', artifactId],
    queryFn: () => getArtifactHistory(artifactId),
    enabled: !!artifactId,
  });

  const lineageQuery = useQuery({
    queryKey: ['artifact-lineage', artifactId],
    queryFn: () => getArtifactLineage(artifactId),
    enabled: !!artifactId,
  });

  const diffQuery = useQuery({
    queryKey: ['artifact-diff', artifactId, diffRevision],
    queryFn: () => getArtifactDiff(artifactId, diffRevision),
    enabled: !!artifactId && !!diffRevision,
  });

  const checkpointStates: WorkstationCheckpointState[] =
    workflowQuery.data?.checkpoints ?? graphQuery.data?.checkpoint_states ?? [];
  const currentCheckpoint = checkpointStates.find((item) => item.checkpoint_id === selectedCheckpointId)
    ?? checkpointStates[0];
  const currentCheckpointIndex = Math.max(0, checkpointStates.findIndex((item) => item.checkpoint_id === currentCheckpoint?.checkpoint_id));
  const runtimeControls = runtimeCatalog?.controls ?? graphQuery.data?.surfaced_runtime_controls ?? [];
  const exportActions = graphQuery.data?.export_actions ?? [];
  const artifactPayload = artifactQuery.data?.artifact as Record<string, unknown> | undefined;
  const artifactType = artifactQuery.data?.artifact?.metadata?.type;
  const artifactGovernance = selectedPacket?.governance ?? artifactQuery.data?.artifact?.governance;
  const artifactDependencies = selectedPacket?.dependencies ?? artifactQuery.data?.artifact?.dependencies ?? [];
  const modeMetadata = selectedPacket?.mode_metadata ?? artifactQuery.data?.artifact?.mode_metadata ?? null;
  const workflowMode = selectedPacket?.mode_metadata?.workflow_mode
    ?? artifactQuery.data?.artifact?.mode_metadata?.workflow_mode;
  const specNode = graphQuery.data?.nodes.find((node) => node.artifact_id === selectedSpecId)
    ?? graphQuery.data?.nodes.find((node) => node.artifact_id?.startsWith('SPEC-'));
  const isSpec = artifactType === 'novel_spec' || artifactId.startsWith('SPEC-');
  const isManuscript = artifactType === 'manuscript';
  const isStructuredArtifact = editorProfileQuery.data?.canonical_mode === 'structured';
  const showRuntimeControls = !selectedPacket
    && runtimeControls.length > 0
    && (isSpec || selectedCheckpointId === 'planning' || isPredraftArtifactType(artifactType));
  const specLockStatus = specNode?.lock_status ?? 'unlocked';
  const releaseState = chapterPacketsQuery.data?.release_state ?? graphQuery.data?.release_state;
  const activeArtifactTitle = selectedPacket?.title ?? selectedNode?.title ?? artifactId;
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
  const workspaceTab = workspaceTabOverride ?? derivedWorkspaceTab;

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
    const node = graphQuery.data?.nodes.find((candidate) => String(candidate.metadata?.packet_id ?? '') === packet.packet_id);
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
    if (current?.selected_id === selectedId) return;
    if (specLockStatus === 'locked') {
      specChangeRequestMutation.mutate({
        rationale: `Change ${current?.group ?? controlPath} from ${current?.selected_id ?? 'default'} to ${selectedId} for Archive Siege.`,
        requestedChanges: [{
          field_path: controlPath,
          current_value: current?.selected_id ?? null,
          requested_value: selectedId,
          rationale: summary ?? `${label} selected from the surfaced Archive Siege control layer.`,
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
    onError: (error) => addToast(`Rename failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const specChangeRequestMutation = useMutation({
    mutationFn: ({ rationale, requestedChanges }: { rationale: string; requestedChanges: Array<{ field_path: string; current_value: string | null; requested_value: string; rationale: string }> }) =>
      createSpecChangeRequest({ rationale, requestedChanges }, projectId),
    onSuccess: (result) => addToast(`Blueprint change request ${result.request_id} created`, 'success'),
    onError: (error) => addToast(`Blueprint change request failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const reorderMutation = useMutation({
    mutationFn: (payload: { parentId: string; orderedIds: string[]; sortedMode?: boolean; filteredMode?: boolean }) =>
      reorderBinderNodes(payload.parentId, payload.orderedIds, { ...payload, projectId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      addToast('Binder order persisted', 'success');
    },
    onError: (error) => addToast(`Reorder blocked: ${error instanceof Error ? error.message : 'Unknown error'}`, 'warning'),
  });

  const rowUpdateMutation = useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Record<string, unknown> }) =>
      updatePlanningRow(id, patch, { projectId, specId: selectedSpecId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-grid', projectId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
    },
    onError: (error) => addToast(`Planning update failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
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
    onError: (error) => addToast(`Canonical reorder blocked: ${error instanceof Error ? error.message : 'Unknown error'}`, 'warning'),
  });

  const saveMutation = useMutation({
    mutationFn: async () => {
      let parsed: Record<string, unknown>;
      try {
        parsed = JSON.parse(rawText) as Record<string, unknown>;
      } catch {
        updateArtifactDraft((current) => ({
          ...current,
          jsonError: 'Invalid JSON syntax. Fix syntax errors before saving.',
        }));
        throw new Error('Invalid JSON syntax');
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
      addToast(createRevision ? `Saved as revision ${result.artifact_id}` : 'Document saved', 'success');
      queryClient.invalidateQueries({ queryKey: ['artifact-workstation', artifactId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      queryClient.invalidateQueries({ queryKey: ['planning-grid', projectId] });
      queryClient.invalidateQueries({ queryKey: ['chapter-packets', projectId] });
      updateArtifactDraft((current) => ({
        ...current,
        createRevision: false,
      }));
    },
    onError: (error) => addToast(`Save failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const lockSpecMutation = useMutation({
    mutationFn: () => validateAndLockArtifact(artifactId),
    onSuccess: (result) => {
      updateArtifactDraft((current) => ({
        ...current,
        validationErrors: result.errors ?? [],
      }));
      if (!result.ok) {
        addToast(`Blueprint validation blocked lock with ${result.errors?.length ?? 0} issue(s)`, 'warning');
        return;
      }
      queryClient.invalidateQueries({ queryKey: ['artifact-workstation', artifactId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      addToast('Blueprint checked and locked', 'success');
    },
    onError: (error) => addToast(`Blueprint lock failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const unlockMutation = useMutation({
    mutationFn: () => unlockArtifact(artifactId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['artifact-workstation', artifactId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      addToast('Document unlocked', 'success');
    },
    onError: (error) => addToast(`Unlock failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const checkpointDecisionMutation = useMutation({
    mutationFn: ({ status, note }: { status: 'approved' | 'rejected' | 'pending' | 'defaulted'; note?: string | null }) =>
      updateCheckpointDecision(selectedCheckpointId, { status, note }, projectId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workstation-graph', projectId] });
      queryClient.invalidateQueries({ queryKey: ['workflow-state', projectId] });
      addToast('Review gate updated', 'success');
    },
    onError: (error) => addToast(`Review gate update failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const exportMutation = useMutation({
    mutationFn: (scope: 'artifact' | 'checkpoint' | 'project' | 'release') =>
      exportWorkstationPackage({ scope, artifactId, checkpointId: selectedCheckpointId }, projectId),
    onSuccess: (result) => {
      setLatestExport({ label: result.label, download_url: result.download_url });
      addToast(`${result.label} ready`, 'success');
    },
    onError: (error) => addToast(`Export failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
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
    onError: (error) => addToast(`Control update failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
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
    onError: (error) => addToast(`Chapter save failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const chapterDraftMutation = useMutation({
    mutationFn: () => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return draftChapterPacket(selectedPacket.packet_id, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Chapter drafted from the locked blueprint'),
    onError: (error) => addToast(`Draft failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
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
    onError: (error) => addToast(`Continuity review failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const chapterQaMutation = useMutation({
    mutationFn: () => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return rerunChapterPacketQa(selectedPacket.packet_id, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Editorial check completed'),
    onError: (error) => addToast(`Editorial check failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const chapterRevisionMutation = useMutation({
    mutationFn: (lane: 'developmental' | 'continuity' | 'line') => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      const taskIds = selectedPacket.revision_tasks
        .filter((task) => task.lane === lane && task.status !== 'completed')
        .map((task) => task.task_id);
      return reviseChapterPacket(selectedPacket.packet_id, { lane, taskIds }, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Revision lane applied'),
    onError: (error) => addToast(`Revision failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const chapterRegenerateMutation = useMutation({
    mutationFn: () => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return regenerateChapterPacket(selectedPacket.packet_id, projectId);
    },
    onSuccess: () => handleChapterMutationSuccess('Redraft created a new chapter version'),
    onError: (error) => addToast(`Regeneration failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const chapterApprovalMutation = useMutation({
    mutationFn: (status: 'approved' | 'rejected') => {
      if (!selectedPacket) throw new Error('No chapter packet selected');
      return approveChapterPacket(selectedPacket.packet_id, { status }, projectId);
    },
    onSuccess: (result) => handleChapterMutationSuccess(`Chapter ${result.packet.approval_status}`),
    onError: (error) => addToast(`Approval failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const onTreeMove = (args: { dragIds: string[]; parentId: string | null; index: number }) => {
    if (!args.parentId || !graphQuery.data) return;
    const siblingIds = graphQuery.data.nodes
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

  const renderStageRail = () => (
    <div className="card" style={{ minHeight: 0 }}>
      <div className="flex items-center justify-between mb-2">
        <div>
          <h2 className="page-title" style={{ fontSize: 20 }}>{graphQuery.data?.project_title ?? 'Writing Studio'}</h2>
          <p className="text-xs text-muted">Your writing project</p>
        </div>
        <Badge label={formatWorkflowStatus(workflowQuery.data?.status ?? 'ready')} variant="info" />
      </div>

      <div
        className="card"
        style={{
          padding: 10,
          marginBottom: 12,
          background: 'var(--color-bg-secondary, #f8fafc)',
          border: '1px solid var(--color-border-subtle, #e5e7eb)',
        }}
      >
        <div className="flex items-center gap-2 flex-wrap" style={{ marginBottom: 4 }}>
          <Badge label={`Mode: ${formatWorkflowMode(workflowMode ?? 'hybrid')}`} variant={workflowMode === 'quick_draft' ? 'warning' : 'info'} />
          {modeMetadata?.default_mode && <Badge label="Default mode" variant="success" />}
          {modeMetadata?.stronger_lock_posture && <Badge label="Strong lock posture" variant="warning" />}
        </div>
        <p className="text-xs text-muted">
          {modeMetadata?.mode_note ?? formatWorkflowModeNote(workflowMode, modeMetadata?.default_mode ?? false)}
        </p>
      </div>

      {/* Governance & impact summary for current document */}
      <GovernanceSummary
        freshnessState={artifactGovernance?.freshness_state}
        reconcileState={artifactGovernance?.reconcile_state}
        governingState={artifactGovernance?.governing_state}
        workflowMode={workflowMode}
        compact
      />

      {/* Writer-first: What to do next */}
      <div style={{ padding: '8px 0', borderBottom: '1px solid var(--color-border-subtle, #e5e7eb)', marginBottom: 8 }}>
        <p className="text-sm" style={{ fontWeight: 600, marginBottom: 4 }}>What to do next</p>
        <p className="text-sm text-muted">
          {workflowQuery.data?.next_required_action ?? 'Review the current document and decide whether to steer or accept defaults.'}
        </p>
        {planningValidationState?.blocking_reasons?.slice(0, 2).map((reason) => (
          <p key={reason} className="text-xs text-muted" style={{ marginTop: 4 }}>{reason}</p>
        ))}
      </div>

      {/* Review gate progress */}
      <p className="text-xs text-muted" style={{ fontWeight: 600, marginBottom: 6 }}>Progress</p>
      <div className="flex flex-col gap-2">
        {checkpointStates.map((checkpoint) => (
          <button
            key={checkpoint.checkpoint_id}
            type="button"
            className="btn btn-ghost"
            style={{
              justifyContent: 'space-between',
              border: checkpoint.checkpoint_id === currentCheckpoint?.checkpoint_id ? '1px solid var(--color-border-strong, #4b5563)' : undefined,
            }}
            onClick={() => {
              const target = graphQuery.data?.nodes.find((node) => node.artifact_id === checkpoint.default_artifact_id);
              if (target) selectNode(target);
              setInspectorTab('checkpoint');
            }}
          >
            <span>{checkpoint.label}</span>
            <span className="text-xs text-muted">
              {checkpoint.checkpoint_id === 'planning' && checkpoint.validation_state
                ? checkpoint.validation_state.ready
                  ? `Ready ${checkpoint.validation_state.validated_count}/${checkpoint.validation_state.required_count}`
                  : `Blocked ${checkpoint.validation_state.validated_count}/${checkpoint.validation_state.required_count}`
                : formatReviewStatus(checkpoint.review_status ?? checkpoint.stage_status ?? 'pending')}
            </span>
          </button>
        ))}
      </div>

      {/* Export readiness — only when relevant */}
      {releaseState && (
        <div style={{ marginTop: 12 }}>
          <Badge
            label={releaseState.ready ? `Export ready (${releaseState.approved_count}/${releaseState.total_count})` : `${releaseState.approved_count} of ${releaseState.total_count} chapters approved`}
            variant={releaseState.ready ? 'success' : 'warning'}
          />
        </div>
      )}

      {/* Collapsible system details */}
      <button
        type="button"
        className="btn btn-ghost btn-sm"
        style={{ marginTop: 12, fontSize: 11, justifyContent: 'flex-start', gap: 4 }}
        onClick={() => setShowSystemDetail((prev) => !prev)}
      >
        <span style={{ transform: showSystemDetail ? 'rotate(0)' : 'rotate(-90deg)', transition: 'transform 0.15s', display: 'inline-block' }}>▼</span>
        System details
      </button>
      {showSystemDetail && (
        <div className="flex flex-col gap-1 text-xs text-muted" style={{ marginTop: 6 }}>
          <p>Open document: {activeArtifactTitle}</p>
          <p>Document status: {selectedPacket ? formatQueueState(selectedPacket.queue_state) : artifactQuery.data?.lock?.status === 'locked' ? 'Locked' : 'Editable'}</p>
          <p>Current review gate: {currentCheckpoint?.label ?? 'Review Gate'}</p>
          <p>Next review gate: {nextCheckpoint?.label ?? currentCheckpoint?.label ?? 'Review Gate'}</p>
          <p>Review status: {formatReviewStatus(currentCheckpoint?.review_status ?? 'pending')}</p>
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
    <div className="card" style={{ minHeight: 0 }}>
      <div className="flex items-center justify-between mb-2">
        <div>
          <h2 className="page-title" style={{ fontSize: 18 }}>Story Controls</h2>
          <p className="text-xs text-muted">Blueprint-level story settings</p>
        </div>
        {runtimeCatalog?.selected_framework_id && <Badge label={runtimeCatalog.selected_framework_id} variant="info" />}
      </div>
      <div className="flex gap-2 flex-wrap" style={{ marginBottom: 12 }}>
        {runtimeCatalog?.framework_registry.map((framework) => {
          const isActive = framework.id === runtimeCatalog.selected_framework_id;
          return (
            <button
              key={framework.id}
              className={`btn ${isActive ? 'btn-primary' : 'btn-secondary'} btn-sm`}
              onClick={() => applyRuntimeControlSelection('story_architecture.framework_id', framework.id, framework.label, framework.summary)}
            >
              {framework.label}
            </button>
          );
        })}
      </div>
      {runtimeCatalog?.governance_note && <p className="text-xs text-muted" style={{ marginBottom: 12 }}>{runtimeCatalog.governance_note}</p>}
      <div className="flex flex-col gap-3">
        {controls.map((control) => (
          <button
            key={control.control_path}
            type="button"
            className="btn btn-ghost"
            style={{
              justifyContent: 'flex-start',
              textAlign: 'left',
              padding: 10,
              border: selectedControlPath === control.control_path ? '1px solid var(--color-border-strong, #4b5563)' : undefined,
            }}
            onClick={() => setSelectedControlPathOverride(control.control_path)}
          >
              <div>
                <div className="flex items-center gap-2">
                  <strong>{control.group}</strong>
                  <span className="text-xs text-muted">{control.gating_status ?? 'visible'}</span>
                </div>
                <p className="text-sm" style={{ margin: '4px 0' }}>{control.label}</p>
                <p className="text-xs text-muted">{control.summary}</p>
                <p className="text-xs text-muted">Selected: {control.selected_id}</p>
              </div>
            </button>
          ))}
        </div>
      {runtimeControlDetailQuery.data && (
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
    if (!chapterPacketsQuery.data) return <LoadingSpinner size="sm" message="Loading chapters…" />;
    return (
      <div className="card">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="page-title" style={{ fontSize: 18 }}>Chapters</h2>
            <p className="text-xs text-muted">Write, review, revise, and approve each chapter</p>
          </div>
          {releaseState && (
            <Badge
              label={releaseState.ready ? 'Ready to export' : `${releaseState.approved_count} of ${releaseState.total_count} approved`}
              variant={releaseState.ready ? 'success' : 'warning'}
            />
          )}
        </div>
        <div className="flex flex-col gap-2" style={{ marginTop: 12 }}>
          {chapterPacketsQuery.data.packets.map((packet) => (
            <button
              key={packet.packet_id}
              type="button"
              className="btn btn-ghost"
              style={{
                justifyContent: 'space-between',
                border: selectedPacket?.packet_id === packet.packet_id ? '1px solid var(--color-border-strong, #4b5563)' : undefined,
              }}
              onClick={() => selectPacket(packet)}
            >
              <div style={{ textAlign: 'left' }}>
                <div className="flex items-center gap-2 flex-wrap">
                  <span>{packet.chapter_number}. {packet.title}</span>
                  <Badge label={formatQueueState(packet.queue_state)} variant={statusVariant(packet.queue_state)} />
                  <Badge label={formatApprovalStatus(packet.approval_status)} variant={packet.approval_status === 'approved' ? 'success' : packet.approval_status === 'rejected' ? 'error' : 'warning'} />
                </div>
                <p className="text-xs text-muted" style={{ marginTop: 4 }}>
                  {packet.blocking_reasons[0] ?? 'No blockers — ready for your next action.'}
                </p>
              </div>
            </button>
          ))}
        </div>
      </div>
    );
  };

  const renderChapterConsole = () => {
    if (!selectedPacket) return <EmptyState message="Select a chapter packet to open the governed chapter console." />;
    const pendingProposals = selectedPacket.continuity_proposals.filter((proposal) => proposal.status === 'pending');
    const openLanes = (['developmental', 'continuity', 'line'] as const).filter((lane) =>
      selectedPacket.revision_tasks.some((task) => task.lane === lane && task.status !== 'completed'),
    );
    const governingMatrix = selectedPacket.governing_matrix;
    const predraftRefs = Object.values(governingMatrix?.predraft_refs ?? {});
    const runtimeControlRefs = governingMatrix?.runtime_control_obligations ?? [];
    const editorialPosture = (governingMatrix?.editorial_posture ?? {}) as Record<string, unknown>;
    const traceMetadata = selectedPacket.trace_metadata as Record<string, unknown>;
    const tracePredraftRefs = traceMetadata.predraft_refs as Record<string, string> | undefined;
    const releaseClearance = selectedPacket.release_clearance;
    const renderReferenceLines = (refs: GoverningReference[], emptyLabel: string) => {
      if (refs.length === 0) return <p className="text-xs text-muted">{emptyLabel}</p>;
      return refs.map((ref) => (
        <p key={ref.ref_id} className="text-xs text-muted">{summarizeReference(ref)}</p>
      ));
    };
    const renderObligationLines = (obligations: GoverningObligation[], emptyLabel: string) => {
      if (obligations.length === 0) return <p className="text-xs text-muted">{emptyLabel}</p>;
      return obligations.map((obligation) => (
        <p key={obligation.obligation_id} className="text-xs text-muted">{summarizeObligation(obligation)}</p>
      ));
    };
    return (
      <div className="flex flex-col gap-3">
        <div className="flex items-center gap-2 flex-wrap">
          <Badge label={formatQueueState(selectedPacket.queue_state)} variant={statusVariant(selectedPacket.queue_state)} />
          <Badge label={formatApprovalStatus(selectedPacket.approval_status)} variant={selectedPacket.approval_status === 'approved' ? 'success' : 'warning'} />
          <Badge label={`${selectedPacket.regeneration_budget - selectedPacket.regeneration_used} redrafts remaining`} variant="info" />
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
        <TiptapManuscriptEditor
          content={chapterDraftBuffer}
          disabled={false}
          onChange={(next) => updateChapterDraft((current) => ({ ...current, chapterDraftBuffer: next }))}
        />
        <div className="card" style={{ padding: 12 }}>
          <p><strong>Chapter Brief</strong></p>
          <p className="text-xs text-muted">Locked blueprint version: {governingMatrix?.spec_revision_id ?? selectedPacket.governed_by_spec_revision_id ?? '—'}</p>
          <p className="text-xs text-muted">Story structure framework: {governingMatrix?.framework_id ?? String(traceMetadata.framework_id ?? '—')}</p>
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>Planning references</p>
          {renderReferenceLines(predraftRefs, 'No planning references are attached yet.')}
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>Story structure requirements</p>
          {renderObligationLines(governingMatrix?.structure_obligations ?? [], 'No story structure requirements are recorded.')}
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>Scene requirements</p>
          {renderObligationLines(governingMatrix?.scene_obligations ?? [], 'No scene requirements are recorded.')}
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>Cast requirements</p>
          {renderObligationLines(governingMatrix?.cast_obligations ?? [], 'No cast requirements are recorded.')}
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>Relationship requirements</p>
          {renderObligationLines(governingMatrix?.relationship_obligations ?? [], 'No relationship requirements are recorded.')}
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>World rules</p>
          {renderObligationLines(governingMatrix?.world_rule_obligations ?? [], 'No world rules are recorded.')}
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>Editorial guidance</p>
          <EditorialPostureSummary editorialPosture={editorialPosture} />
        </div>
        <div className="card" style={{ padding: 12 }}>
          <p><strong>Chapter outline snapshot</strong></p>
          <p className="text-sm text-muted">Role: {String(selectedPacket.planning_snapshot.structure_role ?? '—')}</p>
          <p className="text-sm text-muted">POV: {String(selectedPacket.planning_snapshot.pov ?? '—')}</p>
          <p className="text-sm text-muted">Target words: {String(selectedPacket.planning_snapshot.target_words ?? '—')}</p>
          <p className="text-sm text-muted">Summary: {String(selectedPacket.planning_snapshot.summary ?? '—')}</p>
        </div>
        <div className="card" style={{ padding: 12 }}>
          <p><strong>Source trace</strong></p>
          <p className="text-xs text-muted">Story structure framework: {String(traceMetadata.framework_id ?? '—')}</p>
          <p className="text-xs text-muted">Genre profile: {String(traceMetadata.genre_bundle_id ?? '—')}</p>
          <p className="text-xs text-muted">Style preset: {String(traceMetadata.style_preset_id ?? '—')}</p>
          {traceMetadata.draft_execution != null && (
            <p className="text-xs text-muted">
              Drafting trace: {String((traceMetadata.draft_execution as Record<string, unknown>).spec_revision_id ?? '—')} / {String((traceMetadata.draft_execution as Record<string, unknown>).framework_id ?? '—')}
            </p>
          )}
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>Story controls</p>
          {renderReferenceLines(runtimeControlRefs, 'No story-controls record is attached to this chapter yet.')}
          <p className="text-xs text-muted" style={{ marginTop: 10 }}>Linked planning documents</p>
          {tracePredraftRefs
            ? Object.entries(tracePredraftRefs).map(([key, value]) => (
              <p key={key} className="text-xs text-muted">{key}: {value}</p>
            ))
            : <p className="text-xs text-muted">No planning-document trace has been recorded yet.</p>}
        </div>
        <div className="card" style={{ padding: 12 }}>
          <div className="flex items-center justify-between mb-2">
            <p><strong>Continuity updates</strong></p>
            {pendingProposals.length > 0 && <button className="btn btn-secondary btn-sm" onClick={() => continuityMutation.mutate()} disabled={continuityMutation.isPending}>Review continuity updates</button>}
          </div>
          {selectedPacket.continuity_proposals.length === 0 && <p className="text-xs text-muted">No continuity proposals are active for this chapter.</p>}
          {selectedPacket.continuity_proposals.map((proposal) => (
            <div key={proposal.proposal_id} style={{ borderTop: '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: 8 }}>
              <div className="flex items-center gap-2 flex-wrap">
                <Badge label={proposal.status} variant={proposal.status === 'committed' ? 'success' : proposal.status === 'rejected' ? 'error' : 'warning'} />
                <strong>{proposal.label}</strong>
              </div>
              <p className="text-xs text-muted">{proposal.value}</p>
              {proposal.upstream_rationale && <p className="text-xs text-muted">Planning rationale: {proposal.upstream_rationale}</p>}
              {proposal.ledger_effect_preview && <p className="text-xs text-muted">Continuity impact: {proposal.ledger_effect_preview}</p>}
              {proposal.source_refs?.length ? proposal.source_refs.map((ref) => (
                <p key={ref.ref_id} className="text-xs text-muted">{summarizeReference(ref)}</p>
              )) : null}
              {proposal.impacted_refs?.length ? proposal.impacted_refs.map((ref) => (
                <p key={ref.ref_id} className="text-xs text-muted">{summarizeReference(ref)}</p>
              )) : null}
              {proposal.status === 'pending' && (
                <div className="flex gap-2" style={{ marginTop: 6 }}>
                  <button className={`btn ${proposalDecisions[proposal.proposal_id] === 'commit' ? 'btn-primary' : 'btn-secondary'} btn-sm`} onClick={() => updateChapterDraft((current) => ({ ...current, proposalDecisions: { ...current.proposalDecisions, [proposal.proposal_id]: 'commit' } }))}>Commit</button>
                  <button className={`btn ${proposalDecisions[proposal.proposal_id] === 'reject' ? 'btn-primary' : 'btn-secondary'} btn-sm`} onClick={() => updateChapterDraft((current) => ({ ...current, proposalDecisions: { ...current.proposalDecisions, [proposal.proposal_id]: 'reject' } }))}>Reject</button>
                </div>
              )}
              {proposal.validation_notes && <p className="text-xs text-muted">{proposal.validation_notes}</p>}
            </div>
          ))}
        </div>
        <div className="card" style={{ padding: 12 }}>
          <p><strong>Blocking editorial checks</strong></p>
          {selectedPacket.blocking_reasons.length > 0 && (
            <div style={{ marginBottom: 8 }}>
              {selectedPacket.blocking_reasons.map((reason) => (
                <p key={reason} className="text-xs text-muted">{reason}</p>
              ))}
            </div>
          )}
          {selectedPacket.qa_gate_results.map((gate) => (
            <div key={gate.gate_id} style={{ borderTop: '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: 8 }}>
              <div className="flex items-center gap-2 flex-wrap">
                <Badge label={gate.status} variant={statusVariant(gate.status)} />
                <strong>{gate.label}</strong>
              </div>
              <p className="text-xs text-muted">{gate.notes}</p>
              {gate.remediation && <p className="text-xs text-muted">Recommended fix: {gate.remediation}</p>}
              {gate.decision_basis && <p className="text-xs text-muted">Why it matters: {gate.decision_basis}</p>}
              {gate.expected_signals?.length ? <p className="text-xs text-muted">Expected: {gate.expected_signals.join(', ')}</p> : null}
              {gate.observed_signals?.length ? <p className="text-xs text-muted">Observed: {gate.observed_signals.join(', ')}</p> : null}
              {gate.failed_obligations?.length ? <p className="text-xs text-muted">Unmet requirements: {gate.failed_obligations.join(', ')}</p> : null}
              {gate.source_refs?.length ? gate.source_refs.map((ref) => (
                <p key={ref.ref_id} className="text-xs text-muted">{summarizeReference(ref)}</p>
              )) : null}
            </div>
          ))}
        </div>
        <div className="card" style={{ padding: 12 }}>
          <div className="flex items-center justify-between mb-2">
            <p><strong>Revision passes</strong></p>
            <div className="flex gap-2 flex-wrap">
              {openLanes.map((lane) => (
                <button key={lane} className="btn btn-secondary btn-sm" onClick={() => chapterRevisionMutation.mutate(lane)} disabled={chapterRevisionMutation.isPending}>Run {formatRevisionLane(lane)} pass</button>
              ))}
            </div>
          </div>
          {selectedPacket.revision_tasks.length === 0 && <p className="text-xs text-muted">No revision tasks are currently open.</p>}
          {selectedPacket.release_blockers.length > 0 && (
            <div style={{ marginBottom: 8 }}>
              <p className="text-xs text-muted" style={{ fontWeight: 600 }}>Release blockers</p>
              {selectedPacket.release_blockers.map((blocker) => (
                <p key={blocker} className="text-xs text-muted">{blocker}</p>
              ))}
            </div>
          )}
          {selectedPacket.revision_tasks.map((task) => (
            <div key={task.task_id} style={{ borderTop: '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: 8 }}>
              <div className="flex items-center gap-2 flex-wrap">
                <Badge label={formatRevisionLane(task.lane)} variant="info" />
                <Badge label={task.status} variant={task.status === 'completed' ? 'success' : task.status === 'rejected' ? 'error' : 'warning'} />
                <strong>{task.title}</strong>
              </div>
              <p className="text-xs text-muted">{task.description}</p>
              {task.proposed_fix && <p className="text-xs text-muted">Proposed fix: {task.proposed_fix}</p>}
              {task.failed_gate_ids?.length ? <p className="text-xs text-muted">Failed gates: {task.failed_gate_ids.join(', ')}</p> : null}
              {task.closure_requirements?.length ? <p className="text-xs text-muted">Closure requirements: {task.closure_requirements.join(', ')}</p> : null}
              {task.closure_evidence?.length ? <p className="text-xs text-muted">Closure evidence: {task.closure_evidence.join(', ')}</p> : null}
              {task.resolved_obligation_ids?.length ? <p className="text-xs text-muted">Resolved obligations: {task.resolved_obligation_ids.join(', ')}</p> : null}
              {task.source_refs?.length ? task.source_refs.map((ref) => (
                <p key={ref.ref_id} className="text-xs text-muted">{summarizeReference(ref)}</p>
              )) : null}
            </div>
          ))}
        </div>
        <div className="card" style={{ padding: 12 }}>
          <p><strong>Export readiness preview</strong></p>
          <p className="text-xs text-muted">Chapter source record: {releaseClearance?.provenance_complete ? 'complete' : 'blocked'}</p>
          <p className="text-xs text-muted">Continuity: {releaseClearance?.continuity_cleared ? 'cleared' : 'pending'}</p>
          <p className="text-xs text-muted">Editorial check: {releaseClearance?.qa_cleared ? 'cleared' : 'blocked'}</p>
          <p className="text-xs text-muted">Revision closure: {releaseClearance?.revision_cleared ? 'complete' : 'pending'}</p>
          <p className="text-xs text-muted">Project source record: {releaseState?.provenance_complete ? 'complete' : 'blocked'}</p>
          {releaseClearance?.blockers?.map((blocker) => (
            <p key={blocker} className="text-xs text-muted">{blocker}</p>
          ))}
        </div>
        <div className="card" style={{ padding: 12 }}>
          <p><strong>Status history</strong></p>
          {selectedPacket.state_history.map((entry) => (
            <p key={`${entry.state}-${entry.changed_at}`} className="text-xs text-muted">{entry.state}: {entry.note}</p>
          ))}
        </div>
      </div>
    );
  };

  const renderArtifactWorkspace = () => {
    if (selectedPacket && workspaceTab === 'artifact') return renderChapterConsole();
    if (artifactQuery.isLoading) return <LoadingSpinner size="sm" message="Loading document…" />;
    if (!artifactPayload) return <EmptyState message="No open document selected." />;
    if (workspaceTab === 'planning') {
      return (
        <div className="flex flex-col gap-3">
          <div className="card" style={{ padding: 12 }}>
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
              <span>Planning method: {planningQuery.data?.planning_model ?? 'scene_plan'}</span>
              <span>Story structure framework: {planningQuery.data?.framework_id ?? 'save-the-cat'}</span>
              <span>Blueprint version: {planningQuery.data?.governed_by_spec_revision_id ?? '—'}</span>
              <span>Context: Planning Board inside Writing Studio</span>
            </div>
            {planningValidationState?.required_artifact_ids?.length ? (
              <p className="text-xs text-muted" style={{ marginTop: 10 }}>
                Required planning documents: {planningValidationState.required_artifact_ids.join(', ')}
              </p>
            ) : null}
            {planningValidationState?.missing_control_paths?.map((path) => (
              <p key={path} className="text-xs text-muted" style={{ marginTop: 6 }}>
                Missing story control: {path}
              </p>
            ))}
            {planningValidationState?.blocking_reasons?.map((reason) => (
              <p key={reason} className="text-xs text-muted" style={{ marginTop: 6 }}>{reason}</p>
            ))}
          </div>
          <div className="flex items-center justify-between gap-3 flex-wrap">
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
            <Badge label={planningQuery.data?.lock_status ?? 'unlocked'} variant={planningQuery.data?.lock_status === 'locked' ? 'locked' : 'unlocked'} />
          </div>
          {planningQuery.isLoading ? (
            <LoadingSpinner size="sm" message="Loading scene plan…" />
          ) : (
            <>
              {planningQuery.data?.reorder_disabled_reason && <p className="text-xs text-muted">{planningQuery.data.reorder_disabled_reason}</p>}
              {planningQuery.data?.ambiguities?.map((note) => <p key={note} className="text-xs text-muted">{note}</p>)}
              <div className="ag-theme-quartz" style={{ width: '100%', height: 360 }}>
                <AgGridReact<PlanningRow>
                  modules={[ClientSideRowModelModule]}
                  rowData={planningQuery.data?.rows ?? []}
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
            </>
          )}
        </div>
      );
    }
    if (workspaceTab === 'raw') {
      return (
        <>
          <div className="flex items-center justify-between mb-2">
            <label className="text-xs text-muted" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              <input
                type="checkbox"
                checked={createRevision}
                onChange={(e) => updateArtifactDraft((current) => ({ ...current, createRevision: e.target.checked }))}
              />
              Save new version
            </label>
            <button className="btn btn-primary" onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending}>Save document</button>
          </div>
          {jsonError && <p className="text-xs text-danger">{jsonError}</p>}
          {validationErrors.length > 0 && <ValidationCallout errors={validationErrors} isValid={false} />}
          <Editor
            height="320px"
            defaultLanguage="json"
            value={rawText}
            onChange={(value) => {
              updateArtifactDraft((current) => ({
                ...current,
                rawText: value ?? '',
                jsonError: null,
              }));
            }}
            options={{ minimap: { enabled: false }, automaticLayout: true }}
          />
        </>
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
      const manuscriptHtml = typeof parsedPayload.manuscript_html === 'string' ? parsedPayload.manuscript_html : '';
      return (
        <TiptapManuscriptEditor
          content={manuscriptHtml}
          disabled={artifactQuery.data?.lock?.status === 'locked' && !createRevision}
          onChange={(next) => saveStructuredPayload(setPayloadField(parsedPayload, 'manuscript_html', next))}
        />
      );
    }
    return <pre className="code-block" style={{ maxHeight: 360, overflow: 'auto' }}>{JSON.stringify(artifactPayload, null, 2)}</pre>;
  };

  const renderInspector = () => {
    if (inspectorTab === 'history') {
      return <RevisionTimeline revisions={revisionIds} current={artifactQuery.data?.revision?.revision_id ?? artifactId} onSelect={setDiffRevision} />;
    }
    if (inspectorTab === 'lineage') {
      return (
        <div className="text-sm">
          <p><strong>Parent:</strong> {lineageQuery.data?.parent_revision ?? '—'}</p>
          <p><strong>Children:</strong> {(lineageQuery.data?.children ?? []).join(', ') || '—'}</p>
          <p><strong>History:</strong> {(lineageQuery.data?.revision_history ?? []).join(' → ') || '—'}</p>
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
          {!diffQuery.isLoading && diffQuery.data?.diff ? <DiffPanel diff={diffQuery.data.diff} /> : (!diffQuery.isLoading && <p className="text-xs text-muted">Choose a revision to compare.</p>)}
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
              onClick={() => exportMutation.mutate(action.scope)}
              disabled={exportMutation.isPending || action.available === false}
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
              <p className="text-xs text-muted">Blueprint version: {releaseState.governing_spec_revision_id ?? '—'}</p>
              <p className="text-xs text-muted">Source record: {releaseState.provenance_complete ? 'complete' : 'blocked'}</p>
              {releaseState.provenance_blockers?.map((blocker) => (
                <p key={blocker} className="text-xs text-muted">{blocker}</p>
              ))}
              {Object.entries(releaseState.predraft_revision_ids ?? {}).map(([key, value]) => (
                <p key={key} className="text-xs text-muted">{key}: {value ?? 'missing revision'}</p>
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
                        Chapter {chapter.chapter_number}: {chapter.queue_state} | provenance {chapter.provenance_complete ? 'ok' : 'blocked'}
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
    if (selectedPacket) {
      return (
        <div className="flex flex-col gap-3 text-sm">
          <p><strong>{selectedPacket.title}</strong></p>
          <p>Status: {formatQueueState(selectedPacket.queue_state)}</p>
          <p>Approval: {formatApprovalStatus(selectedPacket.approval_status)}</p>
          <p>Source record: {selectedPacket.release_clearance?.provenance_complete ? 'Complete' : 'Incomplete'}</p>
          <p className="text-xs text-muted">{selectedPacket.blocking_reasons.join(' ') || 'No blockers — ready for your next action.'}</p>
          {selectedPacket.release_clearance?.blockers?.map((blocker) => <p key={blocker} className="text-xs text-muted">{blocker}</p>)}
          {selectedPacket.release_blockers.map((blocker) => <p key={blocker} className="text-xs text-muted">{blocker}</p>)}
        </div>
      );
    }
    return (
      <div className="flex flex-col gap-3 text-sm">
        <p><strong>{currentCheckpoint?.label ?? 'Review Gate'}</strong></p>
        <p>{currentCheckpoint?.summary ?? 'Review gate state unavailable.'}</p>
        <p className="text-xs text-muted">{currentCheckpoint?.default_behavior}</p>
        {currentCheckpoint?.required_artifact_ids?.length ? (
          <p className="text-xs text-muted">
            Required documents: {currentCheckpoint.required_artifact_ids.join(', ')}
          </p>
        ) : null}
        {currentCheckpoint?.validation_state && (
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
                {artifactState.artifact_id}: {artifactState.ok ? 'valid' : `blocked (${artifactState.error_count} errors)`}
              </p>
            ))}
            {currentCheckpoint.validation_state.missing_control_paths?.map((path) => (
              <p key={path} className="text-xs text-muted">Missing story control: {path}</p>
            ))}
          </div>
        )}
        {currentCheckpoint?.blocking_reasons?.map((reason) => (
          <p key={reason} className="text-xs text-muted">{reason}</p>
        ))}
        <div className="flex gap-2 flex-wrap">
          <button className="btn btn-secondary btn-sm" onClick={() => checkpointDecisionMutation.mutate({ status: 'approved' })}>Approve</button>
          <button className="btn btn-secondary btn-sm" onClick={() => checkpointDecisionMutation.mutate({ status: 'rejected' })}>Reject</button>
          <button className="btn btn-ghost btn-sm" onClick={() => checkpointDecisionMutation.mutate({ status: 'defaulted' })}>Use suggested default</button>
        </div>
        <p className="text-xs text-muted">{currentCheckpoint?.review_note ?? 'No explicit review note recorded yet.'}</p>

        {/* Dependency / impact visibility for current document */}
        {artifactDependencies.length > 0 && (
          <ImpactSummary dependencies={artifactDependencies} />
        )}
      </div>
    );
  };

  if (graphQuery.isLoading) return <LoadingSpinner message="Loading Writing Studio…" />;
  if (graphQuery.isError) {
    return <EmptyState message="Failed to load Writing Studio binder." action={{ label: 'Retry', onClick: () => graphQuery.refetch() }} />;
  }
  if (!graphQuery.data?.nodes?.length) return <EmptyState message="No project graph nodes available yet." />;

  return (
    <div>
      <div className="page-header" style={{ marginBottom: 12 }}>
        <div>
          <h1 className="page-title">Writing Studio</h1>
          <p className="page-subtitle">Full-control workspace — edit documents, manage governance, and review quality</p>
          {graphQuery.isSuccess && graphQuery.dataUpdatedAt > 0 && (
            <p className="text-xs text-muted" style={{ marginTop: 4 }}>
              Last updated: {new Date(graphQuery.dataUpdatedAt).toLocaleTimeString()}
            </p>
          )}
        </div>
      </div>
    <div style={{ display: 'grid', gridTemplateColumns: '280px minmax(0, 1fr) 320px', gap: 12, minHeight: 'calc(100vh - 140px)' }}>
      <div style={{ display: 'grid', gridTemplateRows: 'auto 1fr', gap: 12, minHeight: 0 }}>
        {renderStageRail()}
        <div className="card" style={{ overflow: 'hidden' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4 }}>
            <h2 className="page-title" style={{ fontSize: 20, margin: 0 }}>Binder</h2>
            <button className="btn btn-ghost btn-sm" onClick={() => navigate('/dashboard')}>← Project Overview</button>
          </div>
          <p className="text-xs text-muted" style={{ marginBottom: 8 }}>All documents and chapters for this project</p>
          <div style={{ height: 620 }}>
            <Tree<BinderNodeData>
              data={treeData}
              idAccessor="id"
              childrenAccessor="children"
              width={260}
              height={620}
              indent={16}
              rowHeight={32}
              onMove={(args) => onTreeMove({ dragIds: args.dragIds as string[], parentId: args.parentId as string | null, index: args.index })}
              onRename={({ id, name }) => renameMutation.mutate({ nodeId: String(id), title: name.trim() || 'Untitled' })}
              onSelect={(nodes) => {
                const first = nodes[0]?.data;
                if (!first) return;
                selectNode(first);
              }}
            >
              {({ node, style, dragHandle }) => (
                <div style={{ ...style, display: 'flex', alignItems: 'center', paddingInline: 8 }} ref={dragHandle} className={`binder-node ${node.isSelected ? 'selected' : ''}`}>
                  <span style={{ marginRight: 6 }}>{artifactIcon(node.data.kind)}</span>
                  <span className="truncate">{node.data.title}</span>
                </div>
              )}
            </Tree>
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateRows: 'auto auto auto 1fr', gap: 12, minHeight: 0 }}>
        <div className="card">
          <div className="flex items-center justify-between gap-3">
            <div>
              <h2 className="page-title" style={{ fontSize: 22 }}>{activeArtifactTitle}</h2>
              <p className="text-sm text-muted">{currentCheckpoint?.label ?? 'Review Gate'} review gate</p>
              {!selectedPacket && <p className="text-xs text-muted">Document ID: {artifactId}</p>}
            </div>
            <div className="flex items-center gap-2">
              <Badge label={artifactQuery.data?.lock?.status ?? 'unlocked'} variant={artifactQuery.data?.lock?.status === 'locked' ? 'locked' : 'unlocked'} />
              <button className="btn btn-ghost" onClick={() => navigate(`/artifacts/${encodeURIComponent(artifactId)}`)}>Document Details</button>
              {selectedNode?.editor_route?.startsWith('/editor/') && !selectedPacket && <button className="btn btn-ghost" onClick={() => navigate(selectedNode.editor_route!)}>Open Full Editor</button>}
            </div>
          </div>
          <div className="flex gap-2 flex-wrap" style={{ marginTop: 12 }}>
            <button className={`btn ${workspaceTab === 'artifact' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setWorkspaceTabOverride('artifact')}>Document</button>
            <button className={`btn ${workspaceTab === 'planning' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setWorkspaceTabOverride('planning')}>Planning Board</button>
            <button className={`btn ${workspaceTab === 'raw' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setWorkspaceTabOverride('raw')}>Advanced (JSON)</button>
            {isSpec && <button className="btn btn-secondary" onClick={() => lockSpecMutation.mutate()} disabled={lockSpecMutation.isPending}>Check &amp; Lock Blueprint</button>}
            {artifactQuery.data?.lock?.status === 'locked' && <button className="btn btn-secondary" onClick={() => unlockMutation.mutate()} disabled={unlockMutation.isPending}>Unlock</button>}
            {!selectedPacket && <button className="btn btn-primary" onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending}>Save</button>}
          </div>
          {graphQuery.data?.ambiguities?.map((note) => <p key={note} className="text-xs text-muted" style={{ marginTop: 8 }}>{note}</p>)}
        </div>

        {renderChapterQueue()}
        {showRuntimeControls && renderRuntimeControls(runtimeControls)}
        <div className="card" style={{ minHeight: 0, overflow: 'auto' }}>{renderArtifactWorkspace()}</div>
      </div>

      <div className="card" style={{ minHeight: 0 }}>
        <div className="flex gap-2 flex-wrap mb-2">
          {(['checkpoint', 'history', 'lineage', 'diff', 'export'] as const).map((tab) => {
            const tabLabel: Record<string, string> = {
              checkpoint: 'Review Gate',
              history: 'Version History',
              lineage: 'Version Tree',
              diff: 'Compare',
              export: 'Export Package',
            };
            return (
              <button key={tab} className={`btn ${inspectorTab === tab ? 'btn-primary' : 'btn-ghost'} btn-sm`} onClick={() => setInspectorTab(tab)}>{tabLabel[tab]}</button>
            );
          })}
        </div>
        {renderInspector()}
      </div>
    </div>
    </div>
  );
}
