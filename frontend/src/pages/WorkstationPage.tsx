import { useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Group, Panel, Separator } from 'react-resizable-panels';
import {
  getArtifacts,
  getArtifactDetail,
  getChapterPackets,
  getPlanningGrid,
  listChildDocuments,
  updateChapterPacket,
} from '../api/client';
import { REFERENCE_COLLECTION_LABELS } from '../config/surfaceModel';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';
import { Badge } from '../components/shared/Badge';
import { EmptyState } from '../components/shared/EmptyState';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import ModeIndicator from '../components/shared/ModeIndicator';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useAppStore } from '../store/appStore';
import { formatSpecLockLabel } from '../utils/displayLabels';
import { describeApiError } from '../utils/apiErrors';
import {
  buildBlueprintSectionReferences,
  buildPlanningDocumentReferences,
} from '../utils/workstationReferences';
import type { ChapterPacket } from '../types/api';

type QueryFailure = {
  label: string;
  retry: () => void | Promise<unknown>;
};

function ChapterEditorPanel({
  packet,
  onClose,
  onSave,
  isSaving,
}: {
  packet: ChapterPacket;
  onClose: () => void;
  onSave: (content: string) => void;
  isSaving: boolean;
}) {
  const [editorContent, setEditorContent] = useState(packet.manuscript_html ?? '');

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }} data-testid="writing-studio-chapter-editor">
      <div className="flex items-center justify-between gap-2">
        <div>
          <div className="text-xs text-muted">Chapter {packet.chapter_number}</div>
          <div style={{ fontWeight: 600 }}>{packet.title}</div>
        </div>
        <button className="btn btn-ghost btn-sm" type="button" onClick={onClose} data-testid="writing-studio-close-editor">
          Back to chapter list
        </button>
      </div>
      <TiptapManuscriptEditor
        content={editorContent}
        onChange={setEditorContent}
        disabled={isSaving}
      />
      <div className="flex items-center gap-2">
        <button className="btn btn-primary" type="button" onClick={() => onSave(editorContent)} disabled={isSaving}>
          {isSaving ? 'Saving…' : 'Save Chapter Text'}
        </button>
        <button className="btn btn-secondary" type="button" onClick={onClose}>
          Exit Without Saving
        </button>
      </div>
    </div>
  );
}

