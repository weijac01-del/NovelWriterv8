import { useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  bootstrapChapterPackets,
  getArtifacts,
  getChapterPackets,
  getPlanningGrid,
  updateChapterPacketPlanning,
  updatePlanningDocumentNotes,
  updatePlanningRow,
} from '../api/client';
import { Badge } from '../components/shared/Badge';
import { EmptyState } from '../components/shared/EmptyState';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import ModeIndicator from '../components/shared/ModeIndicator';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { buildPlanningDocumentItems, type PlanningDocumentItem } from '../config/planningDocuments';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useAppStore } from '../store/appStore';
import type { ChapterPacket, PlanningRow } from '../types/api';
import { describeApiError } from '../utils/apiErrors';
import { formatSpecLockLabel } from '../utils/displayLabels';

const listStyle: React.CSSProperties = {
  display: 'flex',
  flexDirection: 'column',
  gap: '0.5rem',
};

const itemButtonStyle: React.CSSProperties = {
  width: '100%',
  textAlign: 'left',
  padding: '0.75rem',
  borderRadius: 10,
  border: '1px solid var(--color-border, #d0d0d0)',
  background: 'var(--color-surface, #fff)',
};

function completionBadge(state: PlanningDocumentItem['completionState']): { label: string; variant: 'neutral' | 'info' | 'success' } {
  if (state === 'complete') return { label: 'Complete', variant: 'success' };
  if (state === 'in_progress') return { label: 'In progress', variant: 'info' };
  return { label: 'Not started', variant: 'neutral' };
}

function SceneCardEditorPanel({
  item,
  onSave,
  isSaving,
}: {
  item: Extract<PlanningDocumentItem, { kind: 'scene_card' }>;
  onSave: (draft: Record<string, string>) => void;
  isSaving: boolean;
}) {
  const [draft, setDraft] = useState({
    title: item.row.title ?? '',
    pov: item.row.pov ?? '',
    structure_role: item.row.structure_role ?? '',
    target_words: String(item.row.target_words ?? ''),
    notes: item.row.notes ?? '',
  });

  return (
    <div className="flex flex-col gap-4">
      <p className="text-sm text-muted">
        Scene Cards stay in Planning Studio so sequence, transition, and scene intent remain separate from chapter prose.
      </p>
      <label>
        <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Scene Label</div>
        <input className="input" value={draft.title} onChange={(event) => setDraft((current) => ({ ...current, title: event.target.value }))} />
      </label>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0, 1fr))', gap: '0.75rem' }}>
        <label>
          <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>POV</div>
          <input className="input" value={draft.pov} onChange={(event) => setDraft((current) => ({ ...current, pov: event.target.value }))} />
        </label>
        <label>
          <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Structural Role</div>
          <input className="input" value={draft.structure_role} onChange={(event) => setDraft((current) => ({ ...current, structure_role: event.target.value }))} />
        </label>
        <label>
          <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Target Words</div>
          <input className="input" type="number" value={draft.target_words} onChange={(event) => setDraft((current) => ({ ...current, target_words: event.target.value }))} />
        </label>
      </div>
      <label>
        <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Scene Purpose & Watchpoints</div>
        <textarea className="input" rows={8} value={draft.notes} onChange={(event) => setDraft((current) => ({ ...current, notes: event.target.value }))} />
      </label>
      <div>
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
}: {
  item: Extract<PlanningDocumentItem, { kind: 'chapter_packet' }>;
  onSave: (draft: Record<string, string>) => void;
  isSaving: boolean;
}) {
  const [draft, setDraft] = useState({
    title: item.packet.title ?? '',
    planning_notes: String(item.packet.planning_snapshot?.planning_notes ?? ''),
  });

  return (
    <div className="flex flex-col gap-4">
      <p className="text-sm text-muted">
        Chapter Packets are the operational drafting brief for a chapter. Writing Studio may reference them, but edits stay here.
      </p>
      <label>
        <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Chapter Packet Title</div>
        <input className="input" value={draft.title} onChange={(event) => setDraft((current) => ({ ...current, title: event.target.value }))} />
      </label>
      <label>
        <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Chapter-Specific Drafting Prep</div>
        <textarea className="input" rows={10} value={draft.planning_notes} onChange={(event) => setDraft((current) => ({ ...current, planning_notes: event.target.value }))} />
      </label>
      <div>
        <button className="btn btn-primary" onClick={() => onSave(draft)} disabled={isSaving}>
          {isSaving ? 'Saving…' : 'Save Chapter Packet'}
        </button>
      </div>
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
}: {
  item: Extract<PlanningDocumentItem, { kind: 'sequence_notes' | 'planning_notes' }>;
  label: string;
  helper: string;
  saveLabel: string;
  onSave: (draft: string) => void;
  isSaving: boolean;
}) {
  const [draft, setDraft] = useState(item.notes ?? '');

  return (
    <div className="flex flex-col gap-4">
      <p className="text-sm text-muted">{helper}</p>
      <label>
        <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>{label}</div>
        <textarea className="input" rows={14} value={draft} onChange={(event) => setDraft(event.target.value)} />
      </label>
      <div>
        <button className="btn btn-primary" onClick={() => onSave(draft)} disabled={isSaving}>
          {isSaving ? 'Saving…' : saveLabel}
        </button>
      </div>
    </div>
  );
}

