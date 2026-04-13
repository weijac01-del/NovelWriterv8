/**
 * BlueprintPage
 *
 * Blueprint is the project's governing design surface — not a Writing Studio
 * document and not a normal binder document.
 *
 * This page renders the Blueprint Sections grid.  Each section is a
 * Blueprint-owned editable module backed either by the core spec artifact
 * (Book Design) or by a canonical child document.  All editing
 * happens in a full-screen Blueprint Section modal — never in Writing Studio
 * and never through an artifact detail route.
 */

import { useCallback, useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate } from 'react-router-dom';
import {
  getArtifacts,
  getArtifactDetail,
  listChildDocuments,
  saveArtifact,
  saveChildDocument,
} from '../api/client';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import ModeIndicator from '../components/shared/ModeIndicator';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { buildChildDocumentPayload } from '../utils/childDocuments';
import { buildProjectPath } from '../utils/projectRoutes';
import { describeApiError } from '../utils/apiErrors';
import { formatPersistenceMode, formatSpecLockLabel } from '../utils/displayLabels';
import type { ChildDocumentType } from '../types/api';
import { CHILD_DOCUMENT_LABELS } from '../types/api';
import { ChildDocSummary } from '../components/blueprint/ChildDocSummary';
import { BlueprintSectionModal } from '../components/blueprint/BlueprintSectionModal';
import {
  BLUEPRINT_SECTIONS,
  type BlueprintSectionDef,
} from '../config/blueprintSections';
import { BOOK_DESIGN_EDIT_GROUPS, getFieldFromArtifact } from '../components/blueprint/BookDesignFields';

/* ------------------------------------------------------------------ */
/*  Section state helpers                                               */
/* ------------------------------------------------------------------ */

type SectionState = 'not_started' | 'in_progress' | 'complete';

function hasValue(value: unknown): boolean {
  if (typeof value === 'string') return value.trim().length > 0;
  if (typeof value === 'number') return Number.isFinite(value) && value > 0;
  if (Array.isArray(value)) return value.some((item) => hasValue(item));
  if (value && typeof value === 'object') return Object.values(value as Record<string, unknown>).some((item) => hasValue(item));
  return false;
}

function countCompletedFields(values: unknown[]): number {
  return values.filter((value) => hasValue(value)).length;
}

function getSpecFieldsSectionState(
  specArtifact: { artifact_id: string } | null,
  specDetail: Record<string, unknown> | undefined,
  groups?: readonly string[],
): SectionState {
  if (!specArtifact) return 'not_started';
  if (!specDetail) return 'not_started';
  const values = BOOK_DESIGN_EDIT_GROUPS
    .filter((item) => !groups || groups.includes(item.label))
    .flatMap((group) => group.fields)
    .map((fieldDef) => getFieldFromArtifact(specDetail, fieldDef.key));
  const completedCount = countCompletedFields(values);
  if (completedCount === 0) return 'not_started';
  if (completedCount >= Math.max(1, values.length - 1)) return 'complete';
  for (const group of BOOK_DESIGN_EDIT_GROUPS.filter((item) => !groups || groups.includes(item.label))) {
    for (const fieldDef of group.fields) {
      if (getFieldFromArtifact(specDetail, fieldDef.key)) return 'in_progress';
    }
  }
  return 'not_started';
}

function getChildSectionState(sectionKey: string, childDoc: Record<string, unknown> | undefined): SectionState {
  if (!childDoc) return 'not_started';

  switch (sectionKey) {
    case 'story_structure': {
      const completed = countCompletedFields([
        childDoc.beat_model,
        childDoc.act_summaries,
        childDoc.midpoint_turn,
        childDoc.climax_design,
        childDoc.theme_statement,
      ]);
      return completed >= 4 ? 'complete' : completed > 0 ? 'in_progress' : 'not_started';
    }
    case 'cast': {
      const characters = Array.isArray(childDoc.characters) ? childDoc.characters : [];
      const completeCharacters = characters.filter((character) => countCompletedFields([
        (character as Record<string, unknown>).name,
        (character as Record<string, unknown>).role,
        (character as Record<string, unknown>).wants,
        (character as Record<string, unknown>).arc,
      ]) >= 3);
      if (completeCharacters.length >= 2) return 'complete';
      return characters.length > 0 ? 'in_progress' : 'not_started';
    }
    case 'world_setting': {
      const completed = countCompletedFields([
        childDoc.setting_overview,
        childDoc.locations,
        childDoc.rules,
        childDoc.world_rules,
      ]);
      return completed >= 3 ? 'complete' : completed > 0 ? 'in_progress' : 'not_started';
    }
    case 'chapter_spine': {
      const completed = countCompletedFields([
        childDoc.chapter_count,
        childDoc.chapter_targets,
        childDoc.pov_plan,
        childDoc.cliffhanger_cadence,
      ]);
      return completed >= 3 ? 'complete' : completed > 0 ? 'in_progress' : 'not_started';
    }
    case 'revision_guardrails': {
      const completed = countCompletedFields([
        childDoc.priorities,
        childDoc.non_regression_constraints,
      ]);
      return completed >= 2 ? 'complete' : completed > 0 ? 'in_progress' : 'not_started';
    }
    default:
      return hasValue(childDoc) ? 'in_progress' : 'not_started';
  }
}

