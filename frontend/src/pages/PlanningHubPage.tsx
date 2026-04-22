import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  bootstrapChapterPackets,
  composeChapter,
  getArtifacts,
  getChapterComposeRun,
  getChapterPackets,
  getChapterRefreshRun,
  getPlanningStaleQueue,
  getRefreshPreflight,
  getPlanningGrid,
  refreshChapter,
  updateChapterPacketPlanning,
  updatePlanningDocumentNotes,
  updatePlanningRow,
  getBatchRefreshPreflight,
  batchRefreshChapters,
  getProjectBatchRefreshRun,
} from '../api/client';
import { Badge } from '../components/shared/Badge';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';
import { EmptyState } from '../components/shared/EmptyState';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { buildPlanningDocumentItems, type PlanningDocumentItem } from '../config/planningDocuments';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import {
  buildChapterPacketPlanningPayload,
  buildPlanningNotesPayload,
  buildSceneCardPlanningPayload,
  type PlanningDocumentAuthority,
  type ChapterPacketPlanningDraft,
  type PlanningDocumentKind,
  type SceneCardPlanningDraft,
} from '../planning/authority';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useAppStore } from '../store/appStore';
import type {
  ChapterPacket,
  ChapterPacketPlanningSnapshot,
  PlanningStaleQueueChapter,
  RefreshPreflightResponse,
  BatchRefreshPreflightRequest,
  BatchRefreshPreflightResponse,
  BatchRefreshLaunchRequest,
} from '../types/api';
import { describeApiError } from '../utils/apiErrors';
import { formatSpecLockLabel } from '../utils/displayLabels';
import { buildProjectPath } from '../utils/projectRoutes';
import { useGovernedContent } from '../hooks/useGovernedContentContext';
import { coerceStoredRichText, richTextToPlainText } from '../utils/richText';
import { extractPlanningTemplates, type PlanningTemplate } from '../hooks/useGovernedContent';

/**
 * Shows the governed template field structure for a planning document kind.
 * This is the primary visible home for governed planning scaffolds in phase one.
 * Only rendered when governed content is available; collapses silently otherwise.
 */
function PlanningTemplateGuide({
  authority,
  templates,
}: {
  authority: PlanningDocumentAuthority<PlanningDocumentKind>;
  templates: PlanningTemplate[];
}) {
  const templateId = authority.templateAssetId;
  const template = templateId ? templates.find((t) => t.assetId === templateId) : undefined;
  if (!template || template.fieldGroupLabels.length === 0) return null;
  const writableFieldTokens = new Set(
    authority.liveWritableFields.map((field) => field.toLowerCase().replaceAll(/[^a-z0-9]/g, '')),
  );
  const safeGuidanceGroups = template.fieldGroupLabels.filter((label) => {
    const normalized = label.toLowerCase().replaceAll(/[^a-z0-9]/g, '');
    return !writableFieldTokens.has(normalized);
  });
  if (safeGuidanceGroups.length === 0) return null;

  return (
    <div className="planning-template-guide" data-testid={`planning-template-guide-${authority.kind}`}>
      <div className="planning-template-guide-header">
        <span className="planning-template-guide-label">Template structure</span>
      </div>
      <div className="planning-template-guide-fields">
        {safeGuidanceGroups.map((label) => (
          <span key={label} className="planning-template-guide-field">{label}</span>
        ))}
      </div>
      <p className="text-xs text-muted" data-testid={`planning-template-guide-contract-note-${authority.kind}`}>
        Governed template groups are scaffold guidance. Live writes in Planning Studio persist only:
        {' '}
        {authority.liveWritableFields.join(', ')}.
      </p>
    </div>
  );
}

type PlanningGroupKey = 'chapter_packet' | 'scene_card' | 'sequence_notes' | 'planning_notes';

type PlanningDocGroup = {
  key: PlanningGroupKey;
  title: string;
  hint: string;
  items: PlanningDocumentItem[];
};

type OperationBannerState = {
  kind: 'compose' | 'refresh' | 'batch_refresh';
  chapterId: string;
  status: string;
  message: string;
  severity: 'info' | 'warning' | 'error' | 'success';
  runId?: string;
};

const GROUP_ORDER: PlanningGroupKey[] = ['chapter_packet', 'scene_card', 'sequence_notes', 'planning_notes'];

const GROUP_LABELS: Record<PlanningGroupKey, { title: string; hint: string }> = {
  chapter_packet: { title: 'Chapter Packets', hint: 'Operational brief for chapter composition' },
  scene_card: { title: 'Scene Cards', hint: 'Scene intent and beat targets' },
  sequence_notes: { title: 'Sequence Notes', hint: 'Sequence coherence and transition logic' },
  planning_notes: { title: 'Planning Notes', hint: 'Bounded planning support — not a general note sink' },
};

function completionBadge(state: PlanningDocumentItem['completionState']): { label: string; variant: 'neutral' | 'info' | 'success' } {
  if (state === 'complete') return { label: 'Ready for drafting handoff', variant: 'success' };
  if (state === 'in_progress') return { label: 'In progress', variant: 'info' };
  return { label: 'Not started', variant: 'neutral' };
}

function formatStaleQueueChange(change: Record<string, unknown>): { key: string; previous: string; current: string; impact: string } {
  const key = String(change.key ?? change.document_type ?? change.description ?? 'upstream_change');
  const previous = String(change.previous ?? change.from_revision_id ?? 'unknown');
  const current = String(change.current ?? change.to_revision_id ?? 'unknown');
  const impact = String(change.impact ?? 'changed');

  if (key === 'upstream_change' || previous === 'unknown' || current === 'unknown') {
    console.warn('[formatStaleQueueChange] Using fallback values for change:', change);
  }

  return { key, previous, current, impact };
}

function summarizePacketSnapshot(snapshot: ChapterPacketPlanningSnapshot): string[] {
  if (!snapshot) return [];
  const candidates: string[] = [];
  const normalizedSnapshotLines: Array<[label: string, value: unknown]> = [
    ['Chapter brief', snapshot.summary],
    ['Continuity watch', snapshot.continuity_focus],
    ['Revision watch', snapshot.risk_watch],
  ];

  normalizedSnapshotLines.forEach(([label, value]) => {
    const normalized = richTextToPlainText(value);
    if (normalized) candidates.push(`${label}: ${normalized}`);
  });
  return candidates.slice(0, 3);
}

function packetStatusLabel(value: ChapterPacket['queue_state']): string {
  switch (value) {
    case 'planned':
      return 'Planning';
    case 'ready_to_draft':
      return 'Ready to draft';
    case 'drafting':
      return 'Drafting';
    case 'continuity_review':
      return 'Continuity review';
    case 'qa_blocked':
      return 'Blocked';
    case 'revision_required':
      return 'Revision needed';
    case 'approved':
      return 'Approved';
    default:
      return String(value).replaceAll('_', ' ');
  }
}

