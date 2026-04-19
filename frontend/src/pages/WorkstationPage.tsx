import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ChapterDraftImportModal } from '../features/imports/ChapterDraftImportModal';
import { useMutation, useQueries, useQuery, useQueryClient } from '@tanstack/react-query';
import { Group, Panel, Separator } from 'react-resizable-panels';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  getArtifacts,
  getArtifactDetail,
  getChapterPackets,
  getWritingStudioChapters,
  getPlanningGrid,
  listChildDocuments,
  revertWritingStudioChapter,
  saveWritingStudioChapter,
} from '../api/client';
import { REFERENCE_COLLECTION_LABELS } from '../config/surfaceModel';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';
import { Badge } from '../components/shared/Badge';
import { EmptyState } from '../components/shared/EmptyState';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { useAppStore } from '../store/appStore';
import { formatSpecLockLabel } from '../utils/displayLabels';
import { describeApiError } from '../utils/apiErrors';
import {
  buildBlueprintSectionReferences,
  buildPlanningDocumentReferences,
  type WritingStudioReferenceItem,
} from '../utils/workstationReferences';
import { useGovernedContent } from '../hooks/useGovernedContentContext';
import { extractWritingCues } from '../hooks/useGovernedContent';
import type { WritingStudioChapter } from '../types/api';
import { buildLegacyBlueprintSectionFallbacks } from '../utils/legacyBlueprintFallbacks';
import { buildProjectPath } from '../utils/projectRoutes';

type QueryFailure = {
  label: string;
  retry: () => void | Promise<unknown>;
};

type PendingImportAttempt = {
  importedContent: string;
  mode: 'replace' | 'append';
  baseContent: string;
  composedContent: string;
};