export function PlanningHubPage() {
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
  const activeDocumentId = selectedDocumentId && planningDocuments.some((item) => item.id === selectedDocumentId)
    ? selectedDocumentId
    : planningDocuments[0]?.id ?? null;
  const selectedDocument = planningDocuments.find((item) => item.id === activeDocumentId) ?? null;

  const bootstrapMutation = useMutation({
    mutationFn: () => bootstrapChapterPackets(currentProjectId ?? ''),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
      addToast('Planning Documents initialized in Planning Studio.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  const sceneMutation = useMutation({
    mutationFn: ({ row, draft }: { row: PlanningRow; draft: Record<string, string> }) => updatePlanningRow(
      row.id,
      {
        title: draft.title,
        pov: draft.pov,
        structure_role: draft.structure_role,
        target_words: Number(draft.target_words || 0),
        notes: draft.notes,
      },
      { projectId: currentProjectId ?? '' },
    ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-grid', currentProjectId] });
      addToast('Scene Card saved.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  const packetMutation = useMutation({
    mutationFn: ({ packet, draft }: { packet: ChapterPacket; draft: Record<string, string> }) => updateChapterPacketPlanning(
      packet.packet_id,
      {
        title: draft.title,
        planningNotes: draft.planning_notes,
      },
      currentProjectId ?? '',
    ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
      addToast('Chapter Packet saved in Planning Studio.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  const notesMutation = useMutation({
    mutationFn: ({ kind, notes }: { kind: 'sequence_notes' | 'planning_notes'; notes: string }) => updatePlanningDocumentNotes(
      kind,
      { notes },
      { projectId: currentProjectId ?? '' },
    ),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-grid', currentProjectId] });
      addToast(variables.kind === 'sequence_notes' ? 'Sequence Notes saved.' : 'Planning Notes saved.', 'success');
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
            <ModeIndicator compact />
            <Badge
              label={`Blueprint ${formatSpecLockLabel(isSpecLocked).toLowerCase()}`}
              variant={isSpecLocked ? 'success' : 'warning'}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            Planning Studio operationalizes the book through a list of Planning Documents and an editor for the selected Planning Document.
          </p>
        </div>
      </div>

      {!specExists ? (
        <div className="card" data-testid="planning-studio-empty-blueprint">
          <div className="card-body">
            <h3>Blueprint needed first</h3>
            <p className="text-sm text-muted">
              Planning Studio is downstream from Blueprint. Generate or complete Blueprint before editing Planning Documents.
            </p>
          </div>
        </div>
      ) : !planningDocuments.length ? (
        <div className="card" data-testid="planning-studio-empty">
          <div className="card-body">
            <h3>No planning documents yet</h3>
            <p className="text-sm text-muted" style={{ marginBottom: 12 }}>
              Initialize Chapter Packets and other Planning Documents from Blueprint to begin operational planning.
            </p>
            <button
              className="btn btn-primary btn-sm"
              onClick={() => bootstrapMutation.mutate()}
              disabled={bootstrapMutation.isPending || !isSpecLocked}
            >
              {bootstrapMutation.isPending ? 'Initializing…' : 'Initialize Planning Documents'}
            </button>
            {!isSpecLocked ? (
              <p className="text-xs text-muted" style={{ marginTop: 8 }}>
                Lock Blueprint before operational planning begins.
              </p>
            ) : null}
          </div>
        </div>
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'minmax(300px, 360px) minmax(0, 1fr)',
            gap: '1rem',
            alignItems: 'start',
          }}
        >
          <div className="card" data-testid="planning-document-list">
            <div className="card-header">
              <h3 className="card-title">Planning Documents</h3>
              <span className="text-xs text-muted">{planningDocuments.length} documents</span>
            </div>
            <div className="card-body" style={listStyle}>
              {planningDocuments.map((item) => {
                const selected = activeDocumentId === item.id;
                const badge = completionBadge(item.completionState);
                return (
                  <button
                    key={item.id}
                    type="button"
                    data-testid={`planning-document-item-${item.id}`}
                    onClick={() => setSelectedDocumentId(item.id)}
                    style={{
                      ...itemButtonStyle,
                      borderColor: selected ? 'var(--color-primary, #4f46e5)' : 'var(--color-border, #d0d0d0)',
                      background: selected ? 'var(--color-surface-raised, #f6f5ff)' : 'var(--color-surface, #fff)',
                    }}
                  >
                    <div className="flex items-center justify-between gap-2" style={{ marginBottom: 4 }}>
                      <div className="text-xs text-muted">{item.subtitle}</div>
                      <Badge label={badge.label} variant={badge.variant} />
                    </div>
                    <div style={{ fontWeight: 600, marginBottom: 4 }}>{item.title}</div>
                    <div className="text-sm text-muted">{item.description}</div>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="card" data-testid="planning-document-editor">
            <div className="card-header">
              <h3 className="card-title">{selectedDocument?.title ?? 'Select a planning document'}</h3>
              {selectedDocument ? <span className="text-xs text-muted">{selectedDocument.subtitle}</span> : null}
            </div>
            <div className="card-body">
              {!selectedDocument ? null : selectedDocument.kind === 'scene_card' ? (
                <SceneCardEditorPanel
                  key={selectedDocument.id}
                  item={selectedDocument}
                  isSaving={sceneMutation.isPending}
                  onSave={(draft) => sceneMutation.mutate({ row: selectedDocument.row, draft })}
                />
              ) : selectedDocument.kind === 'chapter_packet' ? (
                <ChapterPacketEditorPanel
                  key={selectedDocument.id}
                  item={selectedDocument}
                  isSaving={packetMutation.isPending}
                  onSave={(draft) => packetMutation.mutate({ packet: selectedDocument.packet, draft })}
                />
              ) : selectedDocument.kind === 'sequence_notes' ? (
                <NotesEditorPanel
                  key={selectedDocument.id}
                  item={selectedDocument}
                  label="Sequence Logic, Pacing, and Reveal Notes"
                  helper="Sequence Notes capture sequencing logic, reveal-order reasoning, pacing concerns, and transition decisions. Keep them purposeful and chapter-planning specific rather than as a generic scratch pad."
                  saveLabel="Save Sequence Notes"
                  isSaving={notesMutation.isPending}
                  onSave={(notes) => notesMutation.mutate({ kind: 'sequence_notes', notes })}
                />
              ) : (
                <NotesEditorPanel
                  key={selectedDocument.id}
                  item={selectedDocument}
                  label="Operational Planning Notes"
                  helper="Planning Notes capture bounded drafting prep that belongs in Planning Studio rather than Blueprint or chapter prose. Use them for operational planning truth, not for admin logs or a catch-all junk drawer."
                  saveLabel="Save Planning Notes"
                  isSaving={notesMutation.isPending}
                  onSave={(notes) => notesMutation.mutate({ kind: 'planning_notes', notes })}
                />
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