function packetApprovalLabel(value: ChapterPacket['approval_status']): string {
  switch (value) {
    case 'pending':
      return 'Pending review';
    case 'approved':
      return 'Approved';
    case 'rejected':
      return 'Needs revision';
    default:
      return String(value).replaceAll('_', ' ');
  }
}

function getRowContext(item: PlanningDocumentItem): string {
  if (item.kind === 'chapter_packet') {
    return `Chapter ${item.packet.chapter_number} • Drafting guidance`;
  }
  if (item.kind === 'scene_card') {
    const pov = item.row.pov?.trim();
    const role = item.row.structure_role?.trim();
    if (pov && role) return `${pov} POV • ${role}`;
    if (pov) return `${pov} POV`;
    if (role) return role;
    return `Chapter ${item.row.chapter_number} scene plan`;
  }
  if (item.kind === 'sequence_notes') return 'Story order and pacing notes';
  return 'Project drafting notes';
}

function SceneCardEditorPanel({
  item,
  onSave,
  isSaving,
  planningTemplates,
}: {
  item: Extract<PlanningDocumentItem, { kind: 'scene_card' }>;
  onSave: (draft: SceneCardPlanningDraft) => void;
  isSaving: boolean;
  planningTemplates: PlanningTemplate[];
}) {
  const [draft, setDraft] = useState({
    title: item.row.title ?? '',
    pov: item.row.pov ?? '',
    structure_role: item.row.structure_role ?? '',
    target_words: String(item.row.target_words ?? ''),
    notes: coerceStoredRichText(item.row.notes),
  });

  return (
    <div className="planning-editor-stack">
      <PlanningTemplateGuide authority={item.authority} templates={planningTemplates} />
      <label>
        <div className="planning-editor-label">Scene Label</div>
        <input className="input" value={draft.title} onChange={(event) => setDraft((current) => ({ ...current, title: event.target.value }))} />
      </label>
      <div className="planning-editor-grid-3">
        <label>
          <div className="planning-editor-label">POV</div>
          <input className="input" value={draft.pov} onChange={(event) => setDraft((current) => ({ ...current, pov: event.target.value }))} />
        </label>
        <label>
          <div className="planning-editor-label">Structural Role</div>
          <input className="input" value={draft.structure_role} onChange={(event) => setDraft((current) => ({ ...current, structure_role: event.target.value }))} />
        </label>
        <label>
          <div className="planning-editor-label">Target Words</div>
          <input className="input" type="number" value={draft.target_words} onChange={(event) => setDraft((current) => ({ ...current, target_words: event.target.value }))} />
        </label>
      </div>
      <div className="planning-editor-label">Scene Drafting Notes</div>
      <div className="planning-rich-text-field planning-rich-text-field--scene">
        <TiptapManuscriptEditor
          content={draft.notes}
          ariaLabel="Scene Drafting Notes"
          placeholder="Capture scene intent, beats, and drafting guidance…"
          onChange={(next) => setDraft((current) => ({ ...current, notes: next }))}
        />
      </div>
      <div className="planning-editor-actions">
        <button className="btn btn-primary" onClick={() => onSave(draft)} disabled={isSaving}>
          {isSaving ? 'Saving…' : 'Save Scene Card'}
        </button>
      </div>
    </div>
  );
}