function getCompositeSectionState(
  sectionKey: string,
  specArtifact: { artifact_id: string } | null,
  specDetail: Record<string, unknown> | undefined,
  childDoc: Record<string, unknown> | undefined,
  groups?: readonly string[],
): SectionState {
  const specState = getSpecFieldsSectionState(specArtifact, specDetail, groups);
  if (sectionKey === 'premise_positioning') {
    const completed = countCompletedFields([
      specDetail ? getFieldFromArtifact(specDetail, 'title') : '',
      specDetail ? getFieldFromArtifact(specDetail, 'premise') : '',
      specDetail ? getFieldFromArtifact(specDetail, 'logline') : '',
      specDetail ? getFieldFromArtifact(specDetail, 'hook') : '',
      specDetail ? getFieldFromArtifact(specDetail, 'thematic_promise') : '',
      childDoc?.genre,
      childDoc?.audience_segment,
      childDoc?.promise_statement,
      childDoc?.comps_shape,
    ]);
    if (completed >= 7) return 'complete';
  }
  if (specState === 'not_started' && !childDoc) return 'not_started';
  return specState === 'complete' && childDoc ? 'complete' : 'in_progress';
}

function getSectionBadgeProps(state: SectionState): { label: string; variant: 'neutral' | 'info' | 'success' } {
  if (state === 'complete') return { label: 'Complete', variant: 'success' };
  if (state === 'in_progress') return { label: 'In progress', variant: 'info' };
  return { label: 'Not started', variant: 'neutral' };
}

/* ------------------------------------------------------------------ */
/*  Section card — compact summary for view mode                       */
/* ------------------------------------------------------------------ */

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
    <div style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)', lineHeight: 1.5, marginBottom: 8 }}>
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

/* ------------------------------------------------------------------ */
/*  Page component                                                     */
/* ------------------------------------------------------------------ */

