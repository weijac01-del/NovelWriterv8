import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  bootstrapChapterPackets,
  getArtifacts,
  getChapterPackets,
  getPlanningGrid,
  updateChapterPacketPlanning,
  updatePlanningDocumentNotes,
  updatePlanningRow,
  v2ImportFile,
  v2CommitImport,
  v2GeneratePrompt,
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
import type { ChapterPacket, ChapterPacketPlanningSnapshot } from '../types/api';
import { describeApiError } from '../utils/apiErrors';
import { formatSpecLockLabel } from '../utils/displayLabels';
import { buildProjectPath } from '../utils/projectRoutes';
import { useGovernedContent } from '../hooks/useGovernedContentContext';
import { coerceStoredRichText, richTextToPlainText } from '../utils/richText';
import { extractPlanningTemplates, type PlanningTemplate } from '../hooks/useGovernedContent';
import { V2ImportModal } from '../features/imports/v2/V2ImportModal';
import { PromptGenerationAction } from '../features/imports/v2/PromptGenerationAction';
import type { ReviewArtifact } from '../features/imports/v2/types';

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

const GROUP_ORDER: PlanningGroupKey[] = ['chapter_packet', 'scene_card', 'sequence_notes', 'planning_notes'];

const GROUP_LABELS: Record<PlanningGroupKey, { title: string; hint: string }> = {
  chapter_packet: { title: 'Chapter Packets', hint: 'Chapter drafting guidance' },
  scene_card: { title: 'Scene Cards', hint: 'Scene intent and beat targets' },
  sequence_notes: { title: 'Sequence Notes', hint: 'Cross-chapter flow and reveal timing' },
  planning_notes: { title: 'Planning Notes', hint: 'Project drafting reminders' },
};

function completionBadge(state: PlanningDocumentItem['completionState']): { label: string; variant: 'neutral' | 'info' | 'success' } {
  if (state === 'complete') return { label: 'Ready for drafting handoff', variant: 'success' };
  if (state === 'in_progress') return { label: 'In progress', variant: 'info' };
  return { label: 'Not started', variant: 'neutral' };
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
  projectId,
  onImportSuccess,
}: {
  item: Extract<PlanningDocumentItem, { kind: 'chapter_packet' }>;
  onSave: (draft: ChapterPacketPlanningDraft) => void;
  isSaving: boolean;
  planningTemplates: PlanningTemplate[];
  projectId: string;
  onImportSuccess: () => void;
}) {
  const packetSnapshot = item.planningSnapshot;
  const [draft, setDraft] = useState({
    title: item.packet.title ?? '',
    planning_notes: coerceStoredRichText(packetSnapshot.planning_notes),
  });
  const [v2ImportOpen, setV2ImportOpen] = useState(false);
  const [v2Envelope, setV2Envelope] = useState<Record<string, unknown> | null>(null);

  const packetSignals = useMemo(() => {
    const lines = summarizePacketSnapshot(packetSnapshot);
    return [
      `Drafting status: ${packetStatusLabel(item.packet.queue_state)}`,
      `Review status: ${packetApprovalLabel(item.packet.approval_status)}`,
      ...lines,
    ];
  }, [item.packet.approval_status, item.packet.queue_state, packetSnapshot]);

  async function handleV2Upload(file: File): Promise<ReviewArtifact> {
    const response = await v2ImportFile(
      file,
      projectId,
      'chapter_packet',
      item.identity.targetId,
    );
    if (response.envelope) {
      setV2Envelope(response.envelope);
    }
    return response.review_artifact as ReviewArtifact;
  }

  async function handleV2Commit(): Promise<void> {
    if (!v2Envelope) {
      throw new Error('No envelope available for commit.');
    }
    const response = await v2CommitImport(
      projectId,
      'chapter_packet',
      item.identity.targetId,
      v2Envelope,
    );
    if (!response.success) {
      throw new Error(response.error ?? 'Commit failed.');
    }
    // Update local draft state to reflect committed values immediately.
    // planning_notes must go through coerceStoredRichText so the rich-text
    // editor receives the same representation used at initialisation.
    const committed = response.committed_fields ?? {};
    if (committed.title || committed.planning_notes) {
      setDraft((prev) => ({
        title: typeof committed.title === 'string' ? committed.title : prev.title,
        planning_notes: typeof committed.planning_notes === 'string'
          ? coerceStoredRichText(committed.planning_notes)
          : prev.planning_notes,
      }));
    }
    setV2Envelope(null);
    onImportSuccess();
  }

  async function handleV2GeneratePrompt(extraContext?: string) {
    return v2GeneratePrompt(
      projectId,
      'chapter_packet',
      item.identity.targetId,
      item.packet.title ?? 'Chapter',
      extraContext,
    );
  }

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
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => setV2ImportOpen(true)}
            disabled
            data-testid="v2-import-chapter-packet"
          >
            Import Chapter Packet (AI phase deferred)
          </button>
        </div>
        <p className="text-xs text-muted" style={{ marginTop: '0.5rem' }}>
          AI-driven packet import is intentionally disabled in this pre-AI alignment phase.
          Continue using Planning Studio edits as the authoritative planning source.
        </p>

        <PromptGenerationAction
          projectId={projectId}
          documentKind="chapter_packet"
          documentId={item.identity.targetId}
          documentLabel={item.packet.title ?? 'Chapter'}
          onGenerate={handleV2GeneratePrompt}
        />
      </div>

      <aside className="planning-packet-sidebar" aria-label="Chapter Packet context">
        <h5>Chapter context</h5>
        <ul>
          {packetSignals.map((signal, index) => (
            <li key={`${signal}-${index}`}>{signal}</li>
          ))}
        </ul>
      </aside>

      <V2ImportModal
        open={v2ImportOpen}
        onOpenChange={setV2ImportOpen}
        projectId={projectId}
        documentKind="chapter_packet"
        documentId={item.identity.targetId}
        documentLabel={item.packet.title ?? 'Chapter'}
        onUpload={handleV2Upload}
        onCommit={handleV2Commit}
      />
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

  const specExists = (artifactsQuery.data?.artifacts ?? []).some((artifact) => artifact.type === 'novel_spec');
  const planningDocuments = useMemo(
    () => buildPlanningDocumentItems(planningQuery.data, packetsQuery.data?.packets ?? []),
    [planningQuery.data, packetsQuery.data?.packets],
  );

  const [selectedDocumentId, setSelectedDocumentId] = useState<string | null>(null);
  const [activeGroup, setActiveGroup] = useState<PlanningGroupKey | 'all'>('all');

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

  if (resolution === 'resolving' || planningQuery.isLoading || packetsQuery.isLoading) {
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
        </div>
      </div>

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
                  projectId={currentProjectId ?? ''}
                  onImportSuccess={() => {
                    queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
                    addToast('V2 import committed to Chapter Packet.', 'success');
                  }}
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