function ChapterPacketEditorPanel({
  item,
  onSave,
  isSaving,
  planningTemplates,
  staleQueueEntry,
  onCompose,
  onRefresh,
  composePending,
  refreshPending,
  manualWarning,
  manualWarningLoading,
  manualWarningError,
  refreshRequiresConfirmation,
  onConfirmRefresh,
  onCancelRefresh,
  operationBanner,
}: {
  item: Extract<PlanningDocumentItem, { kind: 'chapter_packet' }>;
  onSave: (draft: ChapterPacketPlanningDraft) => void;
  isSaving: boolean;
  planningTemplates: PlanningTemplate[];
  staleQueueEntry: PlanningStaleQueueChapter | null;
  onCompose: (chapterId: string, packetId: string) => void;
  onRefresh: (chapterId: string, packetId: string) => void;
  composePending: boolean;
  refreshPending: boolean;
  manualWarning: RefreshPreflightResponse | null;
  manualWarningLoading: boolean;
  manualWarningError: string | null;
  refreshRequiresConfirmation: boolean;
  onConfirmRefresh: () => void;
  onCancelRefresh: () => void;
  operationBanner: OperationBannerState | null;
}) {
  const packetSnapshot = item.planningSnapshot;
  const [draft, setDraft] = useState({
    title: item.packet.title ?? '',
    planning_notes: coerceStoredRichText(packetSnapshot.planning_notes),
  });

  const packetSignals = useMemo(() => {
    const lines = summarizePacketSnapshot(packetSnapshot);
    return [
      `Drafting status: ${packetStatusLabel(item.packet.queue_state)}`,
      `Review status: ${packetApprovalLabel(item.packet.approval_status)}`,
      ...lines,
    ];
  }, [item.packet.approval_status, item.packet.queue_state, packetSnapshot]);

  return (
    <div className="planning-packet-editor">
      <div className="planning-packet-main">
        <div className="planning-packet-heading">
          <h4>Chapter Drafting Guide</h4>
        </div>
        <PlanningTemplateGuide authority={item.authority} templates={planningTemplates} />

        <label>
          <div className="planning-editor-label">Chapter Packet Title</div>
          <input className="input" value={draft.title} onChange={(event) => setDraft((current) => ({ ...current, title: event.target.value }))} />
        </label>

        <div className="planning-editor-label">Chapter Drafting Notes</div>
        <div className="planning-rich-text-field planning-rich-text-field--chapter">
          <TiptapManuscriptEditor
            content={draft.planning_notes}
            ariaLabel="Chapter Drafting Notes"
            placeholder="Capture chapter drafting guidance, constraints, and reminders…"
            onChange={(next) => setDraft((current) => ({ ...current, planning_notes: next }))}
          />
        </div>

        <div className="planning-editor-actions">
          <button className="btn btn-primary" onClick={() => onSave(draft)} disabled={isSaving}>
            {isSaving ? 'Saving chapter packet…' : 'Save Chapter Packet'}
          </button>
        </div>
        <div className="planning-composition-section" style={{ marginTop: '1.5rem', borderTop: '1px solid var(--color-border, #e5e7eb)', paddingTop: '1rem' }} data-testid="planning-composition-initiation">
          <h5 style={{ marginBottom: '0.5rem' }}>Chapter Composition</h5>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            <div>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => onCompose(item.packet.chapter_id, item.packet.packet_id)}
                disabled={composePending}
                data-testid="compose-chapter-btn"
              >
                {composePending ? 'Composing…' : 'Compose Chapter'}
              </button>
              <p className="text-xs text-muted" style={{ marginTop: '0.25rem' }}>
                Compose initiates from Planning Studio and routes the generated chapter draft to Writing Studio.
              </p>
              <p className="text-xs text-muted" style={{ marginTop: '0.25rem' }}>
                Deferred: partial-chapter composition is not available in this release.
              </p>
            </div>
            <div>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => onRefresh(item.packet.chapter_id, item.packet.packet_id)}
                disabled={!staleQueueEntry || refreshPending || manualWarningLoading}
                data-testid="flow-through-btn"
              >
                {refreshPending ? 'Running Flow Through…' : 'Flow Through'}
              </button>
              <p className="text-xs text-muted" style={{ marginTop: '0.25rem' }}>
                Refresh from current downstream-driving planning versions. Planning Studio initiates; prose editing remains in Writing Studio.
              </p>
              <p className="text-xs text-muted" style={{ marginTop: '0.25rem' }}>
                Deferred: Flow Through currently replaces/regenerates the full chapter and does not migrate manual edits automatically.
              </p>
            </div>
            {!staleQueueEntry ? (
              <p className="text-xs text-muted" data-testid={`flow-through-not-available-${item.packet.chapter_id}`}>
                Flow Through is available when this chapter appears in the stale queue (impacted, stale, or conflicting).
              </p>
            ) : null}
            {manualWarningLoading ? (
              <p className="text-xs text-muted" data-testid={`refresh-preflight-loading-${item.packet.chapter_id}`}>Checking manual edit risk…</p>
            ) : null}
            {manualWarningError ? (
              <p className="text-xs text-danger" data-testid={`refresh-preflight-error-${item.packet.chapter_id}`}>{manualWarningError}</p>
            ) : null}
            {manualWarning?.requires_manual_edit_loss_warning ? (
              <div className="alert alert-warning" role="alert" data-testid={`refresh-preflight-warning-${item.packet.chapter_id}`}>
                <strong>Manual edit warning:</strong>
                {' '}
                Flow Through may replace manual edits layered onto AI text in this chapter.
                {' '}
                {manualWarning.manual_added_words ? `${manualWarning.manual_added_words} changed/added words detected.` : ''}
              </div>
            ) : null}
            {refreshRequiresConfirmation ? (
              <div style={{ display: 'flex', gap: 8 }} data-testid={`refresh-preflight-confirm-${item.packet.chapter_id}`}>
                <button type="button" className="btn btn-warning btn-sm" onClick={onConfirmRefresh} disabled={refreshPending}>
                  {refreshPending ? 'Running Flow Through…' : 'Proceed with Flow Through'}
                </button>
                <button type="button" className="btn btn-secondary btn-sm" onClick={onCancelRefresh} disabled={refreshPending}>
                  Cancel
                </button>
              </div>
            ) : null}
            {staleQueueEntry ? (
              <div className="card" data-testid={`chapter-stale-summary-${staleQueueEntry.chapter_id}`}>
                <div className="card-body" style={{ padding: 12 }}>
                  <strong>
                    Chapter state:
                    {' '}
                    {staleQueueEntry.state}
                  </strong>
                  <div className="text-xs text-muted">Active source: {staleQueueEntry.active_version_source}</div>
                  <ul style={{ marginTop: 8, paddingLeft: 18 }}>
                    {staleQueueEntry.changes.map((change, index) => {
                      const formatted = formatStaleQueueChange(change);
                      return (
                        <li key={`${formatted.key}-${formatted.current}-${index}`}>
                          {formatted.key}
                          {' '}
                          ({formatted.impact}): {formatted.previous} → {formatted.current}
                        </li>
                      );
                    })}
                  </ul>
                </div>
              </div>
            ) : null}
            {operationBanner ? (
              <div
                className={`alert ${operationBanner.severity === 'error' ? 'alert-danger' : operationBanner.severity === 'warning' ? 'alert-warning' : operationBanner.severity === 'success' ? 'alert-success' : 'alert-info'}`}
                role="status"
                data-testid={`planning-operation-banner-${operationBanner.kind}-${item.packet.chapter_id}`}
              >
                <strong>{operationBanner.kind === 'refresh' ? 'Flow Through' : 'Compose Chapter'}:</strong>
                {' '}
                {operationBanner.message}
              </div>
            ) : null}
          </div>
        </div>
      </div>

      <aside className="planning-packet-sidebar" aria-label="Chapter Packet context">
        <h5>Chapter context</h5>
        <ul>
          {packetSignals.map((signal, index) => (
            <li key={`${signal}-${index}`}>{signal}</li>
          ))}
        </ul>
      </aside>
    </div>
  );
}

function NotesEditorPanel({
  item,
  label,
  helper,
  saveLabel,
  onSave,
  isSaving,
  planningTemplates,
}: {
  item: Extract<PlanningDocumentItem, { kind: 'sequence_notes' | 'planning_notes' }>;
  label: string;
  helper: string;
  saveLabel: string;
  onSave: (draft: string) => void;
  isSaving: boolean;
  planningTemplates: PlanningTemplate[];
}) {
  const [draft, setDraft] = useState(item.notes ?? '');

  return (
    <div className="planning-notes-editor">
      <div className="planning-notes-intro">
        <h4>{label}</h4>
        <p className="text-sm text-muted">{helper}</p>
        <p className="text-xs text-muted" data-testid={`planning-notes-posture-${item.kind}`}>
          {item.authority.semanticPosture}
          {' '}
          {item.authority.liveWritableSurfaceSummary}
        </p>
      </div>
      <PlanningTemplateGuide authority={item.authority} templates={planningTemplates} />
      <label className="planning-notes-field">
        <div className="planning-editor-label">{label}</div>
        <textarea className="input planning-notes-textarea" rows={12} value={draft} onChange={(event) => setDraft(event.target.value)} />
      </label>
      <div className="planning-editor-actions">
        <button className="btn btn-primary" onClick={() => onSave(draft)} disabled={isSaving}>
          {isSaving ? 'Saving…' : saveLabel}
        </button>
      </div>
    </div>
  );
}