export function BlueprintPage() {
  const navigate = useNavigate();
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

  const modePolicy = useModeStore((s) => s.policy);
  const hiddenDocTypes = useMemo(
    () => new Set(modePolicy?.hidden_document_types ?? []),
    [modePolicy?.hidden_document_types],
  );

  /* ── Data queries ── */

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

  // Map child document type → full document record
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

  /* ── Modal open/close state ── */

  const [openSectionKey, setOpenSectionKey] = useState<string | null>(null);

  const openSection = useCallback((key: string) => setOpenSectionKey(key), []);
  const closeSection = useCallback(() => setOpenSectionKey(null), []);

  const openSectionDef = useMemo(
    () => BLUEPRINT_SECTIONS.find((s) => s.key === openSectionKey) ?? null,
    [openSectionKey],
  );

  /* ── Save mutations ── */

  const saveSpecMutation = useMutation({
    mutationFn: (mergedPayload: Record<string, unknown>) => {
      if (!specArtifact) throw new Error('No Blueprint artifact to save.');
      return saveArtifact(specArtifact.artifact_id, {
        payload: mergedPayload,
        editor: 'blueprint-section',
        create_revision: false,
      });
    },
    onSuccess: () => {
      closeSection();
      queryClient.invalidateQueries({ queryKey: ['blueprint-spec-detail'] });
      queryClient.invalidateQueries({ queryKey: ['blueprint-artifacts'] });
      addToast('Book Design saved.', 'success');
    },
    onError: (error: Error) => {
      addToast(describeApiError(error, `Failed to save: ${error.message}`), 'error');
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
    onSuccess: (_result, { childDocType }) => {
      closeSection();
      queryClient.invalidateQueries({ queryKey: ['blueprint-child-docs', currentProjectId] });
      queryClient.invalidateQueries({ queryKey: ['blueprint-artifacts', currentProjectId] });
      addToast(`${CHILD_DOCUMENT_LABELS[childDocType] ?? 'Section'} saved.`, 'success');
    },
    onError: (error: Error) => {
      addToast(describeApiError(error, `Failed to save section: ${error.message}`), 'error');
    },
  });

  const isSaving = saveSpecMutation.isPending || saveChildDocMutation.isPending;

  /* ── Save callbacks for modal ── */

  const handleSaveSpecFields = useCallback(
    (mergedPayload: Record<string, unknown>) => {
      saveSpecMutation.mutate(mergedPayload);
    },
    [saveSpecMutation],
  );

  const handleSaveChildDoc = useCallback(
    (draft: Record<string, unknown>) => {
      if (!openSectionDef || openSectionDef.persistence.type !== 'child_document') return;
      saveChildDocMutation.mutate({
        childDocType: openSectionDef.persistence.childDocType,
        draft,
      });
    },
    [openSectionDef, saveChildDocMutation],
  );

  const handleSaveComposite = useCallback(
    ({
      specPayload,
      childDocDraft,
    }: {
      specPayload: Record<string, unknown>;
      childDocDraft: Record<string, unknown>;
    }) => {
      if (!openSectionDef || openSectionDef.persistence.type !== 'composite') return;
      const { childDocType } = openSectionDef.persistence;
      saveSpecMutation.mutate(specPayload, {
        onSuccess: () => {
          saveChildDocMutation.mutate({
            childDocType,
            draft: childDocDraft,
          });
        },
      });
    },
    [openSectionDef, saveChildDocMutation, saveSpecMutation],
  );

  /* ── Loading / auth gates ── */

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

  const specLocked = isSpecLocked;
  const blueprintPersistenceState = formatPersistenceMode(blueprintPersistence);

  /* ── Render ── */

  return (
    <div className="blueprint-page">
      {/* ── Page header ── */}
      <div className="page-header">
        <div className="blueprint-header-stack">
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Blueprint</h1>
            <ModeIndicator compact />
            <Badge
              label={formatSpecLockLabel(specLocked)}
              variant={specLocked ? 'success' : 'warning'}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="blueprint-hero-copy">
            Blueprint is your novel&apos;s governing design surface. Blueprint Sections are the
            structured modules that make up your complete novel design.
          </p>
          <p className="text-xs text-muted">{blueprintPersistenceState.description}</p>
        </div>
      </div>

      {/* ── Mode-aware guidance ── */}
      <ModeAwareGuidance
        showGuidance
        showReadiness={!specLocked}
        draftingReady={handoff?.draft_ready ?? undefined}
        blockers={handoff?.draft_blockers ?? []}
      />

      {/* ── Fresh project state ── */}
      {!specArtifact && (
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
            <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
              Blueprint is the governing design document for your novel. Generate it with AI to
              populate your Blueprint Sections from your project context.
            </p>
            <button
              className="btn btn-primary btn-sm"
              data-testid="blueprint-generate-btn"
              onClick={() => navigate(buildProjectPath('/new-run', currentProjectId))}
            >
              Generate Blueprint with AI
            </button>
          </div>
        </div>
      )}

      {/* ── Blueprint Sections grid ── */}
      <div className="card mb-4" data-testid="blueprint-sections">
        <div className="card-header">
          <h3 className="card-title">Blueprint Sections</h3>
          <span className="text-xs text-muted">
            Each section is a governed design module that belongs to the Blueprint. Edit sections
            here — they are not Writing Studio documents.
          </span>
        </div>
        {isExportReady && (
          <div style={{ padding: '0 1rem 0.5rem' }}>
            <Badge label="Export Ready" variant="success" />
          </div>
        )}
        <div className="card-body">
          <div className="blueprint-foundation-grid">
            {BLUEPRINT_SECTIONS.filter((section) => {
              // Always show sections with existing data.
              // For child-doc sections, suppress "not started" cards for hidden types.
               if (section.persistence.type === 'spec_fields') return true;
               const { childDocType, legacyArtifactType } = section.persistence;
               return (
                 childDocByType.has(childDocType) ||
                 !hiddenDocTypes.has(legacyArtifactType)
              );
            }).map((section) => (
              <SectionCard
                key={section.key}
                section={section}
                specArtifact={specArtifact}
                specDetail={specDetail}
                 childDoc={getChildDocForSection(section, childDocByType)}
                 currentProjectId={currentProjectId}
                 onOpen={openSection}
               />
            ))}
          </div>
        </div>
      </div>

      {/* ── Full-screen section modal ── */}
      {openSectionDef && (
        <BlueprintSectionModal
          section={openSectionDef}
          isOpen={openSectionKey !== null}
          isSaving={isSaving}
           specDetail={specDetail}
           onSaveSpecFields={handleSaveSpecFields}
           childDoc={getChildDocForSection(openSectionDef, childDocByType)}
           onSaveChildDoc={handleSaveChildDoc}
           onSaveComposite={handleSaveComposite}
           onClose={closeSection}
         />
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  SectionCard                                                        */
/* ------------------------------------------------------------------ */

interface SectionCardProps {
  section: BlueprintSectionDef;
  specArtifact: { artifact_id: string } | null;
  specDetail: Record<string, unknown> | undefined;
  childDoc: Record<string, unknown> | undefined;
  currentProjectId: string | null;
  onOpen: (key: string) => void;
}

function SectionCard({
  section,
  specArtifact,
  specDetail,
  childDoc,
  currentProjectId,
  onOpen,
}: SectionCardProps) {
  const isSpecFields = section.persistence.type === 'spec_fields';
  const isComposite = section.persistence.type === 'composite';
  const specGroups = section.persistence.type === 'spec_fields'
    ? section.persistence.groups
    : section.persistence.type === 'composite'
      ? section.persistence.specGroups
      : undefined;

  const state: SectionState = isSpecFields
    ? getSpecFieldsSectionState(specArtifact, specDetail, specGroups)
    : isComposite
      ? getCompositeSectionState(section.key, specArtifact, specDetail, childDoc, specGroups)
      : getChildSectionState(section.key, childDoc);

  const badge = getSectionBadgeProps(state);

  // All sections need a spec artifact to be created/saved.
  // Show "Generate Blueprint first" when no spec artifact exists for any not-started section.
  const needsBlueprint = !specArtifact && state === 'not_started';

  const cardStyle: React.CSSProperties =
    state === 'not_started'
      ? {
          padding: 'var(--space-4)',
          border: '1.5px dashed var(--color-border, #d0d0d0)',
          opacity: 0.8,
        }
      : { padding: 'var(--space-4)' };

  return (
    <div
      className="card"
      style={cardStyle}
      data-testid={`blueprint-section-card-${section.key}`}
    >
      {/* Card header */}
      <div className="flex items-center justify-between gap-2" style={{ marginBottom: 6 }}>
        <strong className="text-sm">
          <span aria-hidden="true" style={{ marginRight: 6 }}>{section.icon}</span>
          {section.label}
        </strong>
        <Badge label={badge.label} variant={badge.variant} />
      </div>

      {/* Summary — shown when data exists */}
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
        <p className="text-xs text-muted" style={{ marginBottom: 8 }}>
          {section.description}
        </p>
      )}

      {/* Action */}
      {needsBlueprint ? (
        <Link
          className="btn btn-secondary btn-sm"
          to={buildProjectPath('/new-run', currentProjectId)}
        >
          Generate Blueprint first
        </Link>
      ) : state === 'not_started' ? (
        <>
          <p className="text-xs text-muted" style={{ marginBottom: 8 }}>
            Not started — create this section when you are ready to fill in this part of your Blueprint.
          </p>
          <button
            className="btn btn-secondary btn-sm"
            data-testid={`blueprint-create-section-${section.key}`}
            onClick={() => onOpen(section.key)}
          >
            Create Section
          </button>
        </>
      ) : (
        <button
          className="btn btn-secondary btn-sm"
          data-testid={`blueprint-open-section-${section.key}`}
          onClick={() => onOpen(section.key)}
        >
          {state === 'complete' ? 'Edit Section' : 'Continue Section'}
        </button>
      )}
    </div>
  );
}