export function WorkstationPage() {
  const queryClient = useQueryClient();
  const addToast = useAppStore((state) => state.addToast);
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();

  const packetsQuery = useQuery({
    queryKey: ['writing-studio-packets', currentProjectId],
    queryFn: () => getChapterPackets({ projectId: currentProjectId ?? '' }),
    enabled: hasProject,
  });

  const artifactsQuery = useQuery({
    queryKey: ['writing-studio-artifacts', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const planningQuery = useQuery({
    queryKey: ['writing-studio-planning', currentProjectId],
    queryFn: () => getPlanningGrid({ projectId: currentProjectId ?? '' }),
    enabled: hasProject,
  });

  const childDocsQuery = useQuery({
    queryKey: ['writing-studio-child-docs', currentProjectId],
    queryFn: () => listChildDocuments(currentProjectId ?? ''),
    enabled: hasProject,
  });

  const specArtifact = useMemo(
    () => (artifactsQuery.data?.artifacts ?? []).find((artifact) => artifact.type === 'novel_spec') ?? null,
    [artifactsQuery.data?.artifacts],
  );

  const specDetailQuery = useQuery({
    queryKey: ['writing-studio-spec-detail', specArtifact?.artifact_id],
    queryFn: () => getArtifactDetail(specArtifact!.artifact_id),
    enabled: !!specArtifact,
  });

  const queryFailures = [
    packetsQuery.isError ? { label: 'chapter packets', retry: () => packetsQuery.refetch() } : null,
    planningQuery.isError ? { label: 'planning materials', retry: () => planningQuery.refetch() } : null,
    childDocsQuery.isError ? { label: 'Blueprint references', retry: () => childDocsQuery.refetch() } : null,
    artifactsQuery.isError ? { label: 'Blueprint status', retry: () => artifactsQuery.refetch() } : null,
    specArtifact && specDetailQuery.isError ? { label: 'Blueprint details', retry: () => specDetailQuery.refetch() } : null,
  ].filter(Boolean) as QueryFailure[];

  const retryFailedQueries = () => {
    queryFailures.forEach((failure) => failure.retry());
  };

  const packets = useMemo(() => packetsQuery.data?.packets ?? [], [packetsQuery.data?.packets]);
  const [selectedPacketId, setSelectedPacketId] = useState<string | null>(null);
  const [showReferencePane, setShowReferencePane] = useState(true);
  const [selectedReferenceId, setSelectedReferenceId] = useState<string | null>(null);

  const selectedPacket = packets.find((packet) => packet.packet_id === selectedPacketId) ?? null;

  const childDocsByType = useMemo(() => {
    const map = new Map<string, Record<string, unknown>>();
    for (const doc of childDocsQuery.data?.documents ?? []) {
      const type = (doc['document_type'] as string | undefined)
        ?? ((doc['metadata'] as Record<string, unknown> | undefined)?.['type'] as string | undefined);
      if (type) map.set(type, doc);
    }
    return map;
  }, [childDocsQuery.data?.documents]);

  const blueprintReferences = useMemo(() => buildBlueprintSectionReferences({
    specDetail: specDetailQuery.data?.artifact as Record<string, unknown> | undefined,
    childDocsByType,
  }), [childDocsByType, specDetailQuery.data?.artifact]);

  const planningReferences = useMemo(() => buildPlanningDocumentReferences({
    rows: planningQuery.data?.rows ?? [],
    packets,
  }), [packets, planningQuery.data?.rows]);

  const referenceItems = useMemo(
    () => [...blueprintReferences, ...planningReferences],
    [blueprintReferences, planningReferences],
  );
  const activeReferenceId = selectedReferenceId && referenceItems.some((item) => item.id === selectedReferenceId)
    ? selectedReferenceId
    : referenceItems[0]?.id ?? null;
  const selectedReference = referenceItems.find((item) => item.id === activeReferenceId) ?? null;

  const saveMutation = useMutation({
    mutationFn: (content: string) => {
      if (!selectedPacket || !currentProjectId) throw new Error('Select a chapter first.');
      return updateChapterPacket(
        selectedPacket.packet_id,
        { manuscriptHtml: content, note: 'Chapter prose updated in Writing Studio.' },
        currentProjectId,
      );
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['writing-studio-packets', currentProjectId] });
      addToast('Chapter prose saved.', 'success');
      setSelectedPacketId(null);
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  if (
    resolution === 'resolving'
    || packetsQuery.isLoading
    || planningQuery.isLoading
    || childDocsQuery.isLoading
    || artifactsQuery.isLoading
    || (!!specArtifact && specDetailQuery.isLoading)
  ) {
    return <LoadingSpinner message="Loading Writing Studio…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Writing Studio"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (queryFailures.length > 0) {
    const failedLabels = queryFailures.map((failure) => failure.label).join(', ');
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load Writing Studio"
        message="Writing Studio needs chapter, planning, and Blueprint context before chapter prose can open."
        detail={`Retry to restore: ${failedLabels}. Writing Studio stays blocked until that context is restored.`}
        action={{ label: 'Retry', onClick: retryFailedQueries }}
      />
    );
  }

  if (!specArtifact) {
    return (
      <EmptyState
        variant="error"
        title="Blueprint is required before Writing Studio can open"
        message="Writing Studio writes chapter prose downstream of Blueprint and Planning Studio."
        detail="Retry to restore the project Blueprint before opening chapter prose."
        action={{ label: 'Retry', onClick: () => artifactsQuery.refetch() }}
      />
    );
  }

  const specLocked = specArtifact.lock_status === 'locked';

  return (
    <div data-testid="writing-studio-page">
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Writing Studio</h1>
            <ModeIndicator compact />
            <Badge
              label={`Blueprint ${formatSpecLockLabel(specLocked).toLowerCase()}`}
              variant={specLocked ? 'success' : 'warning'}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            Writing Studio edits chapter prose only. Blueprint Sections and Planning Documents stay read-only here.
          </p>
        </div>
        <button
          className="btn btn-secondary btn-sm"
          type="button"
          onClick={() => setShowReferencePane((current) => !current)}
          data-testid="writing-studio-reference-toggle"
        >
          {showReferencePane ? 'Hide References' : 'Show References'}
        </button>
      </div>

      {packets.length === 0 ? (
        <EmptyState
          title="No chapters ready yet"
          message="Planning Studio prepares chapter packets before Writing Studio can open chapter prose."
          detail="Initialize or complete planning documents first, then return here to write the chapter text."
        />
      ) : (
        <Group orientation="horizontal" style={{ minHeight: '70vh' }}>
          <Panel defaultSize={showReferencePane ? 65 : 100} minSize={55}>
            <div className="card" style={{ minHeight: '70vh' }}>
              <div className="card-header">
                <h3 className="card-title">{selectedPacket ? selectedPacket.title : 'Chapters'}</h3>
                <span className="text-xs text-muted">
                  {selectedPacket ? `Chapter ${selectedPacket.chapter_number}` : `${packets.length} chapters`}
                </span>
              </div>
              <div className="card-body">
                {!selectedPacket ? (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }} data-testid="writing-studio-chapter-list">
                    {packets.map((packet) => (
                      <button
                        key={packet.packet_id}
                        type="button"
                        className="btn btn-ghost"
                        style={{ justifyContent: 'space-between', padding: '0.9rem 1rem', border: '1px solid var(--color-border, #d0d0d0)' }}
                        onClick={() => setSelectedPacketId(packet.packet_id)}
                        data-testid={`writing-studio-open-${packet.packet_id}`}
                      >
                        <span>
                          <strong>{`Chapter ${packet.chapter_number}`}</strong>
                          <span style={{ display: 'block', textAlign: 'left' }}>{packet.title}</span>
                        </span>
                        <span className="text-xs text-muted">Open chapter</span>
                      </button>
                    ))}
                  </div>
                ) : (
                  <ChapterEditorPanel
                    key={selectedPacket.packet_id}
                    packet={selectedPacket}
                    isSaving={saveMutation.isPending}
                    onClose={() => setSelectedPacketId(null)}
                    onSave={(content) => saveMutation.mutate(content)}
                  />
                )}
              </div>
            </div>
          </Panel>

          {showReferencePane ? (
            <>
              <Separator className="ws-panel-resize-handle" />
              <Panel defaultSize={35} minSize={20}>
                <div className="card" style={{ minHeight: '70vh' }} data-testid="writing-studio-reference-pane">
                  <div className="card-header">
                    <h3 className="card-title">Read-Only Reference</h3>
                    <span className="text-xs text-muted">Blueprint and Planning stay reference-only here</span>
                  </div>
                  <div className="card-body" style={{ display: 'grid', gridTemplateRows: 'auto auto minmax(0, 1fr)', gap: '1rem', minHeight: 0 }}>
                    <div>
                      <div className="text-xs text-muted" style={{ marginBottom: 8 }}>{REFERENCE_COLLECTION_LABELS.blueprint}</div>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                        {blueprintReferences.map((reference) => (
                          <button
                            key={reference.id}
                            type="button"
                            className="btn btn-ghost btn-sm"
                            onClick={() => setSelectedReferenceId(reference.id)}
                            data-testid={`reference-item-${reference.id}`}
                            style={{ justifyContent: 'space-between' }}
                          >
                            <span>{reference.label}</span>
                            <span className="text-xs text-muted">Edit in Blueprint</span>
                          </button>
                        ))}
                      </div>
                    </div>

                    <div>
                      <div className="text-xs text-muted" style={{ marginBottom: 8 }}>{REFERENCE_COLLECTION_LABELS.planning}</div>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                        {planningReferences.map((reference) => (
                          <button
                            key={reference.id}
                            type="button"
                            className="btn btn-ghost btn-sm"
                            onClick={() => setSelectedReferenceId(reference.id)}
                            data-testid={`reference-item-${reference.id}`}
                            style={{ justifyContent: 'space-between' }}
                          >
                            <span>{reference.label}</span>
                            <span className="text-xs text-muted">Edit in Planning Studio</span>
                          </button>
                        ))}
                      </div>
                    </div>

                    <div style={{ borderTop: '1px solid var(--color-border, #d0d0d0)', paddingTop: '1rem', minHeight: 0 }} data-testid="writing-studio-reference-preview">
                      {selectedReference ? (
                        <>
                          <div className="text-xs text-muted">{selectedReference.subtitle}</div>
                          <div style={{ fontWeight: 600, margin: '0.35rem 0 0.75rem' }}>{selectedReference.label}</div>
                          <div className="text-xs text-muted" data-testid="writing-studio-reference-ownership" style={{ marginBottom: '0.75rem' }}>
                            {selectedReference.collection === 'blueprint'
                              ? 'Reference only — edit this material in Blueprint.'
                              : 'Reference only — edit this material in Planning Studio.'}
                          </div>
                          <div style={{ whiteSpace: 'pre-wrap', fontSize: '0.9rem', lineHeight: 1.6 }}>{selectedReference.preview}</div>
                        </>
                      ) : (
                        <div className="text-sm text-muted">Choose a Blueprint Section or Planning Document to review beside the active chapter. Editing stays in the owning surface.</div>
                      )}
                    </div>
                  </div>
                </div>
              </Panel>
            </>
          ) : null}
        </Group>
      )}
    </div>
  );
}