export function PlanningHubPage() {
  const navigate = useNavigate();
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();
  const addToast = useAppStore((state) => state.addToast);
  const queryClient = useQueryClient();
  const { isSpecLocked } = useProjectHandoffState(currentProjectId);

  // Governed content: planning templates provide structural scaffolding guidance
  // for each planning document type.  This is the authoritative governed source
  // for planning scaffold metadata in phase one.
  const { bundles: governedBundles } = useGovernedContent();
  const planningTemplates = useMemo(
    () => extractPlanningTemplates(governedBundles.planning_studio),
    [governedBundles.planning_studio],
  );

  const artifactsQuery = useQuery({
    queryKey: ['planning-studio-artifacts', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const planningQuery = useQuery({
    queryKey: ['planning-studio-grid', currentProjectId],
    queryFn: () => getPlanningGrid({ projectId: currentProjectId ?? '' }),
    enabled: hasProject,
  });

  const packetsQuery = useQuery({
    queryKey: ['planning-studio-packets', currentProjectId],
    queryFn: () => getChapterPackets({ projectId: currentProjectId ?? '' }),
    enabled: hasProject,
  });
  const staleQueueQuery = useQuery({
    queryKey: ['planning-studio-stale-queue', currentProjectId],
    queryFn: () => getPlanningStaleQueue(currentProjectId ?? ''),
    enabled: hasProject,
  });

  const projectBatchRefreshRunQuery = useQuery({
    queryKey: ['planning-studio-project-batch-refresh-run', currentProjectId],
    queryFn: () => getProjectBatchRefreshRun(currentProjectId ?? ''),
    enabled: hasProject,
  });

  const specExists = (artifactsQuery.data?.artifacts ?? []).some((artifact) => artifact.type === 'novel_spec');
  const planningDocuments = useMemo(
    () => buildPlanningDocumentItems(planningQuery.data, packetsQuery.data?.packets ?? []),
    [planningQuery.data, packetsQuery.data?.packets],
  );

  const [selectedDocumentId, setSelectedDocumentId] = useState<string | null>(null);
  const [activeGroup, setActiveGroup] = useState<PlanningGroupKey | 'all'>('all');
  const [selectedManualWarningChapter, setSelectedManualWarningChapter] = useState<string | null>(null);
  const [refreshConfirmationTarget, setRefreshConfirmationTarget] = useState<{ chapterId: string; packetId: string } | null>(null);
  const [operationBanner, setOperationBanner] = useState<OperationBannerState | null>(null);

  // Batch refresh state
  const [selectedBatchChapterIds, setSelectedBatchChapterIds] = useState<Set<string>>(new Set());
  const [batchPreflight, setBatchPreflight] = useState<BatchRefreshPreflightResponse | null>(null);
  const [showBatchPreflight, setShowBatchPreflight] = useState(false);
  const [batchPreflightLoading, setBatchPreflightLoading] = useState(false);
  const [batchPreflightError, setBatchPreflightError] = useState<string | null>(null);

  const groupedDocuments = useMemo<PlanningDocGroup[]>(() => {
    const grouped = new Map<PlanningGroupKey, PlanningDocumentItem[]>();
    planningDocuments.forEach((item) => {
      const key = item.kind;
      const existing = grouped.get(key as PlanningGroupKey) ?? [];
      grouped.set(key as PlanningGroupKey, [...existing, item]);
    });

    return GROUP_ORDER.map((key) => ({
      key,
      title: GROUP_LABELS[key].title,
      hint: GROUP_LABELS[key].hint,
      items: grouped.get(key) ?? [],
    })).filter((group) => group.items.length > 0);
  }, [planningDocuments]);

  const visibleDocumentIds = useMemo(() => {
    if (activeGroup === 'all') return new Set(planningDocuments.map((item) => item.identity.uiSelectionId));
    const group = groupedDocuments.find((entry) => entry.key === activeGroup);
    return new Set((group?.items ?? []).map((item) => item.identity.uiSelectionId));
  }, [activeGroup, groupedDocuments, planningDocuments]);

  const activeDocumentId = selectedDocumentId && visibleDocumentIds.has(selectedDocumentId)
    ? selectedDocumentId
    : planningDocuments.find((item) => visibleDocumentIds.has(item.identity.uiSelectionId))?.identity.uiSelectionId ?? null;
  const selectedDocument = planningDocuments.find((item) => item.identity.uiSelectionId === activeDocumentId) ?? null;
  const selectedPacketChapterId = selectedDocument?.kind === 'chapter_packet' ? selectedDocument.packet.chapter_id : null;
  const selectedStaleQueueEntry = useMemo(
    () => (selectedPacketChapterId
      ? (staleQueueQuery.data?.chapters ?? []).find((chapter) => chapter.chapter_id === selectedPacketChapterId) ?? null
      : null),
    [selectedPacketChapterId, staleQueueQuery.data?.chapters],
  );
  const notesOnlyStudio = planningDocuments.length > 0
    && planningDocuments.every((item) => item.kind === 'sequence_notes' || item.kind === 'planning_notes');
  const shouldShowGroupFilters = !notesOnlyStudio && groupedDocuments.length > 1;

  const bootstrapMutation = useMutation({
    mutationFn: () => bootstrapChapterPackets(currentProjectId ?? ''),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
      addToast('Planning Documents initialized in Planning Studio.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  const sceneMutation = useMutation({
    mutationFn: ({ row, draft }: { row: Extract<PlanningDocumentItem, { kind: 'scene_card' }>; draft: SceneCardPlanningDraft }) => updatePlanningRow(
      row.identity.targetId,
      buildSceneCardPlanningPayload(draft),
      { projectId: currentProjectId ?? '' },
    ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-grid', currentProjectId] });
      addToast('Scene Card saved.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  const packetMutation = useMutation({
    mutationFn: ({ packet, draft }: { packet: Extract<PlanningDocumentItem, { kind: 'chapter_packet' }>; draft: ChapterPacketPlanningDraft }) => updateChapterPacketPlanning(
      packet.identity.targetId,
      buildChapterPacketPlanningPayload(draft),
      currentProjectId ?? '',
    ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
      addToast('Chapter Packet saved in Planning Studio.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });
  const composeMutation = useMutation({
    mutationFn: ({ chapterId, packetId }: { chapterId: string; packetId: string }) => composeChapter(currentProjectId ?? '', {
      chapter_id: chapterId,
      packet_id: packetId,
    }),
    onSuccess: (response) => {
      setOperationBanner(null);
      if (response.status === 'succeeded' && response.writing_studio_path) {
        addToast('Compose run started. Opening Writing Studio…', 'success');
        navigate(buildProjectPath(response.writing_studio_path, currentProjectId));
        return;
      }
      addToast(`Compose run reported ${response.status}. Recovering run truth…`, 'warning');
    },
    onError: () => {
      addToast('Compose initiation did not return a clean result. Recovering run truth…', 'warning');
    },
  });

  const refreshMutation = useMutation({
    mutationFn: ({ chapterId, packetId }: { chapterId: string; packetId: string }) => refreshChapter(currentProjectId ?? '', {
      chapter_id: chapterId,
      packet_id: packetId,
    }),
    onSuccess: (response) => {
      setRefreshConfirmationTarget(null);
      setOperationBanner(null);
      queryClient.invalidateQueries({ queryKey: ['planning-studio-stale-queue', currentProjectId] });
      queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
      if (response.status === 'succeeded' && response.writing_studio_path) {
        addToast('Flow Through run completed. Opening Writing Studio…', 'success');
        navigate(buildProjectPath(response.writing_studio_path, currentProjectId));
        return;
      }
      addToast(`Flow Through run reported ${response.status}. Recovering durable run truth…`, 'warning');
    },
    onError: () => {
      addToast('Flow Through initiation did not return a clean result. Recovering durable run truth…', 'warning');
    },
  });

  const preflightQuery = useQuery({
    queryKey: ['planning-studio-refresh-preflight', currentProjectId, selectedManualWarningChapter],
    queryFn: () => getRefreshPreflight(selectedManualWarningChapter ?? '', currentProjectId ?? ''),
    enabled: hasProject && Boolean(selectedManualWarningChapter),
  });

  const runRefreshWithPreflight = async (
    chapterId: string,
    packetId: string,
    options?: { skipManualWarningGate?: boolean },
  ) => {
    setSelectedManualWarningChapter(chapterId);
    const preflight = await queryClient.fetchQuery({
      queryKey: ['planning-studio-refresh-preflight', currentProjectId, chapterId],
      queryFn: () => getRefreshPreflight(chapterId, currentProjectId ?? ''),
    });
    if (preflight.requires_manual_edit_loss_warning && !options?.skipManualWarningGate) {
      setRefreshConfirmationTarget({ chapterId, packetId });
      return;
    }
    setRefreshConfirmationTarget(null);
    try {
      const response = await refreshMutation.mutateAsync({ chapterId, packetId });
      const cleanSuccess = response.status === 'succeeded' && Boolean(response.writing_studio_path);
      if (!cleanSuccess) {
        const recovered = await resolveRecoveredRefreshRun(chapterId);
        if (!recovered) {
          setOperationBanner({
            kind: 'refresh',
            chapterId,
            status: response.status,
            message: `Refresh run reported ${response.status}${response.error ? `: ${response.error}` : '.'}`,
            severity: 'error',
          });
          addToast(`Flow Through failed with no recoverable run state${response.error ? `: ${response.error}` : '.'}`, 'error');
        }
      }
    } catch (error) {
      const recovered = await resolveRecoveredRefreshRun(chapterId);
      if (!recovered) {
        const message = describeApiError(error as Error, 'Flow Through failed and no durable refresh run was found.');
        setOperationBanner({
          kind: 'refresh',
          chapterId,
          status: 'initiation_error',
          message,
          severity: 'error',
        });
        addToast(message, 'error');
      }
    }
  };

  const runComposeWithRecovery = async (chapterId: string, packetId: string) => {
    try {
      const response = await composeMutation.mutateAsync({ chapterId, packetId });
      const cleanSuccess = response.status === 'succeeded' && Boolean(response.writing_studio_path);
      if (!cleanSuccess) {
        const recovered = await resolveRecoveredComposeRun(chapterId);
        if (!recovered) {
          setOperationBanner({
            kind: 'compose',
            chapterId,
            status: response.status,
            message: `Compose run reported ${response.status}${response.error ? `: ${response.error}` : '.'}`,
            severity: 'error',
          });
          addToast(`Compose failed with no recoverable run state${response.error ? `: ${response.error}` : '.'}`, 'error');
        }
      }
    } catch (error) {
      const recovered = await resolveRecoveredComposeRun(chapterId);
      if (!recovered) {
        const message = describeApiError(error as Error, 'Compose failed and no durable compose run was found.');
        setOperationBanner({
          kind: 'compose',
          chapterId,
          status: 'initiation_error',
          message,
          severity: 'error',
        });
        addToast(message, 'error');
      }
    }
  };

  const resolveRecoveredRefreshRun = async (chapterId: string): Promise<boolean> => {
    try {
      const recovered = await getChapterRefreshRun(chapterId, currentProjectId ?? '');
      const statusMessage = recovered.status === 'committed_pending_finalization'
        ? 'Refresh committed but finalization is still in progress.'
        : recovered.status === 'running'
          ? 'Refresh run is still running.'
          : recovered.status === 'failed'
            ? `Refresh run failed${recovered.error ? `: ${recovered.error}` : '.'}`
            : recovered.status === 'cancelled'
              ? 'Refresh run was cancelled.'
              : `Refresh run status: ${recovered.status}.`;
      setOperationBanner({
        kind: 'refresh',
        chapterId,
        status: recovered.status,
        message: statusMessage,
        severity: recovered.status === 'succeeded' || recovered.status === 'committed_pending_finalization' ? 'success' : recovered.status === 'failed' || recovered.status === 'cancelled' ? 'error' : 'info',
      });
      if (recovered.writing_studio_path) {
        const toastLevel = recovered.status === 'committed_pending_finalization' ? 'warning' : 'success';
        addToast(
          recovered.status === 'committed_pending_finalization'
            ? 'Flow Through committed a new version; finalization is still pending. Opening Writing Studio…'
            : 'Recovered Flow Through run truth. Opening Writing Studio…',
          toastLevel,
        );
        navigate(buildProjectPath(recovered.writing_studio_path, currentProjectId));
      }
      return true;
    } catch {
      return false;
    }
  };

  const resolveRecoveredComposeRun = async (chapterId: string): Promise<boolean> => {
    try {
      const recovered = await getChapterComposeRun(chapterId, currentProjectId ?? '');
      const statusMessage = recovered.status === 'running'
        ? 'Compose run is still running.'
        : recovered.status === 'failed'
          ? `Compose run failed${recovered.error ? `: ${recovered.error}` : '.'}`
          : recovered.status === 'cancelled'
            ? 'Compose run was cancelled.'
            : `Compose run status: ${recovered.status}.`;
      setOperationBanner({
        kind: 'compose',
        chapterId,
        status: recovered.status,
        message: statusMessage,
        severity: recovered.status === 'failed' ? 'error' : recovered.status === 'succeeded' ? 'success' : 'info',
      });
      if (recovered.writing_studio_path) {
        addToast('Recovered compose run truth. Opening Writing Studio…', 'success');
        navigate(buildProjectPath(recovered.writing_studio_path, currentProjectId));
      }
      return true;
    } catch {
      return false;
    }
  };

  const notesMutation = useMutation({
    mutationFn: ({ item, notes }: { item: Extract<PlanningDocumentItem, { kind: 'sequence_notes' | 'planning_notes' }>; notes: string }) => updatePlanningDocumentNotes(
      item.kind,
      buildPlanningNotesPayload({ notes }),
      { projectId: currentProjectId ?? '' },
    ),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-grid', currentProjectId] });
      addToast(variables.item.kind === 'sequence_notes' ? 'Sequence Notes saved.' : 'Planning Notes saved.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  const batchRefreshMutation = useMutation({
    mutationFn: (request: BatchRefreshLaunchRequest) => batchRefreshChapters(request, currentProjectId ?? ''),
    onSuccess: (response) => {
      setBatchPreflight(null);
      setShowBatchPreflight(false);
      setSelectedBatchChapterIds(new Set());
      queryClient.invalidateQueries({ queryKey: ['planning-studio-stale-queue', currentProjectId] });
      queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
      queryClient.invalidateQueries({ queryKey: ['planning-studio-project-batch-refresh-run', currentProjectId] });

      if (response.status === 'succeeded' || response.status === 'partially_succeeded') {
        if (response.writing_studio_path) {
          addToast(`Batch Flow Through ${response.status === 'succeeded' ? 'completed' : 'partially succeeded'}. Opening Writing Studio…`, 'success');
          navigate(buildProjectPath(response.writing_studio_path, currentProjectId));
          return;
        }
        addToast(`Batch Flow Through ${response.status === 'succeeded' ? 'completed' : 'partially succeeded'}.`, 'success');
      } else if (response.status === 'failed') {
        setOperationBanner({
          kind: 'batch_refresh',
          chapterId: '',
          status: response.status,
          message: 'Batch Flow Through failed. Some chapters may have failed.',
          severity: 'error',
          runId: response.run_id,
        });
        addToast('Batch Flow Through failed. Check individual chapter status.', 'error');
      } else {
        addToast(`Batch Flow Through status: ${response.status}.`, 'info');
      }
    },
    onError: (error: Error) => {
      setBatchPreflight(null);
      setShowBatchPreflight(false);
      addToast(describeApiError(error, 'Batch Flow Through initiation failed.'), 'error');
    },
  });

  const handleBatchPreflight = async () => {
    if (selectedBatchChapterIds.size === 0) return;

    setBatchPreflightLoading(true);
    setBatchPreflightError(null);

    try {
      const request: BatchRefreshPreflightRequest = {
        chapter_ids: Array.from(selectedBatchChapterIds),
      };
      const response = await getBatchRefreshPreflight(request, currentProjectId ?? '');
      setBatchPreflight(response);
      setShowBatchPreflight(true);
    } catch (error) {
      setBatchPreflightError(describeApiError(error as Error, 'Batch preflight failed.'));
      addToast(describeApiError(error as Error, 'Batch preflight failed.'), 'error');
    } finally {
      setBatchPreflightLoading(false);
    }
  };

  const handleBatchRefreshLaunch = () => {
    if (!batchPreflight || selectedBatchChapterIds.size === 0) return;

    const request: BatchRefreshLaunchRequest = {
      chapter_ids: Array.from(selectedBatchChapterIds),
      note: null,
    };
    batchRefreshMutation.mutate(request);
  };

  const toggleBatchSelection = (chapterId: string) => {
    setSelectedBatchChapterIds((prev) => {
      const next = new Set(prev);
      if (next.has(chapterId)) {
        next.delete(chapterId);
      } else {
        next.add(chapterId);
      }
      return next;
    });
  };

  const isChapterEligibleForBatch = (chapter: PlanningStaleQueueChapter) => {
    // Only AI-composed or AI-refreshed chapters are eligible for batch refresh
    return chapter.active_version_source === 'ai_composition' || chapter.active_version_source === 'ai_refresh';
  };

  if (resolution === 'resolving' || planningQuery.isLoading || packetsQuery.isLoading || staleQueueQuery.isLoading) {
    return <LoadingSpinner message="Loading Planning Studio…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Planning Studio"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (planningQuery.isError) {
    return (
      <EmptyState
        variant="error"
        title="Planning Studio unavailable"
        message="Planning documents could not be loaded for this project."
        action={{ label: 'Retry', onClick: () => planningQuery.refetch() }}
      />
    );
  }

  return (
    <div className="planning-workspace-page" data-testid="planning-studio-page">
      <div className="page-header planning-workspace-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Planning Studio</h1>
            <Badge
              label={`Blueprint ${formatSpecLockLabel(isSpecLocked).toLowerCase()}`}
              variant={isSpecLocked ? 'success' : 'warning'}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-xs text-muted" style={{ marginTop: 6 }}>
            Planning Studio initiates Compose Chapter and Flow Through. Chapter prose remains owned and edited in Writing Studio.
          </p>
        </div>
      </div>

      {projectBatchRefreshRunQuery.data && operationBanner?.kind === 'batch_refresh' && (
        <div
          className={`alert ${operationBanner.severity === 'error' ? 'alert-danger' : operationBanner.severity === 'warning' ? 'alert-warning' : operationBanner.severity === 'success' ? 'alert-success' : 'alert-info'}`}
          role="status"
          style={{ marginBottom: 16 }}
          data-testid="planning-operation-banner-batch-refresh"
        >
          <strong>Batch Flow Through:</strong>
          {' '}
          {operationBanner.message}
          {projectBatchRefreshRunQuery.data.status === 'partially_succeeded' && (
            <div style={{ marginTop: 8 }}>
              <p className="text-sm">
                Succeeded: {projectBatchRefreshRunQuery.data.succeeded_count} / {projectBatchRefreshRunQuery.data.target_count} chapters
              </p>
              {projectBatchRefreshRunQuery.data.targets && (
                <div style={{ marginTop: 4 }}>
                  <p className="text-xs text-muted">Failed chapters:</p>
                  <ul style={{ paddingLeft: 18, marginTop: 4 }}>
                    {projectBatchRefreshRunQuery.data.targets
                      .filter((t) => t.status === 'failed')
                      .map((target) => (
                        <li key={target.target_id}>
                          Chapter {target.chapter_id}: {target.error || 'Failed'}
                        </li>
                      ))}
                  </ul>
                </div>
              )}
            </div>
          )}
          {projectBatchRefreshRunQuery.data.targets && projectBatchRefreshRunQuery.data.targets.length > 0 && (
            <div style={{ marginTop: 8 }}>
              {(() => {
                const firstSuccessfulTarget = projectBatchRefreshRunQuery.data.targets.find((t) => t.status === 'succeeded');
                if (firstSuccessfulTarget?.writing_studio_path) {
                  return (
                    <button
                      type="button"
                      className="btn btn-secondary btn-sm"
                      onClick={() => navigate(buildProjectPath(firstSuccessfulTarget.writing_studio_path!, currentProjectId))}
                    >
                      Open in Writing Studio
                    </button>
                  );
                }
                return null;
              })()}
            </div>
          )}
        </div>
      )}

      <div className="card" data-testid="planning-stale-queue-card">
        <div className="card-header">
          <h3 className="card-title">Stale Chapters Queue</h3>
          <span className="text-xs text-muted">{staleQueueQuery.data?.count ?? 0} chapters</span>
        </div>
        {selectedBatchChapterIds.size > 0 && (
          <div className="card-body" style={{ padding: '8px 16px', borderBottom: '1px solid var(--color-border, #e5e7eb)' }}>
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-xs text-muted" data-testid="planning-batch-refresh-selection-summary">
                {selectedBatchChapterIds.size} chapter{selectedBatchChapterIds.size !== 1 ? 's' : ''} selected
              </span>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={handleBatchPreflight}
                disabled={batchPreflightLoading}
                data-testid="planning-batch-refresh-preflight"
              >
                {batchPreflightLoading ? 'Checking…' : 'Batch Flow Through'}
              </button>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => setSelectedBatchChapterIds(new Set())}
              >
                Clear selection
              </button>
            </div>
          </div>
        )}
        <div className="card-body">
          {staleQueueQuery.isError ? (
            <EmptyState
              variant="error"
              title="Stale queue unavailable"
              message="Could not load stale chapter status from Planning Studio contracts."
              action={{ label: 'Retry', onClick: () => staleQueueQuery.refetch() }}
            />
          ) : (staleQueueQuery.data?.chapters ?? []).length === 0 ? (
            <p className="text-sm text-muted" data-testid="planning-stale-queue-empty">
              No impacted, stale, or conflicting AI-composed or AI-refreshed chapters.
            </p>
          ) : (
            <div style={{ display: 'grid', gap: 8 }}>
              {(staleQueueQuery.data?.chapters ?? []).map((chapter) => (
                <div key={chapter.chapter_id} className="card" data-testid={`stale-queue-item-${chapter.chapter_id}`}>
                  <div className="card-body" style={{ padding: 12 }}>
                    <div className="flex items-center gap-2 flex-wrap">
                      {isChapterEligibleForBatch(chapter) && (
                        <input
                          type="checkbox"
                          checked={selectedBatchChapterIds.has(chapter.chapter_id)}
                          onChange={() => toggleBatchSelection(chapter.chapter_id)}
                          style={{ cursor: 'pointer' }}
                          data-testid={`stale-queue-checkbox-${chapter.chapter_id}`}
                        />
                      )}
                      <strong>Chapter {chapter.chapter_number}: {chapter.title}</strong>
                      <Badge label={chapter.state} variant={chapter.state === 'conflicting' ? 'error' : chapter.state === 'stale' ? 'warning' : 'info'} />
                      <span className="text-xs text-muted">Source: {chapter.active_version_source}</span>
                      {!isChapterEligibleForBatch(chapter) && (
                        <span className="text-xs text-muted" style={{ marginLeft: 8 }}>
                          (Manual-only chapters not eligible for batch refresh)
                        </span>
                      )}
                    </div>
                    <ul style={{ paddingLeft: 18, marginTop: 8 }}>
                      {chapter.changes.map((change, index) => {
                        const formatted = formatStaleQueueChange(change);
                        return (
                          <li key={`${chapter.chapter_id}-${formatted.key}-${index}`}>
                            {formatted.key}: {formatted.previous} → {formatted.current} ({formatted.impact})
                          </li>
                        );
                      })}
                    </ul>
                    <div style={{ marginTop: 8, display: 'flex', gap: 8 }}>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => {
                          const packetDoc = planningDocuments.find(
                            (entry) => entry.kind === 'chapter_packet' && entry.packet.packet_id === chapter.packet_id,
                          );
                          if (packetDoc) setSelectedDocumentId(packetDoc.identity.uiSelectionId);
                          setSelectedManualWarningChapter(chapter.chapter_id);
                        }}
                        disabled={refreshMutation.isPending || composeMutation.isPending}
                      >
                        Review & Flow Through
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {showBatchPreflight && batchPreflight && (
        <div className="card" style={{ marginTop: 16 }} data-testid="planning-batch-refresh-preflight-modal">
          <div className="card-header">
            <h3 className="card-title">Batch Flow Through Preflight</h3>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => {
                setShowBatchPreflight(false);
                setBatchPreflight(null);
              }}
            >
              Close
            </button>
          </div>
          <div className="card-body">
            {batchPreflightError && (
              <div className="alert alert-danger" role="alert" style={{ marginBottom: 12 }}>
                {batchPreflightError}
              </div>
            )}
            <div style={{ marginBottom: 12 }}>
              <p className="text-sm">
                <strong>Requested:</strong> {batchPreflight.requested_count} chapters
              </p>
              <p className="text-sm">
                <strong>Eligible:</strong> {batchPreflight.eligible_count} chapters
              </p>
              <p className="text-sm">
                <strong>Ineligible:</strong> {batchPreflight.ineligible_count} chapters
              </p>
            </div>
            {batchPreflight.requires_confirmation && (
              <div className="alert alert-warning" role="alert" style={{ marginBottom: 12 }}>
                <strong>Confirmation required:</strong>
                {' '}
                One or more chapters have manual edits that may be lost during Flow Through.
              </div>
            )}
            <div style={{ marginBottom: 12 }}>
              <h4 style={{ fontSize: '0.875rem', marginBottom: 8 }}>Chapter Details</h4>
              <div style={{ display: 'grid', gap: 8 }}>
                {batchPreflight.chapter_preflights.map((preflight) => (
                  <div
                    key={preflight.chapter_id}
                    className="card"
                    style={{ padding: 8 }}
                    data-testid={`planning-batch-refresh-preflight-row-${preflight.chapter_id}`}
                  >
                    <div className="flex items-center gap-2 flex-wrap">
                      <strong>Chapter {preflight.chapter_id}</strong>
                      <Badge
                        label={preflight.eligible ? 'Eligible' : 'Ineligible'}
                        variant={preflight.eligible ? 'success' : 'warning'}
                      />
                      {preflight.requires_manual_edit_loss_warning && (
                        <Badge label="Manual edit warning" variant="warning" />
                      )}
                    </div>
                    {!preflight.eligible && preflight.reason && (
                      <p className="text-xs text-muted" style={{ marginTop: 4 }}>
                        Reason: {preflight.reason}
                      </p>
                    )}
                    {preflight.requires_manual_edit_loss_warning && preflight.manual_added_words > 0 && (
                      <p className="text-xs text-muted" style={{ marginTop: 4 }}>
                        {preflight.manual_added_words} changed/added words detected.
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>
            <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => {
                  setShowBatchPreflight(false);
                  setBatchPreflight(null);
                }}
              >
                Cancel
              </button>
              {batchPreflight.eligible_count > 0 && (
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={handleBatchRefreshLaunch}
                  disabled={batchRefreshMutation.isPending}
                >
                  {batchRefreshMutation.isPending ? 'Running Batch Flow Through…' : 'Launch Batch Flow Through'}
                </button>
              )}
            </div>
          </div>
        </div>
      )}

      {!specExists ? (
        <div className="card" data-testid="planning-studio-empty-blueprint">
          <div className="card-body">
            <h3>Blueprint needed first</h3>
            <p className="text-sm text-muted">
              Planning Studio is downstream from Blueprint. Generate or complete Blueprint before editing Planning Documents.
            </p>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={() => navigate(buildProjectPath('/blueprint', currentProjectId))}
            >
              Open Blueprint
            </button>
          </div>
        </div>
      ) : !planningDocuments.length ? (
        <div className="card" data-testid="planning-studio-empty">
          <div className="card-body">
            <h3>No planning documents yet</h3>
            <p className="text-sm text-muted" style={{ marginBottom: 12 }}>
              Blueprint comes first. Start chapter planning here, then move to Writing Studio when chapter prose is ready.
            </p>
            <button
              className="btn btn-primary btn-sm"
              onClick={() => bootstrapMutation.mutate()}
              disabled={bootstrapMutation.isPending || !isSpecLocked}
            >
              {bootstrapMutation.isPending ? 'Creating…' : 'Create planning documents'}
            </button>
            {!isSpecLocked ? (
              <div style={{ marginTop: 8 }}>
                <p className="text-xs text-muted" style={{ marginBottom: 8 }}>
                  Lock Blueprint before creating Planning Studio documents. Chapter prose stays in Writing Studio.
                </p>
                <button
                  type="button"
                  className="btn btn-secondary btn-sm"
                  onClick={() => navigate(buildProjectPath('/blueprint', currentProjectId))}
                >
                  Open Blueprint
                </button>
              </div>
            ) : null}
          </div>
        </div>
      ) : (
        <div className="planning-studio-shell">
          <aside className="card planning-document-list-card" data-testid="planning-document-list">
            <div className="card-header planning-document-list-header">
              <h3 className="card-title">Planning Documents</h3>
              <span className="text-xs text-muted">{planningDocuments.length} total</span>
            </div>
            <p className="text-xs text-muted" data-testid="planning-authoring-status-note" style={{ padding: '0 16px 8px' }}>
              Status badges show Planning Studio authoring coverage from live writable fields only.
            </p>
            {shouldShowGroupFilters ? (
              <div className="planning-document-filters" role="tablist" aria-label="Planning document groups">
                <button
                  type="button"
                  className={`planning-filter-chip${activeGroup === 'all' ? ' active' : ''}`}
                  onClick={() => setActiveGroup('all')}
                >
                  All
                </button>
                {groupedDocuments.map((group) => (
                  <button
                    key={group.key}
                    type="button"
                    className={`planning-filter-chip${activeGroup === group.key ? ' active' : ''}`}
                    onClick={() => setActiveGroup(group.key)}
                  >
                    {group.title}
                  </button>
                ))}
              </div>
            ) : null}
            <div className="card-body planning-document-list-body">
              {groupedDocuments.map((group) => {
                const shouldShowGroup = notesOnlyStudio || activeGroup === 'all' || activeGroup === group.key;
                if (!shouldShowGroup) return null;
                return (
                  <section key={group.key} className="planning-document-group" aria-label={group.title}>
                    {!notesOnlyStudio ? (
                      <div className="planning-document-group-header">
                        <strong>{group.title}</strong>
                        <span className="text-xs text-muted">{group.hint}</span>
                      </div>
                    ) : null}
                    <div className="planning-document-group-items">
                      {group.items.map((item) => {
                        const selected = activeDocumentId === item.identity.uiSelectionId;
                        const badge = completionBadge(item.completionState);
                        return (
                          <button
                            key={item.identity.uiSelectionId}
                            type="button"
                            data-testid={`planning-document-item-${item.identity.uiSelectionId}`}
                            onClick={() => setSelectedDocumentId(item.identity.uiSelectionId)}
                            className={`planning-document-row${selected ? ' active' : ''}`}
                            aria-current={selected ? 'true' : undefined}
                          >
                            <div className="planning-document-row-top">
                              <span className="text-xs text-muted">{item.subtitle}</span>
                              <Badge label={badge.label} variant={badge.variant} />
                            </div>
                            <div className="planning-document-row-title">{item.title}</div>
                            <div className="text-xs text-muted planning-document-row-context">
                              {getRowContext(item)}
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  </section>
                );
              })}
            </div>
          </aside>

          <section className="card planning-editor-card" data-testid="planning-document-editor">
            <div className="card-header planning-editor-header">
              <div>
                <h3 className="card-title">{selectedDocument?.title ?? 'Select a planning document'}</h3>
                {selectedDocument ? <span className="text-xs text-muted">{selectedDocument.subtitle}</span> : null}
                {selectedDocument ? (
                  <p className="text-xs text-muted" data-testid={`planning-document-contract-${selectedDocument.kind}`}>
                    {selectedDocument.authority.semanticPosture}
                    {' '}
                    {selectedDocument.authority.liveWritableSurfaceSummary}
                  </p>
                ) : null}
              </div>
            </div>
            <div className="card-body planning-editor-body">
              {!selectedDocument ? null : selectedDocument.kind === 'scene_card' ? (
                <SceneCardEditorPanel
                  key={selectedDocument.identity.uiSelectionId}
                  item={selectedDocument}
                  isSaving={sceneMutation.isPending}
                  onSave={(draft) => sceneMutation.mutate({ row: selectedDocument, draft })}
                  planningTemplates={planningTemplates}
                />
              ) : selectedDocument.kind === 'chapter_packet' ? (
                <ChapterPacketEditorPanel
                  key={selectedDocument.identity.uiSelectionId}
                  item={selectedDocument}
                  isSaving={packetMutation.isPending}
                  onSave={(draft) => packetMutation.mutate({ packet: selectedDocument, draft })}
                  planningTemplates={planningTemplates}
                  staleQueueEntry={selectedStaleQueueEntry}
                  onCompose={(chapterId, packetId) => {
                    runComposeWithRecovery(chapterId, packetId).catch((error: Error) => {
                      addToast(describeApiError(error, error.message), 'error');
                    });
                  }}
                  onRefresh={(chapterId, packetId) => {
                    runRefreshWithPreflight(chapterId, packetId).catch((error: Error) => {
                      addToast(describeApiError(error, error.message), 'error');
                    });
                  }}
                  composePending={composeMutation.isPending}
                  refreshPending={refreshMutation.isPending}
                  manualWarning={selectedPacketChapterId === selectedManualWarningChapter ? (preflightQuery.data ?? null) : null}
                  manualWarningLoading={preflightQuery.isLoading}
                  manualWarningError={preflightQuery.isError ? describeApiError(preflightQuery.error as Error, 'Preflight failed.') : null}
                  refreshRequiresConfirmation={Boolean(
                    refreshConfirmationTarget
                    && refreshConfirmationTarget.chapterId === selectedDocument.packet.chapter_id
                    && preflightQuery.data?.requires_manual_edit_loss_warning,
                  )}
                  onConfirmRefresh={() => {
                    if (!refreshConfirmationTarget) return;
                    runRefreshWithPreflight(
                      refreshConfirmationTarget.chapterId,
                      refreshConfirmationTarget.packetId,
                      { skipManualWarningGate: true },
                    ).catch((error: Error) => {
                      addToast(describeApiError(error, error.message), 'error');
                    });
                    setRefreshConfirmationTarget(null);
                  }}
                  onCancelRefresh={() => setRefreshConfirmationTarget(null)}
                  operationBanner={
                    operationBanner && operationBanner.chapterId === selectedDocument.packet.chapter_id
                      ? operationBanner
                      : null
                  }
                />
              ) : selectedDocument.kind === 'sequence_notes' ? (
                <NotesEditorPanel
                  key={selectedDocument.identity.uiSelectionId}
                  item={selectedDocument}
                  label="Sequence Notes"
                  helper="Track reveal order, transitions, and pacing so chapters hand off smoothly."
                  saveLabel="Save notes"
                  isSaving={notesMutation.isPending}
                  onSave={(notes) => notesMutation.mutate({ item: selectedDocument, notes })}
                  planningTemplates={planningTemplates}
                />
              ) : (
                <NotesEditorPanel
                  key={selectedDocument.identity.uiSelectionId}
                  item={selectedDocument}
                  label="Planning Notes"
                  helper="Capture drafting reminders that support chapter writing without changing Blueprint decisions."
                  saveLabel="Save notes"
                  isSaving={notesMutation.isPending}
                  onSave={(notes) => notesMutation.mutate({ item: selectedDocument, notes })}
                  planningTemplates={planningTemplates}
                />
              )}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
