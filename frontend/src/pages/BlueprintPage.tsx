import { useCallback, useMemo, useState } from 'react';
import { useMutation, useQueries, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  getArtifacts,
  getArtifactDetail,
  listChildDocuments,
  provisionProjectBlueprint,
  saveArtifact,
  saveChildDocument,
} from '../api/client';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { useAppStore } from '../store/appStore';
import { buildChildDocumentPayload } from '../utils/childDocuments';
import { describeApiError } from '../utils/apiErrors';
import { formatPersistenceMode, formatSpecLockLabel } from '../utils/displayLabels';
import { getBlueprintSectionState, type BlueprintSectionState } from '../utils/blueprintCompletion';
import { buildLegacyBlueprintSectionFallbacks } from '../utils/legacyBlueprintFallbacks';
import { useGovernedContent } from '../hooks/useGovernedContentContext';
import { extractBlueprintScaffolds } from '../hooks/useGovernedContent';
import type { ChildDocumentType } from '../types/api';
import { CHILD_DOCUMENT_LABELS } from '../types/api';
import { ChildDocSummary } from '../components/blueprint/ChildDocSummary';
import { BlueprintSectionModal } from '../components/blueprint/BlueprintSectionModal';
import {
  BLUEPRINT_SECTIONS,
  type BlueprintSectionDef,
} from '../config/blueprintSections';
import { BOOK_DESIGN_EDIT_GROUPS, getFieldFromArtifact } from '../components/blueprint/BookDesignFields';
import { BLUEPRINT_SECTION_ICONS } from '../lib/icons/uiIcons';

function getSectionBadgeProps(
  state: BlueprintSectionState,
): { label: string; variant: 'neutral' | 'info' | 'success' } {
  if (state === 'complete') return { label: 'Complete', variant: 'success' };
  if (state === 'in_progress') return { label: 'In progress', variant: 'info' };
  return { label: 'Not started', variant: 'neutral' };
}

function describeSectionState(state: BlueprintSectionState, locked: boolean): string {
  if (locked) {
    if (state === 'complete') return 'Locked with complete guidance for downstream planning and drafting.';
    if (state === 'in_progress') return 'Locked with partial guidance recorded for this section.';
    return 'Locked, but no section guidance is recorded yet.';
  }
  if (state === 'complete') return 'Section guidance is captured and ready for downstream planning.';
  if (state === 'in_progress') return 'Section guidance is started. Continue shaping this part of the book design.';
  return 'Section guidance has not been captured yet.';
}

/** Fallback section focus used only when the governed blueprint bundle is unavailable. */
const SECTION_FOCUS_FALLBACK: Record<string, string[]> = {
  premise_positioning: ['Promise and hook', 'Reader and market fit'],
  story_structure: ['Turning-point path', 'Escalation shape'],
  cast: ['Character roles', 'Conflict dynamics'],
  world_setting: ['World rules', 'Continuity anchors'],
  chapter_spine: ['Chapter progression', 'Narrative momentum'],
  style_editorial_intent: ['Voice and tone', 'Editorial non-negotiables'],
  revision_guardrails: ['Preserve-on-revision list', 'High-risk drift points'],
};

// The governed asset uses "world_continuity" but Blueprint's section key is "world_setting".
const GOVERNED_SCAFFOLD_TO_SECTION_KEY: Record<string, string> = {
  world_continuity: 'world_setting',
};

/**
 * Build section focus map from governed blueprint scaffolds.
 * When governed scaffolds are available they are the authoritative source.
 * Falls back to SECTION_FOCUS_FALLBACK only when the governed bundle is absent
 * (degraded mode), logged via GovernedContentProvider's error state.
 */
function buildSectionFocus(
  governedScaffolds: ReturnType<typeof extractBlueprintScaffolds>,
): Record<string, string[]> {
  if (governedScaffolds.length === 0) return SECTION_FOCUS_FALLBACK;
  const governed: Record<string, string[]> = {};
  for (const scaffold of governedScaffolds) {
    const sectionKey = GOVERNED_SCAFFOLD_TO_SECTION_KEY[scaffold.assetId] ?? scaffold.assetId;
    if (scaffold.fieldGroupLabels.length > 0) {
      governed[sectionKey] = scaffold.fieldGroupLabels.slice(0, 2);
    }
  }
  // Governed overrides fallback for matching section keys; fallback fills gaps.
  return { ...SECTION_FOCUS_FALLBACK, ...governed };
}

