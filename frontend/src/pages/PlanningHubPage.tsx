import { useEffect, useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  bootstrapChapterPackets,
  getArtifacts,
  getChapterPackets,
  getPlanningGrid,
  updateChapterPacketPlanning,
  updatePlanningRow,
} from '../api/client';
import { Badge } from '../components/shared/Badge';
import { EmptyState } from '../components/shared/EmptyState';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import ModeIndicator from '../components/shared/ModeIndicator';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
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

type PlanningDocumentItem =
  | {
      id: string;
      kind: 'scene_card';
      title: string;
      subtitle: string;
      description: string;
      row: PlanningRow;
    }
  | {
      id: string;
      kind: 'chapter_packet';
      title: string;
      subtitle: string;
      description: string;
      packet: ChapterPacket;
    };

function buildPlanningDocumentItems(rows: PlanningRow[], packets: ChapterPacket[]): PlanningDocumentItem[] {
  const rowItems: PlanningDocumentItem[] = rows.map((row) => ({
    id: `scene-card:${row.id}`,
    kind: 'scene_card',
    title: row.title || `Chapter ${row.chapter_number}`,
    subtitle: `Scene Card · Chapter ${row.chapter_number}`,
    description: row.notes || 'Chapter-level planning document.',
    row,
  }));

  const packetItems: PlanningDocumentItem[] = packets.map((packet) => ({
    id: `chapter-packet:${packet.packet_id}`,
    kind: 'chapter_packet',
    title: packet.title || `Chapter ${packet.chapter_number}`,
    subtitle: `Chapter Packet · Chapter ${packet.chapter_number}`,
    description:
      String(packet.planning_snapshot?.planning_notes ?? '')
      || String(packet.planning_snapshot?.summary ?? '')
      || 'Execution-planning packet for this chapter.',
    packet,
  }));

  return [...rowItems, ...packetItems];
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
  const rows = planningQuery.data?.rows ?? [];
  const packets = packetsQuery.data?.packets ?? [];
  const planningDocuments = useMemo(
    () => buildPlanningDocumentItems(rows, packets),
    [packets, rows],
  );

  const [selectedDocumentId, setSelectedDocumentId] = useState<string | null>(null);
  useEffect(() => {
    if (!planningDocuments.length) {
      setSelectedDocumentId(null);
      return;
    }
    setSelectedDocumentId((current) => (
      current && planningDocuments.some((item) => item.id === current)
        ? current
        : planningDocuments[0].id
    ));
  }, [planningDocuments]);

  const selectedDocument = planningDocuments.find((item) => item.id === selectedDocumentId) ?? null;

  const [sceneDraft, setSceneDraft] = useState<Record<string, string>>({});
  const [packetDraft, setPacketDraft] = useState<Record<string, string>>({});

  useEffect(() => {
    if (!selectedDocument || selectedDocument.kind !== 'scene_card') return;
    setSceneDraft({
      title: selectedDocument.row.title ?? '',
      pov: selectedDocument.row.pov ?? '',
      structure_role: selectedDocument.row.structure_role ?? '',
      target_words: String(selectedDocument.row.target_words ?? ''),
      notes: selectedDocument.row.notes ?? '',
    });
  }, [selectedDocument]);

  useEffect(() => {
    if (!selectedDocument || selectedDocument.kind !== 'chapter_packet') return;
    setPacketDraft({
      title: selectedDocument.packet.title ?? '',
      planning_notes: String(selectedDocument.packet.planning_snapshot?.planning_notes ?? ''),
    });
  }, [selectedDocument]);

  const bootstrapMutation = useMutation({
    mutationFn: () => bootstrapChapterPackets(currentProjectId ?? ''),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
      addToast('Chapter packets initialized in Planning Studio.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  const sceneMutation = useMutation({
    mutationFn: (row: PlanningRow) => updatePlanningRow(
      row.id,
      {
        title: sceneDraft.title,
        pov: sceneDraft.pov,
        structure_role: sceneDraft.structure_role,
        target_words: Number(sceneDraft.target_words || 0),
        notes: sceneDraft.notes,
      },
      { projectId: currentProjectId ?? '' },
    ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-grid', currentProjectId] });
      addToast('Planning document saved.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  const packetMutation = useMutation({
    mutationFn: (packet: ChapterPacket) => updateChapterPacketPlanning(
      packet.packet_id,
      {
        title: packetDraft.title,
        planningNotes: packetDraft.planning_notes,
      },
      currentProjectId ?? '',
    ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-studio-packets', currentProjectId] });
      addToast('Chapter packet saved in Planning Studio.', 'success');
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
            Planning Studio operationalizes the book. Edit planning documents here; Writing Studio keeps them read-only.
          </p>
        </div>
      </div>

      {!specExists ? (
        <div className="card" data-testid="planning-studio-empty-blueprint">
          <div className="card-body">
            <h3>Blueprint needed first</h3>
            <p className="text-sm text-muted">
              Planning Studio is downstream from Blueprint. Generate or complete Blueprint before editing planning documents.
            </p>
          </div>
        </div>
      ) : !planningDocuments.length ? (
        <div className="card" data-testid="planning-studio-empty">
          <div className="card-body">
            <h3>No planning documents yet</h3>
            <p className="text-sm text-muted" style={{ marginBottom: 12 }}>
              Initialize chapter packets and planning materials from Blueprint to begin operational planning.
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
            gridTemplateColumns: 'minmax(280px, 340px) minmax(0, 1fr)',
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
                const selected = selectedDocumentId === item.id;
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
                    <div className="text-xs text-muted" style={{ marginBottom: 4 }}>{item.subtitle}</div>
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
                <div className="flex flex-col gap-4">
                  <p className="text-sm text-muted">
                    Scene cards, chapter planning notes, and execution structure are edited only in Planning Studio.
                  </p>
                  <label>
                    <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Title</div>
                    <input className="input" value={sceneDraft.title ?? ''} onChange={(event) => setSceneDraft((current) => ({ ...current, title: event.target.value }))} />
                  </label>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0, 1fr))', gap: '0.75rem' }}>
                    <label>
                      <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>POV</div>
                      <input className="input" value={sceneDraft.pov ?? ''} onChange={(event) => setSceneDraft((current) => ({ ...current, pov: event.target.value }))} />
                    </label>
                    <label>
                      <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Structure Role</div>
                      <input className="input" value={sceneDraft.structure_role ?? ''} onChange={(event) => setSceneDraft((current) => ({ ...current, structure_role: event.target.value }))} />
                    </label>
                    <label>
                      <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Target Words</div>
                      <input className="input" type="number" value={sceneDraft.target_words ?? ''} onChange={(event) => setSceneDraft((current) => ({ ...current, target_words: event.target.value }))} />
                    </label>
                  </div>
                  <label>
                    <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Planning Notes</div>
                    <textarea className="input" rows={8} value={sceneDraft.notes ?? ''} onChange={(event) => setSceneDraft((current) => ({ ...current, notes: event.target.value }))} />
                  </label>
                  <div>
                    <button className="btn btn-primary" onClick={() => sceneMutation.mutate(selectedDocument.row)} disabled={sceneMutation.isPending}>
                      {sceneMutation.isPending ? 'Saving…' : 'Save Planning Document'}
                    </button>
                  </div>
                </div>
              ) : (
                <div className="flex flex-col gap-4">
                  <p className="text-sm text-muted">
                    Chapter packets stay editable in Planning Studio and read-only in Writing Studio.
                  </p>
                  <label>
                    <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Packet Title</div>
                    <input className="input" value={packetDraft.title ?? ''} onChange={(event) => setPacketDraft((current) => ({ ...current, title: event.target.value }))} />
                  </label>
                  <label>
                    <div className="text-xs" style={{ fontWeight: 600, marginBottom: 4 }}>Planning Notes</div>
                    <textarea className="input" rows={10} value={packetDraft.planning_notes ?? ''} onChange={(event) => setPacketDraft((current) => ({ ...current, planning_notes: event.target.value }))} />
                  </label>
                  <div>
                    <button className="btn btn-primary" onClick={() => packetMutation.mutate(selectedDocument.packet)} disabled={packetMutation.isPending}>
                      {packetMutation.isPending ? 'Saving…' : 'Save Chapter Packet'}
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