function countWordsFromHtml(value: string): number {
  return value
    .replace(/<[^>]+>/g, ' ')
    .replace(/&nbsp;/g, ' ')
    .replace(/&#160;/g, ' ')
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .length;
}

function hasMeaningfulHtmlContent(value: string): boolean {
  return value
    .replace(/<[^>]+>/g, ' ')
    .replace(/&nbsp;|&#160;/g, ' ')
    .replace(/\u00a0/g, ' ')
    .trim()
    .length > 0;
}

function formatChapterState(value: WritingStudioChapter['chapter_state']): string {
  switch (value) {
    case 'fresh':
      return 'Fresh';
    case 'impacted':
      return 'Impacted';
    case 'stale':
      return 'Stale';
    case 'conflicting':
      return 'Conflicting';
    default:
      return 'Needs review';
  }
}

function ChapterEditorPanel({
  chapter,
  projectId,
  onClose,
  onSave,
  onRevert,
}: {
  chapter: WritingStudioChapter;
  projectId: string;
  onClose: () => void;
  onSave: (content: string, source: 'manual' | 'autosave') => Promise<unknown>;
  onRevert: (versionId: string) => Promise<unknown>;
}) {
  const [editorContent, setEditorContent] = useState(chapter.prose ?? '');
  const [lastSavedContent, setLastSavedContent] = useState(chapter.prose ?? '');
  const [saveState, setSaveState] = useState<'saved' | 'unsaved' | 'autosaving' | 'manual_saving' | 'autosave_error' | 'manual_error'>('saved');
  const [activeSaveSource, setActiveSaveSource] = useState<'manual' | 'autosave' | null>(null);
  const [lastSavedAt, setLastSavedAt] = useState<number | null>(null);
  const [hasPersistedDraft] = useState(chapter.prose != null);
  const [importModalOpen, setImportModalOpen] = useState(false);
  const [compareVersionId, setCompareVersionId] = useState<string | null>(null);
  const autosaveTimeoutRef = useRef<number | null>(null);
  const inFlightSaveSourceRef = useRef<'manual' | 'autosave' | null>(null);
  const latestContentRef = useRef(editorContent);
  const mountedRef = useRef(true);
  const pendingImportAttemptRef = useRef<PendingImportAttempt | null>(null);

  useEffect(() => {
    latestContentRef.current = editorContent;
  }, [editorContent]);

  useEffect(() => () => {
    mountedRef.current = false;
    if (autosaveTimeoutRef.current !== null) {
      window.clearTimeout(autosaveTimeoutRef.current);
      autosaveTimeoutRef.current = null;
    }
  }, []);

  const runSave = useCallback(async (
    content: string,
    source: 'manual' | 'autosave',
    options?: { rethrow?: boolean },
  ) => {
    if (inFlightSaveSourceRef.current) {
      if (options?.rethrow) {
        throw new Error('A save is already in progress.');
      }
      return;
    }
    inFlightSaveSourceRef.current = source;
    if (mountedRef.current) {
      setActiveSaveSource(source);
      setSaveState(source === 'manual' ? 'manual_saving' : 'autosaving');
    }

    try {
      await onSave(content, source);
      if (!mountedRef.current) return;
      setLastSavedContent(content);
      setLastSavedAt(Date.now());
      setSaveState(latestContentRef.current === content ? 'saved' : 'unsaved');
    } catch (error) {
      if (mountedRef.current) {
        setSaveState(source === 'manual' ? 'manual_error' : 'autosave_error');
      }
      if (options?.rethrow) {
        throw error;
      }
    } finally {
      inFlightSaveSourceRef.current = null;
      if (mountedRef.current) {
        setActiveSaveSource(null);
      }
    }
  }, [onSave]);

  useEffect(() => {
    if (autosaveTimeoutRef.current !== null) {
      window.clearTimeout(autosaveTimeoutRef.current);
      autosaveTimeoutRef.current = null;
    }
    if (saveState !== 'unsaved' || inFlightSaveSourceRef.current) return undefined;

    autosaveTimeoutRef.current = window.setTimeout(() => {
      autosaveTimeoutRef.current = null;
      void runSave(latestContentRef.current, 'autosave');
    }, 1500);

    return () => {
      if (autosaveTimeoutRef.current !== null) {
        window.clearTimeout(autosaveTimeoutRef.current);
        autosaveTimeoutRef.current = null;
      }
    };
  }, [runSave, saveState]);

  const handleImportConfirm = useCallback(async (importedContent: string, mode: 'replace' | 'append') => {
    const pendingAttempt = pendingImportAttemptRef.current;
    const shouldReusePendingAttempt = pendingAttempt != null
      && pendingAttempt.importedContent === importedContent
      && pendingAttempt.mode === mode
      && latestContentRef.current === pendingAttempt.composedContent;
    const baseContent = shouldReusePendingAttempt
      ? pendingAttempt.baseContent
      : latestContentRef.current;
    const shouldSeparate = mode === 'append' && hasMeaningfulHtmlContent(baseContent);
    const newContent = shouldReusePendingAttempt
      ? pendingAttempt.composedContent
      : mode === 'replace'
        ? importedContent
        : shouldSeparate
          ? `${baseContent}<p></p>${importedContent}`
          : importedContent;

    if (!shouldReusePendingAttempt) {
      pendingImportAttemptRef.current = {
        importedContent,
        mode,
        baseContent,
        composedContent: newContent,
      };
      setEditorContent(newContent);
      latestContentRef.current = newContent;
    }

    if (autosaveTimeoutRef.current !== null) {
      window.clearTimeout(autosaveTimeoutRef.current);
      autosaveTimeoutRef.current = null;
    }

    try {
      await runSave(newContent, 'manual', { rethrow: true });
      pendingImportAttemptRef.current = null;
    } catch (error) {
      throw error;
    }
  }, [runSave]);

  const wordCount = useMemo(() => countWordsFromHtml(editorContent), [editorContent]);
  const isSaveInFlight = activeSaveSource !== null;
  const chapterVersions = chapter.versions ?? [];
  const previousPacketIdRef = useRef(chapter.packet_id);

  useEffect(() => {
    const packetChanged = previousPacketIdRef.current !== chapter.packet_id;
    previousPacketIdRef.current = chapter.packet_id;

    const fallbackCompareVersionId =
      chapter.active_version_id ?? chapterVersions[0]?.version_id ?? null;

    if (packetChanged) {
      setCompareVersionId(fallbackCompareVersionId);
      return;
    }

    if (
      compareVersionId != null
      && !chapterVersions.some((version) => version.version_id === compareVersionId)
    ) {
      setCompareVersionId(fallbackCompareVersionId);
    }
  }, [
    chapterVersions,
    compareVersionId,
    chapter.active_version_id,
    chapter.packet_id,
  ]);

  const selectedCompareVersion = chapterVersions.find((version) => version.version_id === compareVersionId) ?? null;

  const saveStateLabel = isSaveInFlight
    ? 'Saving…'
    : saveState === 'autosave_error'
      ? 'Autosave paused'
      : saveState === 'manual_error'
        ? 'Save failed'
    : saveState === 'unsaved'
        ? 'Changes not saved yet'
        : (lastSavedAt || hasPersistedDraft)
          ? 'Saved'
          : 'No saved changes yet';

  return (
    <div className="writing-studio-editor" data-testid="writing-studio-chapter-editor">
      <div className="writing-studio-editor-header">
        <div>
          <div className="text-xs text-muted">Chapter {chapter.chapter_number}</div>
          <div style={{ fontWeight: 600 }}>{chapter.title}</div>
          <div className="text-xs text-muted" data-testid="writing-studio-word-count">{wordCount} words</div>
        </div>
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <button
            className="btn btn-secondary btn-sm"
            type="button"
            onClick={() => setImportModalOpen(true)}
            disabled={isSaveInFlight}
            data-testid="chapter-import-open-modal"
          >
            Import Chapter Draft
          </button>
          <button className="btn btn-ghost btn-sm" type="button" onClick={onClose} data-testid="writing-studio-close-editor">
            Return to chapter list
          </button>
        </div>
      </div>

      <TiptapManuscriptEditor
        content={editorContent}
        onChange={(next) => {
          pendingImportAttemptRef.current = null;
          setEditorContent(next);
          latestContentRef.current = next;
          if (!inFlightSaveSourceRef.current) {
            setSaveState(next === lastSavedContent ? 'saved' : 'unsaved');
          }
        }}
      />

      <div className="writing-studio-editor-actions">
        <button
          className="btn btn-primary"
          type="button"
          onClick={async () => {
            if (autosaveTimeoutRef.current !== null) {
              window.clearTimeout(autosaveTimeoutRef.current);
              autosaveTimeoutRef.current = null;
            }
            await runSave(latestContentRef.current, 'manual');
          }}
          disabled={isSaveInFlight}
        >
          {activeSaveSource === 'manual' ? 'Saving…' : 'Save'}
        </button>
        <span className="text-xs text-muted">{saveStateLabel}</span>
        <button className="btn btn-ghost btn-sm writing-studio-exit-action" type="button" onClick={onClose} disabled={activeSaveSource === 'manual'}>
          Back to chapter list
        </button>
      </div>

      <div className="card" style={{ marginTop: '0.75rem' }}>
        <div className="card-header">
          <h4 className="card-title">Chapter Draft Versions</h4>
          <span className="text-xs text-muted">
            {chapterVersions.length > 0
              ? `${chapterVersions.length} versions recorded`
              : 'No historical versions recorded yet'}
          </span>
        </div>
        <div className="card-body">
          {chapterVersions.length > 0 ? (
            <>
              <div className="text-xs text-muted" style={{ marginBottom: '0.5rem' }}>
                Compare and revert groundwork is active in Writing Studio. Version selection stays chapter-scoped.
              </div>
              <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <select
                  className="select"
                  value={compareVersionId ?? ''}
                  onChange={(event) => setCompareVersionId(event.target.value || null)}
                >
                  <option value="">Select a version…</option>
                  {chapterVersions.map((version) => (
                    <option key={version.version_id} value={version.version_id}>
                      {version.version_id} · {version.source} · {version.freshness_state}
                    </option>
                  ))}
                </select>
                <button
                  className="btn btn-ghost btn-sm"
                  type="button"
                  disabled={!selectedCompareVersion || isSaveInFlight}
                  onClick={async () => {
                    if (!selectedCompareVersion) return;
                    if (!window.confirm('Revert to selected version? Any unsaved changes to the current editor content will be replaced.')) {
                      return;
                    }
                    await onRevert(selectedCompareVersion.version_id);
                  }}
                >
                  Revert to selected version
                </button>
              </div>
            </>
          ) : (
            <div className="text-xs text-muted">
              New saves will establish chapter draft version history for future compare/revert workflows.
            </div>
          )}
        </div>
      </div>

      <ChapterDraftImportModal
        open={importModalOpen}
        onOpenChange={(nextOpen) => {
          if (!nextOpen) pendingImportAttemptRef.current = null;
          setImportModalOpen(nextOpen);
        }}
        projectId={projectId}
        currentHasContent={hasMeaningfulHtmlContent(editorContent)}
        onConfirm={handleImportConfirm}
      />
    </div>
  );
}

function ReferenceSelectorGroup({
  title,
  references,
  activeReferenceId,
  onSelect,
  emptyMessage,
}: {
  title: string;
  references: WritingStudioReferenceItem[];
  activeReferenceId: string | null;
  onSelect: (id: string) => void;
  emptyMessage?: string;
}) {
  if (!references.length) {
    return (
      <div className="writing-studio-reference-group">
        <div className="writing-studio-reference-group-title">{title} (0)</div>
        <div className="text-xs text-muted">{emptyMessage ?? 'No saved documents yet.'}</div>
      </div>
    );
  }

  return (
    <div className="writing-studio-reference-group">
      <div className="writing-studio-reference-group-title">{title} ({references.length})</div>
      <div className="writing-studio-reference-group-list">
        {references.map((reference) => {
          const active = reference.id === activeReferenceId;
          return (
            <button
              key={reference.id}
              type="button"
              className={`writing-studio-reference-item ${active ? 'is-active' : ''}`}
              onClick={() => onSelect(reference.id)}
              data-testid={`reference-item-${reference.id}`}
            >
              <span className="writing-studio-reference-item-title">{reference.label}</span>
              <span className="writing-studio-reference-item-subtitle">{reference.subtitle}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

export function WorkstationPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const queryClient = useQueryClient();
  const addToast = useAppStore((state) => state.addToast);
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();
  const { draftDependencySurface } = useProjectHandoffState(currentProjectId);

  // Governed content: compact writing cues injected as read-only references.
  const { bundles: governedBundles } = useGovernedContent();
  const governedCueReferences = useMemo<WritingStudioReferenceItem[]>(() => {
    const cues = extractWritingCues(governedBundles.writing_studio);
    return cues.map((cue) => ({
      id: `governed-cue-${cue.assetId}`,
      collection: 'governed_cue',
      label: cue.label,
      subtitle: 'Governed writing support',
      preview: cue.reminders.join('\n'),
      readOnly: true as const,
    }));
  }, [governedBundles.writing_studio]);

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

  const packets = useMemo(() => packetsQuery.data?.packets ?? [], [packetsQuery.data?.packets]);
  const chaptersQuery = useQuery({
    queryKey: ['writing-studio-chapters', currentProjectId],
    queryFn: () => getWritingStudioChapters({ projectId: currentProjectId ?? '' }),
    enabled: hasProject,
  });
  const chapters = useMemo(() => chaptersQuery.data?.chapters ?? [], [chaptersQuery.data?.chapters]);
  const [selectedChapterId, setSelectedChapterId] = useState<string | null>(null);
  const [showReferencePane, setShowReferencePane] = useState(true);
  const [selectedReferenceId, setSelectedReferenceId] = useState<string | null>(null);
  const [deepLinkError, setDeepLinkError] = useState<string | null>(null);

  const selectedChapter = chapters.find((chapter) => chapter.chapter_id === selectedChapterId) ?? null;
  const deepLinkedChapterId = searchParams.get('chapter_id');
  const deepLinkedPacketId = searchParams.get('packet_id');
  const deepLinkedArtifactId = searchParams.get('artifact_id');
  const requestedDeepLinkId = deepLinkedChapterId ?? deepLinkedPacketId ?? deepLinkedArtifactId;
  const requestedDeepLinkType = deepLinkedChapterId
    ? 'chapter_id'
    : deepLinkedPacketId
      ? 'packet_id'
      : deepLinkedArtifactId
        ? 'artifact_id'
        : null;

  const childDocsByType = useMemo(() => {
    const map = new Map<string, Record<string, unknown>>();
    for (const doc of childDocsQuery.data?.documents ?? []) {
      const type = (doc.document_type as string | undefined)
        ?? ((doc.metadata as Record<string, unknown> | undefined)?.type as string | undefined);
      if (type) map.set(type, doc);
    }
    return map;
  }, [childDocsQuery.data?.documents]);

  const legacyBlueprintArtifactIds = useMemo(() => {
    const ids = new Map<string, string>();
    (artifactsQuery.data?.artifacts ?? []).forEach((artifact) => {
      if (!artifact.type || ids.has(artifact.type)) return;
      if ([
        'structure_model',
        'character_map',
        'relationship_map',
        'world_rules',
        'scene_plan',
        'planning_notes',
        'revision_log',
      ].includes(artifact.type)) {
        ids.set(artifact.type, artifact.artifact_id);
      }
    });
    return ids;
  }, [artifactsQuery.data?.artifacts]);

  const legacyBlueprintEntries = useMemo(
    () => [...legacyBlueprintArtifactIds.entries()],
    [legacyBlueprintArtifactIds],
  );
  const hasLegacyBlueprintArtifacts = legacyBlueprintEntries.length > 0;

  const legacyBlueprintQueries = useQueries({
    queries: legacyBlueprintEntries.map(([artifactType, artifactId]) => ({
      queryKey: ['writing-studio-legacy-artifact-detail', artifactType, artifactId],
      queryFn: () => getArtifactDetail(artifactId),
      enabled: hasLegacyBlueprintArtifacts,
    })),
  });
  const legacyBlueprintQueriesLoading = legacyBlueprintQueries.some((query) => query.isLoading);
  const legacyBlueprintQueriesError = legacyBlueprintQueries.some((query) => query.isError);

  const legacyBlueprintArtifactsByType = useMemo(() => {
    const map = new Map<string, Record<string, unknown>>();
    legacyBlueprintQueries.forEach((query, index) => {
      const entry = legacyBlueprintEntries[index];
      if (!entry || !query.data?.artifact) return;
      map.set(entry[0], query.data.artifact as Record<string, unknown>);
    });
    return map;
  }, [legacyBlueprintEntries, legacyBlueprintQueries]);

  const legacyBlueprintFallbacks = useMemo(
    () => buildLegacyBlueprintSectionFallbacks({
      specDetail: specDetailQuery.data?.artifact as Record<string, unknown> | undefined,
      legacyArtifactsByType: legacyBlueprintArtifactsByType,
    }),
    [legacyBlueprintArtifactsByType, specDetailQuery.data?.artifact],
  );
  const hasRecoveredBlueprintContext = Boolean(specArtifact) || legacyBlueprintFallbacks.size > 0;

  const queryFailures = [
    packetsQuery.isError ? { label: 'chapter packets', retry: () => packetsQuery.refetch() } : null,
    chaptersQuery.isError ? { label: 'chapter drafts', retry: () => chaptersQuery.refetch() } : null,
    planningQuery.isError ? { label: 'planning materials', retry: () => planningQuery.refetch() } : null,
    childDocsQuery.isError ? { label: 'Blueprint references', retry: () => childDocsQuery.refetch() } : null,
    artifactsQuery.isError ? { label: 'Blueprint status', retry: () => artifactsQuery.refetch() } : null,
    specArtifact && specDetailQuery.isError ? { label: 'Blueprint details', retry: () => specDetailQuery.refetch() } : null,
    hasLegacyBlueprintArtifacts && legacyBlueprintQueriesError
      ? {
          label: 'legacy Blueprint references',
          retry: () => Promise.all(legacyBlueprintQueries.map((query) => query.refetch())),
        }
      : null,
  ].filter(Boolean) as QueryFailure[];

  const retryFailedQueries = () => {
    queryFailures.forEach((failure) => failure.retry());
  };

  const blueprintReferences = useMemo(() => buildBlueprintSectionReferences({
    specDetail: specDetailQuery.data?.artifact as Record<string, unknown> | undefined,
    childDocsByType,
    legacyFallbacks: legacyBlueprintFallbacks,
  }), [childDocsByType, legacyBlueprintFallbacks, specDetailQuery.data?.artifact]);

  const planningReferences = useMemo(() => buildPlanningDocumentReferences({
    planning: planningQuery.data,
    packets,
    activeChapterNumber: selectedChapter?.chapter_number ?? null,
  }), [packets, planningQuery.data, selectedChapter?.chapter_number]);

  const referenceItems = useMemo(
    () => [...blueprintReferences, ...governedCueReferences, ...planningReferences],
    [blueprintReferences, governedCueReferences, planningReferences],
  );
  const defaultReferenceId = selectedChapter
    ? planningReferences[0]?.id ?? blueprintReferences[0]?.id ?? governedCueReferences[0]?.id ?? null
    : referenceItems[0]?.id ?? null;

  const activeReferenceId = selectedReferenceId && referenceItems.some((item) => item.id === selectedReferenceId)
    ? selectedReferenceId
    : defaultReferenceId;
  const selectedReference = referenceItems.find((item) => item.id === activeReferenceId) ?? null;
  const selectedReferenceOwnerPath = selectedReference?.collection === 'blueprint'
    ? buildProjectPath('/blueprint', currentProjectId, { reference: selectedReference.id })
    : selectedReference?.collection === 'planning'
      ? buildProjectPath('/planning', currentProjectId, { reference: selectedReference.id })
      : null;

  const saveMutation = useMutation({
    mutationFn: ({ content }: { content: string; source: 'manual' | 'autosave' }) => {
      if (!selectedChapter || !currentProjectId) throw new Error('Select a chapter first.');
      return saveWritingStudioChapter(
        selectedChapter.chapter_id,
        { prose: content, note: 'Chapter prose updated in Writing Studio.' },
        currentProjectId,
      );
    },
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['writing-studio-packets', currentProjectId] });
      queryClient.invalidateQueries({ queryKey: ['writing-studio-chapters', currentProjectId] });
      if (variables.source === 'manual') addToast('Chapter prose saved.', 'success');
    },
    onError: (error: Error, variables) => {
      if (variables.source === 'manual') addToast(describeApiError(error, error.message), 'error');
    },
  });
  const revertMutation = useMutation({
    mutationFn: ({ chapterId, versionId }: { chapterId: string; versionId: string }) => {
      if (!currentProjectId) throw new Error('Project is not selected.');
      return revertWritingStudioChapter(
        chapterId,
        { version_id: versionId, note: `Reverted to ${versionId} in Writing Studio.` },
        currentProjectId,
      );
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['writing-studio-packets', currentProjectId] });
      queryClient.invalidateQueries({ queryKey: ['writing-studio-chapters', currentProjectId] });
      addToast('Chapter reverted to selected version.', 'success');
    },
    onError: (error: Error) => addToast(describeApiError(error, error.message), 'error'),
  });

  useEffect(() => {
    if (!requestedDeepLinkType || !requestedDeepLinkId || chapters.length === 0) return;
    const packetByPacketId = new Map(
      packets
        .filter((packet) => typeof packet.packet_id === 'string' && packet.packet_id)
        .map((packet) => [packet.packet_id, packet]),
    );
    const packetByArtifactId = new Map(
      packets
        .filter((packet) => typeof packet.artifact_id === 'string' && packet.artifact_id)
        .map((packet) => [packet.artifact_id, packet]),
    );

    const target = requestedDeepLinkType === 'chapter_id'
      ? chapters.find((chapter) => chapter.chapter_id === requestedDeepLinkId)
      : requestedDeepLinkType === 'packet_id'
        ? chapters.find((chapter) => chapter.packet_id === requestedDeepLinkId)
          ?? (() => {
            const packet = packetByPacketId.get(requestedDeepLinkId);
            return packet ? chapters.find((chapter) => chapter.chapter_id === packet.chapter_id) : undefined;
          })()
        : (() => {
          const packet = packetByArtifactId.get(requestedDeepLinkId);
          if (!packet) return undefined;
          return chapters.find((chapter) => chapter.chapter_id === packet.chapter_id);
        })();

    if (!target) {
      setDeepLinkError(
        `Writing Studio could not resolve ${requestedDeepLinkType} "${requestedDeepLinkId}" to a chapter in this project.`,
      );
      return;
    }

    setSelectedChapterId(target.chapter_id);
    setDeepLinkError(null);
    const next = new URLSearchParams(searchParams);
    next.delete('chapter_id');
    next.delete('packet_id');
    next.delete('artifact_id');
    setSearchParams(next, { replace: true });
  }, [chapters, packets, requestedDeepLinkId, requestedDeepLinkType, searchParams, setSearchParams]);

  const clearDeepLink = useCallback(() => {
    const next = new URLSearchParams(searchParams);
    next.delete('chapter_id');
    next.delete('packet_id');
    next.delete('artifact_id');
    setSearchParams(next, { replace: true });
    setDeepLinkError(null);
  }, [searchParams, setSearchParams]);

  if (
    resolution === 'resolving'
    || packetsQuery.isLoading
    || chaptersQuery.isLoading
    || planningQuery.isLoading
    || childDocsQuery.isLoading
    || artifactsQuery.isLoading
    || (!!specArtifact && specDetailQuery.isLoading)
    || legacyBlueprintQueriesLoading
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
        detail={`Retry to restore: ${failedLabels || 'legacy Blueprint references'}. Writing Studio stays blocked until that context is restored.`}
        action={{ label: 'Retry', onClick: retryFailedQueries }}
      />
    );
  }

  if (!hasRecoveredBlueprintContext) {
    return (
      <EmptyState
        variant="error"
        title="Blueprint is required before Writing Studio can open"
        message="Writing Studio writes chapter prose downstream of Blueprint and Planning Studio."
        detail="Complete or restore Blueprint first, then return to Writing Studio."
        action={{ label: 'Open Blueprint', onClick: () => navigate(buildProjectPath('/blueprint', currentProjectId)) }}
      />
    );
  }

  const specLocked = specArtifact ? specArtifact.lock_status === 'locked' : true;

  return (
    <div data-testid="writing-studio-page">
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Writing Studio</h1>
            <Badge
              label={`Blueprint ${formatSpecLockLabel(specLocked).toLowerCase()}`}
              variant={specLocked ? 'success' : 'warning'}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            Writing Studio edits chapter prose only. Blueprint, Planning, and governed writing cues stay read-only here.
          </p>
        </div>
        <button
          className="btn btn-secondary btn-sm"
          type="button"
          onClick={() => setShowReferencePane((current) => !current)}
          data-testid="writing-studio-reference-toggle"
        >
          {showReferencePane ? 'Hide references' : 'Show references'}
        </button>
      </div>
      {deepLinkError ? (
        <div className="card" role="alert" data-testid="writing-studio-deeplink-error" style={{ marginBottom: '0.75rem' }}>
          <div className="card-body" style={{ display: 'flex', justifyContent: 'space-between', gap: '0.75rem', alignItems: 'center' }}>
            <span className="text-sm">{deepLinkError}</span>
            <button className="btn btn-ghost btn-sm" type="button" onClick={clearDeepLink}>
              Clear deep-link
            </button>
          </div>
        </div>
      ) : null}

      {chapters.length === 0 ? (
        (() => {
          const dependencyPath = draftDependencySurface.surface === 'blueprint'
            ? buildProjectPath('/blueprint', currentProjectId)
            : buildProjectPath('/planning', currentProjectId);
          const dependencyLabel = draftDependencySurface.surface === 'blueprint'
            ? 'Open Blueprint'
            : 'Open Planning Studio';
          return (
        <EmptyState
          title="No chapters ready yet"
          message="Planning Studio prepares chapter packets before Writing Studio can open chapter prose."
          detail="Initialize or complete planning documents first, then return here to write chapter prose."
          action={{
            label: dependencyLabel,
            onClick: () => navigate(dependencyPath),
          }}
        />
          );
        })()
      ) : (
        <Group orientation="horizontal" style={{ minHeight: '70vh' }}>
          <Panel defaultSize={showReferencePane ? 50 : 100} minSize={30}>
            <div className="card" style={{ minHeight: '70vh' }}>
              <div className="card-header">
                <h3 className="card-title">{selectedChapter ? selectedChapter.title : 'Chapters'}</h3>
                <span className="text-xs text-muted">
                  {selectedChapter ? `Chapter ${selectedChapter.chapter_number}` : `${chapters.length} chapters ready to draft`}
                </span>
              </div>
              <div className="card-body">
                {!selectedChapter ? (
                  <div className="writing-studio-chapter-list" data-testid="writing-studio-chapter-list">
                    {chapters.map((chapter) => {
                      const proseWords = countWordsFromHtml(chapter.prose ?? '');
                      const draftingState = formatChapterState(chapter.chapter_state);
                      return (
                      <button
                        key={chapter.chapter_id}
                        type="button"
                        className="writing-studio-chapter-row"
                        onClick={() => {
                          setSelectedChapterId(chapter.chapter_id);
                          setSelectedReferenceId(null);
                        }}
                        data-testid={`writing-studio-open-${chapter.chapter_id}`}
                        aria-label={`Open Chapter ${chapter.chapter_number}: ${chapter.title}`}
                      >
                        <span className="writing-studio-chapter-row-main">
                          <span className="writing-studio-chapter-label">Chapter {chapter.chapter_number}</span>
                          <span className="writing-studio-chapter-title">{chapter.title}</span>
                          <span className="writing-studio-chapter-signals">
                            <span className="writing-studio-signal-chip" data-testid={`writing-studio-signal-state-${chapter.chapter_id}`}>
                              {draftingState}
                            </span>
                            <span className="writing-studio-signal-chip" data-testid={`writing-studio-signal-words-${chapter.chapter_id}`}>
                              {proseWords} words
                            </span>
                          </span>
                        </span>
                        <span className="writing-studio-chapter-row-action" aria-hidden="true">Open</span>
                      </button>
                      );
                    })}
                  </div>
                ) : (
                    <ChapterEditorPanel
                      key={selectedChapter.chapter_id}
                      chapter={selectedChapter}
                      projectId={currentProjectId ?? ''}
                      onClose={() => {
                        setSelectedChapterId(null);
                        setSelectedReferenceId(null);
                      }}
                      onSave={(content, source) => saveMutation.mutateAsync({ content, source })}
                      onRevert={(versionId) =>
                        revertMutation.mutateAsync({ chapterId: selectedChapter.chapter_id, versionId })}
                    />
                )}
              </div>
            </div>
          </Panel>

          {showReferencePane ? (
            <>
              <Separator className="ws-panel-resize-handle" />
              <Panel defaultSize={50} minSize={22}>
                <div className="card" style={{ minHeight: '70vh' }} data-testid="writing-studio-reference-pane">
                  <div className="card-header">
                    <h3 className="card-title">Read-only references</h3>
                    <span className="text-xs text-muted">Blueprint, Planning, and writing cues stay reference-only in this workspace</span>
                  </div>
                  <div className="card-body writing-studio-reference-layout">
                    <div className="writing-studio-reference-selector">
                      <ReferenceSelectorGroup
                        title={REFERENCE_COLLECTION_LABELS.blueprint}
                        references={blueprintReferences}
                        activeReferenceId={activeReferenceId}
                        onSelect={setSelectedReferenceId}
                        emptyMessage="No Blueprint excerpts yet. Add section detail in Blueprint when you need reference context here."
                      />
                      <ReferenceSelectorGroup
                        title={REFERENCE_COLLECTION_LABELS.planning}
                        references={planningReferences}
                        activeReferenceId={activeReferenceId}
                        onSelect={setSelectedReferenceId}
                      />
                      <ReferenceSelectorGroup
                        title="Writing Cues"
                        references={governedCueReferences}
                        activeReferenceId={activeReferenceId}
                        onSelect={setSelectedReferenceId}
                        emptyMessage="No governed writing cues are available right now."
                      />
                    </div>

                    <div className="writing-studio-reference-preview" data-testid="writing-studio-reference-preview">
                      {referenceItems.length === 0 ? (
                        <div className="text-sm text-muted">
                          No read-only references are available yet. Continue chapter prose drafting, then return to Blueprint or Planning Studio to add supporting context.
                        </div>
                      ) : selectedReference ? (
                        <>
                          <div className="text-xs text-muted">{selectedReference.subtitle}</div>
                          <div style={{ fontWeight: 600, margin: '0.35rem 0 0.5rem' }}>{selectedReference.label}</div>
                          <div className="text-xs text-muted" data-testid="writing-studio-reference-ownership" style={{ marginBottom: '0.75rem' }}>
                            {selectedReference.collection === 'blueprint'
                              ? 'From Blueprint. Update it there when needed.'
                              : selectedReference.collection === 'planning'
                                ? 'From Planning Studio. Update it there when needed.'
                                : 'From governed writing cues. Review it here while chapter prose stays the editable source of truth.'}
                          </div>
                          {selectedReferenceOwnerPath ? (
                            <button
                              type="button"
                              className="btn btn-ghost btn-sm"
                              onClick={() => navigate(selectedReferenceOwnerPath)}
                              style={{ marginBottom: '0.75rem' }}
                            >
                              Open in owning surface
                            </button>
                          ) : null}
                          <div className="writing-studio-reference-preview-content">
                            {(selectedReference.preview.trim()
                              ? selectedReference.preview.trim().split('\n').map((line, index) => (
                                <p
                                  key={`${selectedReference.id}-line-${index}`}
                                  className={line.endsWith(':') ? 'writing-studio-reference-subheading' : ''}
                                >
                                  {line}
                                </p>
                              ))
                              : <p>This reference has no saved content yet. Continue drafting with chapter context, or add details in the owning surface.</p>)}
                          </div>
                        </>
                      ) : (
                        <div className="text-sm text-muted">Select a Blueprint Section, Planning Document, or Writing Cue to review beside the active chapter. Editing stays in the owning surface.</div>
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