interface SpecFieldsSummaryProps {
  specDetail: Record<string, unknown> | undefined;
  groups?: readonly string[];
}

function SpecFieldsSummary({ specDetail, groups }: SpecFieldsSummaryProps) {
  if (!specDetail) return null;
  const visibleFields = BOOK_DESIGN_EDIT_GROUPS
    .filter((group) => !groups || groups.includes(group.label))
    .flatMap((group) => group.fields)
    .map((field) => ({ label: field.label, value: getFieldFromArtifact(specDetail, field.key) }))
    .filter((field) => field.value);

  if (visibleFields.length === 0) return null;

  const featured = visibleFields.slice(0, 4);

  return (
    <div className="blueprint-section-body-text">
      {featured.map((field, index) => (
        <div
          key={`${field.label}-${index}`}
          style={index === 0 ? { fontWeight: 600, color: 'var(--color-text)', marginBottom: 2 } : { marginTop: 3, opacity: 0.85 }}
        >
          {index === 0 ? field.value : `${field.label}: ${field.value}`}
        </div>
      ))}
    </div>
  );
}

function getChildDocForSection(
  section: BlueprintSectionDef,
  childDocByType: Map<string, Record<string, unknown>>,
): Record<string, unknown> | undefined {
  if (section.persistence.type === 'child_document' || section.persistence.type === 'composite') {
    return childDocByType.get(section.persistence.childDocType);
  }
  return undefined;
}

function LegacySectionSummary({ preview }: { preview: string }) {
  const lines = preview
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .slice(0, 4);

  if (!lines.length) return null;

  return (
    <div className="blueprint-section-body-text">
      {lines.map((line, index) => (
        <div
          key={`${line}-${index}`}
          style={index === 0 ? { fontWeight: 600, color: 'var(--color-text)', marginBottom: 2 } : { marginTop: 3, opacity: 0.85 }}
        >
          {line}
        </div>
      ))}
    </div>
  );
}

export function BlueprintPage() {
  const queryClient = useQueryClient();
  const addToast = useAppStore((s) => s.addToast);
  const {
    currentProjectId,
    currentProjectTitle,
    currentProjectRecord,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();

  const {
    handoff,
    isExportReady,
    isSpecLocked,
    blueprintPersistence,
  } = useProjectHandoffState(currentProjectId);

  // Governed content: blueprint scaffolds drive section focus points.
  // Governed source is authoritative; fallback only activates in degraded mode.
  const { bundles: governedBundles } = useGovernedContent();
  const governedScaffolds = useMemo(
    () => extractBlueprintScaffolds(governedBundles.blueprint),
    [governedBundles.blueprint],
  );
  const sectionFocus = useMemo(
    () => buildSectionFocus(governedScaffolds),
    [governedScaffolds],
  );


  const artifactsQuery = useQuery({
    queryKey: ['blueprint-artifacts', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const specArtifact = useMemo(
    () => (artifactsQuery.data?.artifacts ?? []).find((a) => a.type === 'novel_spec') ?? null,
    [artifactsQuery.data?.artifacts],
  );

  const specDetailQuery = useQuery({
    queryKey: ['blueprint-spec-detail', specArtifact?.artifact_id],
    queryFn: () => getArtifactDetail(specArtifact!.artifact_id),
    enabled: !!specArtifact,
  });

  const specDetail = specDetailQuery.data?.artifact as Record<string, unknown> | undefined;

  const childDocsQuery = useQuery({
    queryKey: ['blueprint-child-docs', currentProjectId],
    queryFn: () => listChildDocuments(currentProjectId!),
    enabled: hasProject,
  });

  const childDocByType = useMemo(() => {
    const docs = childDocsQuery.data?.documents ?? [];
    const map = new Map<string, Record<string, unknown>>();
    docs.forEach((doc) => {
      const docType =
        (doc['document_type'] as string | undefined) ??
        ((doc['metadata'] as Record<string, unknown> | undefined)?.['type'] as string | undefined);
      if (docType) map.set(docType, doc);
    });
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
      queryKey: ['blueprint-legacy-artifact-detail', artifactType, artifactId],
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
      specDetail,
      legacyArtifactsByType: legacyBlueprintArtifactsByType,
    }),
    [legacyBlueprintArtifactsByType, specDetail],
  );

  const [openSectionKey, setOpenSectionKey] = useState<string | null>(null);
  const openSection = useCallback((key: string) => setOpenSectionKey(key), []);
  const closeSection = useCallback(() => setOpenSectionKey(null), []);

  const openSectionDef = useMemo(
    () => BLUEPRINT_SECTIONS.find((s) => s.key === openSectionKey) ?? null,
    [openSectionKey],
  );

  const saveSpecMutation = useMutation({
    mutationFn: (mergedPayload: Record<string, unknown>) => {
      if (!specArtifact) throw new Error('No Blueprint artifact to save.');
      return saveArtifact(specArtifact.artifact_id, {
        payload: mergedPayload,
        editor: 'blueprint-section',
        create_revision: false,
      });
    },
  });

  const saveChildDocMutation = useMutation({
    mutationFn: ({
      childDocType,
      draft,
    }: {
      childDocType: ChildDocumentType;
      draft: Record<string, unknown>;
    }) => {
      if (!currentProjectId) throw new Error('No project selected.');
      if (!specArtifact?.artifact_id) throw new Error('Create a Blueprint first.');
      const body = buildChildDocumentPayload({
        docType: childDocType,
        draft,
        parentBlueprintId: specArtifact.artifact_id,
        projectRecord: currentProjectRecord,
      });
      return saveChildDocument(currentProjectId, childDocType, body);
    },
  });

  const isSaving = saveSpecMutation.isPending || saveChildDocMutation.isPending;
  const provisionBlueprintMutation = useMutation({
    mutationFn: () => {
      if (!currentProjectId) throw new Error('No project selected.');
      return provisionProjectBlueprint(currentProjectId);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['blueprint-artifacts', currentProjectId] });
      queryClient.invalidateQueries({ queryKey: ['project-handoff-state', currentProjectId] });
      addToast('Blueprint created. Start filling sections when you are ready.', 'success');
    },
    onError: (error: Error) => {
      addToast(describeApiError(error, `Failed to create Blueprint: ${error.message}`), 'error');
    },
  });

  const handleSaveSpecFields = useCallback(
    async (mergedPayload: Record<string, unknown>) => {
      try {
        await saveSpecMutation.mutateAsync(mergedPayload);
        closeSection();
        queryClient.invalidateQueries({ queryKey: ['blueprint-spec-detail'] });
        queryClient.invalidateQueries({ queryKey: ['blueprint-artifacts'] });
        addToast('Book Design saved.', 'success');
      } catch (error) {
        const typedError = error instanceof Error ? error : new Error('Unknown save failure.');
        addToast(describeApiError(typedError, `Failed to save: ${typedError.message}`), 'error');
      }
    },
    [addToast, closeSection, queryClient, saveSpecMutation],
  );

  const handleSaveChildDoc = useCallback(
    async (draft: Record<string, unknown>) => {
      if (!openSectionDef || openSectionDef.persistence.type !== 'child_document') return;
      try {
        const childDocType = openSectionDef.persistence.childDocType;
        await saveChildDocMutation.mutateAsync({ childDocType, draft });
        closeSection();
        queryClient.invalidateQueries({ queryKey: ['blueprint-child-docs', currentProjectId] });
        queryClient.invalidateQueries({ queryKey: ['blueprint-artifacts', currentProjectId] });
        addToast(`${CHILD_DOCUMENT_LABELS[childDocType] ?? 'Section'} saved.`, 'success');
      } catch (error) {
        const typedError = error instanceof Error ? error : new Error('Unknown save failure.');
        addToast(describeApiError(typedError, `Failed to save section: ${typedError.message}`), 'error');
      }
    },
    [addToast, closeSection, currentProjectId, openSectionDef, queryClient, saveChildDocMutation],
  );

  const handleSaveComposite = useCallback(
    async ({
      specPayload,
      childDocDraft,
    }: {
      specPayload: Record<string, unknown>;
      childDocDraft: Record<string, unknown>;
    }) => {
      if (!openSectionDef || openSectionDef.persistence.type !== 'composite') return;
      const { childDocType } = openSectionDef.persistence;
      try {
        await saveSpecMutation.mutateAsync(specPayload);
        await saveChildDocMutation.mutateAsync({ childDocType, draft: childDocDraft });
        closeSection();
        queryClient.invalidateQueries({ queryKey: ['blueprint-spec-detail'] });
        queryClient.invalidateQueries({ queryKey: ['blueprint-child-docs', currentProjectId] });
        queryClient.invalidateQueries({ queryKey: ['blueprint-artifacts', currentProjectId] });
        addToast(`${CHILD_DOCUMENT_LABELS[childDocType] ?? 'Section'} saved.`, 'success');
      } catch (error) {
        const typedError = error instanceof Error ? error : new Error('Unknown save failure.');
        addToast(
          describeApiError(
            typedError,
            `Composite save failed. Partial progress may exist; retry to complete section truth: ${typedError.message}`,
          ),
          'error',
        );
      }
    },
    [addToast, closeSection, currentProjectId, openSectionDef, queryClient, saveChildDocMutation, saveSpecMutation],
  );

  const sectionStatusFailures = {
    specFields: Boolean(specArtifact && specDetailQuery.isError),
    sectionDocuments: childDocsQuery.isError,
    legacyFallback: hasLegacyBlueprintArtifacts && legacyBlueprintQueriesError,
  };
  const hasSectionStatusFailure =
    sectionStatusFailures.specFields || sectionStatusFailures.sectionDocuments || sectionStatusFailures.legacyFallback;

  const sectionStates = useMemo(() => {
    return BLUEPRINT_SECTIONS.map((section) => {
      const childDoc = getChildDocForSection(section, childDocByType);
      const computed = getBlueprintSectionState(section, specArtifact, specDetail, childDoc);
      const fallback = legacyBlueprintFallbacks.get(section.key);
      return {
        section,
        state: computed === 'not_started' && fallback ? fallback.state : computed,
        hasLegacyFallback: Boolean(fallback),
      };
    });
  }, [childDocByType, legacyBlueprintFallbacks, specArtifact, specDetail]);
  const allNotStarted = sectionStates.every((entry) => entry.state === 'not_started');
  const hasLegacySignal = sectionStates.some((entry) => entry.hasLegacyFallback);
  const blueprintShellState: 'no_blueprint' | 'empty_shell' | 'started' = !specArtifact
    ? 'no_blueprint'
    : allNotStarted && !hasLegacySignal
      ? 'empty_shell'
      : 'started';
  const nextSection = sectionStates.find((entry) => entry.state === 'not_started')
    ?? sectionStates.find((entry) => entry.state === 'in_progress')
    ?? null;

  if (resolution === 'resolving') {
    return <LoadingSpinner message="Resolving project context…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Blueprint"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (artifactsQuery.isLoading) {
    return <LoadingSpinner message="Loading Blueprint…" />;
  }

  if (childDocsQuery.isLoading || (!!specArtifact && specDetailQuery.isLoading) || legacyBlueprintQueriesLoading) {
    return <LoadingSpinner message="Loading Blueprint section status…" />;
  }

  if (hasSectionStatusFailure) {
    return (
      <div className="blueprint-page">
        <div className="page-header">
          <div className="blueprint-header-stack">
            <h1 className="page-title">Blueprint</h1>
            <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          </div>
        </div>
        <div className="card mb-4" data-testid="blueprint-section-status-error">
          <div className="card-header">
            <h3 className="card-title">Section status is temporarily unavailable</h3>
          </div>
          <div className="card-body">
            <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
              We couldn’t load the latest Blueprint section details. Retry to confirm section truth before reviewing decisions.
            </p>
            <ul className="text-xs text-muted" style={{ marginTop: 0, marginBottom: '0.75rem', paddingLeft: '1rem' }}>
              {sectionStatusFailures.specFields ? <li>Blueprint fields source failed.</li> : null}
              {sectionStatusFailures.sectionDocuments ? <li>Section document source failed.</li> : null}
              {sectionStatusFailures.legacyFallback ? <li>Legacy fallback source failed.</li> : null}
            </ul>
            <div className="flex gap-2 flex-wrap">
              <button className="btn btn-secondary btn-sm" onClick={() => specDetailQuery.refetch()} disabled={!specArtifact}>
                Retry Blueprint fields
              </button>
              <button className="btn btn-secondary btn-sm" onClick={() => childDocsQuery.refetch()}>
                Retry section documents
              </button>
              {hasLegacyBlueprintArtifacts && (
                <button
                  className="btn btn-secondary btn-sm"
                  onClick={() => Promise.all(legacyBlueprintQueries.map((query) => query.refetch()))}
                >
                  Retry legacy Blueprint references
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  const blueprintPersistenceState = formatPersistenceMode(blueprintPersistence);
  const blueprintHeaderStatus = isSpecLocked
    ? 'Locked · Blueprint decisions are preserved and available for read-only review.'
    : `${formatSpecLockLabel(isSpecLocked)} · Continue shaping the governing design for this book.`;
  const showBlueprintGuidance = !isSpecLocked && (
    (handoff?.draft_blockers?.length ?? 0) > 0 || handoff?.draft_ready === false
  );

  return (
    <div className="blueprint-page">
      <div className="page-header">
        <div className="blueprint-header-stack">
          <h1 className="page-title">Blueprint</h1>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-xs text-muted">
            {blueprintHeaderStatus}
          </p>
          <p className="text-xs text-muted">
            Persistence: {blueprintPersistenceState.label}. {blueprintPersistenceState.description}
          </p>
        </div>
      </div>

      <ModeAwareGuidance
        showGuidance={showBlueprintGuidance}
        showReadiness={!isSpecLocked}
        draftingReady={handoff?.draft_ready ?? undefined}
        blockers={handoff?.draft_blockers ?? []}
      />

      {blueprintShellState === 'no_blueprint' && !hasLegacyBlueprintArtifacts && (
        <div className="card mb-4" data-testid="blueprint-fresh-state">
          <div className="card-body">
            <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
              <div className="card stat-card">
                <div className="stat-card-label">Project</div>
                <div className="stat-card-value" style={{ fontSize: '0.95rem' }}>
                  {currentProjectTitle ?? currentProjectId}
                </div>
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Blueprint Status</div>
                <div className="stat-card-value" style={{ fontSize: '0.95rem' }}>Not yet created</div>
              </div>
            </div>
            <button
              className="btn btn-primary btn-sm"
              data-testid="blueprint-create-btn"
              onClick={() => provisionBlueprintMutation.mutate()}
              disabled={provisionBlueprintMutation.isPending}
            >
              {provisionBlueprintMutation.isPending ? 'Creating Blueprint…' : 'Create Blueprint'}
            </button>
          </div>
        </div>
      )}
      {blueprintShellState === 'empty_shell' ? (
        <div className="card mb-4" data-testid="blueprint-empty-shell-state">
          <div className="card-body">
            <p className="text-sm" style={{ marginTop: 0 }}>
              Blueprint shell is ready. Start section authoring now to establish governing design truth.
            </p>
            {nextSection ? (
              <button
                className="btn btn-primary btn-sm"
                type="button"
                data-testid={`blueprint-start-next-${nextSection.section.key}`}
                onClick={() => openSection(nextSection.section.key)}
              >
                Start here: {nextSection.section.label}
              </button>
            ) : null}
          </div>
        </div>
      ) : null}

      <div className="card mb-4" data-testid="blueprint-sections">
        <div className="card-header">
          <h3 className="card-title">Blueprint Sections</h3>
          <span className="text-xs text-muted">
            {isSpecLocked
              ? 'Blueprint is locked for writing, and each section remains available for review.'
              : 'Capture and refine the book-defining decisions each downstream surface depends on.'}
          </span>
        </div>
        {isExportReady && (
          <div style={{ padding: '0 1rem 0.5rem' }}>
            <Badge label="Export Ready" variant="success" />
          </div>
        )}
        <div className="card-body">
          {!specArtifact ? (
            <p className="text-xs text-muted" style={{ marginTop: 0 }}>
              Create Blueprint once to unlock section editing across all seven sections.
            </p>
          ) : null}
          {specArtifact && nextSection ? (
            <p className="text-xs text-muted" style={{ marginTop: 0 }}>
              Next best section: <strong>{nextSection.section.label}</strong>.
            </p>
          ) : null}
          <div className="blueprint-foundation-grid">
            {BLUEPRINT_SECTIONS.map((section) => (
              <SectionCard
                key={section.key}
                section={section}
                specArtifact={specArtifact}
                specDetail={specDetail}
                childDoc={getChildDocForSection(section, childDocByType)}
                specLocked={isSpecLocked}
                legacyFallback={legacyBlueprintFallbacks.get(section.key)}
                sectionFocus={sectionFocus}
                onOpen={openSection}
              />
            ))}
          </div>
        </div>
      </div>

      {openSectionDef && (
        <BlueprintSectionModal
          section={openSectionDef}
          isOpen={openSectionKey !== null}
          isSaving={isSaving}
          readOnly={isSpecLocked}
          specDetail={specDetail}
          onSaveSpecFields={handleSaveSpecFields}
          childDoc={getChildDocForSection(openSectionDef, childDocByType)}
          onSaveChildDoc={handleSaveChildDoc}
          onSaveComposite={handleSaveComposite}
          legacyFallbackPreview={legacyBlueprintFallbacks.get(openSectionDef.key)?.preview ?? null}
          onClose={closeSection}
        />
      )}
    </div>
  );
}

interface SectionCardProps {
  section: BlueprintSectionDef;
  specArtifact: { artifact_id: string } | null;
  specDetail: Record<string, unknown> | undefined;
  childDoc: Record<string, unknown> | undefined;
  specLocked: boolean;
  legacyFallback?: { preview: string; state: 'in_progress' };
  sectionFocus: Record<string, string[]>;
  onOpen: (key: string) => void;
}

function SectionCard({
  section,
  specArtifact,
  specDetail,
  childDoc,
  specLocked,
  legacyFallback,
  sectionFocus,
  onOpen,
}: SectionCardProps) {
  const SectionIcon = BLUEPRINT_SECTION_ICONS[section.icon];
  const isSpecFields = section.persistence.type === 'spec_fields';
  const isComposite = section.persistence.type === 'composite';
  const specGroups = section.persistence.type === 'spec_fields'
    ? section.persistence.groups
    : section.persistence.type === 'composite'
      ? section.persistence.specGroups
      : undefined;

  const computedState = getBlueprintSectionState(section, specArtifact, specDetail, childDoc);
  const state = computedState === 'not_started' && legacyFallback ? legacyFallback.state : computedState;
  const badge = getSectionBadgeProps(state);
  const needsBlueprint = !specArtifact && state === 'not_started';
  const focusPoints = sectionFocus[section.key] ?? [];
  const sectionStateSummary = describeSectionState(state, specLocked);

  return (
    <div
      className={`card blueprint-section-card${specLocked ? ' is-locked' : ''}`}
      data-testid={`blueprint-section-card-${section.key}`}
    >
      <div className="blueprint-section-card-header">
        <strong className="text-sm">
          <span aria-hidden="true" style={{ marginRight: 6, verticalAlign: 'text-bottom' }}><SectionIcon size={16} /></span>
          {section.label}
        </strong>
        <div className="flex gap-2">
          {legacyFallback ? <Badge label="Legacy fallback" variant="info" /> : null}
          <Badge label={badge.label} variant={badge.variant} />
        </div>
      </div>

      <div className="blueprint-section-focus-points">
        {focusPoints.map((point) => (
          <span key={point} className="blueprint-focus-chip">{point}</span>
        ))}
      </div>

      <p className="text-xs text-muted">
        {sectionStateSummary}
      </p>

      {isSpecFields ? (
        <SpecFieldsSummary specDetail={state !== 'not_started' ? specDetail : undefined} groups={specGroups} />
      ) : isComposite ? (
        <>
          <SpecFieldsSummary specDetail={specDetail} groups={specGroups} />
          {childDoc ? (
            <ChildDocSummary
              docType={section.persistence.childDocType}
              doc={childDoc}
            />
          ) : null}
        </>
      ) : childDoc ? (
        <ChildDocSummary
          docType={(section.persistence as Extract<typeof section.persistence, { type: 'child_document' }>).childDocType}
          doc={childDoc}
        />
      ) : (
        <p className="text-xs text-muted">
          {section.description}
        </p>
      )}

      {!childDoc && legacyFallback ? <LegacySectionSummary preview={legacyFallback.preview} /> : null}

      <div className="blueprint-section-card-footer">
        {needsBlueprint ? (
          <span className="text-xs text-muted">Blueprint required before section editing.</span>
        ) : specLocked ? (
          <button
            className="btn btn-secondary btn-sm"
            type="button"
            data-testid={`blueprint-open-section-${section.key}`}
            onClick={() => onOpen(section.key)}
          >
            Review section
          </button>
        ) : (
          <button
            className="btn btn-secondary btn-sm"
            data-testid={state === 'not_started' ? `blueprint-create-section-${section.key}` : `blueprint-open-section-${section.key}`}
            onClick={() => onOpen(section.key)}
          >
            {state === 'not_started' ? 'Create Section' : state === 'complete' ? 'Edit Section' : 'Continue Section'}
          </button>
        )}
      </div>
    </div>
  );
}
