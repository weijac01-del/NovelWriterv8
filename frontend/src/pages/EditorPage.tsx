import { useState, useEffect, useCallback, useRef } from 'react';
import { useParams, Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import {
  getArtifactDetail,
  getArtifactEditorProfile,
  saveArtifact,
  validateArtifact,
  validateAndLockArtifact,
  unlockArtifact,
} from '../api/client';
import { useEditorStore } from '../store/editorStore';
import { useAppStore } from '../store/appStore';
import { Badge } from '../components/shared/Badge';
import { SaveStateIndicator } from '../components/shared/SaveStateIndicator';
import { ValidationCallout } from '../components/shared/ValidationCallout';
import { ConfirmDialog } from '../components/shared/ConfirmDialog';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { DiffPanel } from '../components/shared/DiffPanel';
import { ImpactSummary } from '../components/shared/ImpactSummary';
import { GovernancePanel } from '../components/shared/GovernancePanel';
import { isNovelSpecArtifact } from '../utils/artifacts';
import { formatArtifactType } from '../utils/displayLabels';
import { EditorialPostureSummary } from '../components/workstation/EditorialPostureSummary';
import { BlueprintGuidedEditor } from '../components/editor/BlueprintGuidedEditor';
import { JsonFormsArtifactEditor } from '../components/editor/JsonFormsArtifactEditor';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import { classifyWriterDocumentType, WRITER_SURFACE_LABELS } from '../config/surfaceModel';
import '../styles/workspace-density.css';

function getNestedValue(obj: Record<string, unknown>, path: string): unknown {
  return path.split('.').reduce<unknown>((acc, key) => {
    if (acc && typeof acc === 'object' && key in (acc as Record<string, unknown>)) {
      return (acc as Record<string, unknown>)[key];
    }
    return undefined;
  }, obj);
}

const DANGEROUS_KEYS = new Set(['__proto__', 'constructor', 'prototype']);

function setNestedValue(obj: Record<string, unknown>, path: string, value: unknown): Record<string, unknown> {
  const clone = JSON.parse(JSON.stringify(obj)) as Record<string, unknown>;
  const keys = path.split('.');
  if (keys.some((k) => DANGEROUS_KEYS.has(k))) return clone;

  if (keys.length === 1) {
    clone[keys[0]] = value;
    return clone;
  }

  if (keys.length === 2) {
    const parent = clone[keys[0]];
    if (parent && typeof parent === 'object' && !Array.isArray(parent)) {
      (parent as Record<string, unknown>)[keys[1]] = value;
    }
    return clone;
  }

  // For deeper paths, use reduce to traverse safely
  const parentKeys = keys.slice(0, -1);
  const finalKey = keys[keys.length - 1];
  const target = parentKeys.reduce<Record<string, unknown> | null>((acc, key) => {
    if (acc === null) return null;
    if (!Object.prototype.hasOwnProperty.call(acc, key)) {
      acc[key] = Object.create(null) as Record<string, unknown>;
    }
    const next = acc[key];
    if (typeof next === 'object' && next !== null && !Array.isArray(next)) {
      return next as Record<string, unknown>;
    }
    return null;
  }, clone);
  if (target) {
    target[finalKey] = value;
  }
  return clone;
}

function createLocalDiff(original: string, edited: string): string {
  const oldLines = original.split('\n');
  const newLines = edited.split('\n');
  const max = Math.max(oldLines.length, newLines.length);
  const out: string[] = [];
  for (let i = 0; i < max; i++) {
    const oldLine = oldLines[i];
    const newLine = newLines[i];
    if (oldLine === newLine) continue;
    if (oldLine !== undefined) out.push(`- ${oldLine}`);
    if (newLine !== undefined) out.push(`+ ${newLine}`);
  }
  return out.join('\n');
}

export function EditorPage() {
  const { artifactId } = useParams<{ artifactId: string }>();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const addToast = useAppStore((s) => s.addToast);
  const { setCurrentProject } = useResolvedProject();

  const artifact = useEditorStore((s) => s.artifact);
  const loadedArtifactId = useEditorStore((s) => s.loadedArtifactId);
  const originalPayload = useEditorStore((s) => s.originalPayload);
  const mode = useEditorStore((s) => s.mode);
  const setMode = useEditorStore((s) => s.setMode);
  const editedPayload = useEditorStore((s) => s.editedPayload);
  const isDirty = useEditorStore((s) => s.isDirty);
  const saveState = useEditorStore((s) => s.saveState);
  const saveError = useEditorStore((s) => s.saveError);
  const validationErrors = useEditorStore((s) => s.validationErrors);
  const isValidating = useEditorStore((s) => s.isValidating);
  const isLocked = useEditorStore((s) => s.isLocked);
  const loadArtifact = useEditorStore((s) => s.loadArtifact);
  const resetForNewArtifact = useEditorStore((s) => s.resetForNewArtifact);
  const updatePayload = useEditorStore((s) => s.updatePayload);
  const markSaving = useEditorStore((s) => s.markSaving);
  const markSaved = useEditorStore((s) => s.markSaved);
  const markSaveError = useEditorStore((s) => s.markSaveError);
  const setValidationErrors = useEditorStore((s) => s.setValidationErrors);
  const setValidating = useEditorStore((s) => s.setValidating);
  const resetDirty = useEditorStore((s) => s.resetDirty);
  const discardChanges = useEditorStore((s) => s.discardChanges);

  const [confirmDialog, setConfirmDialog] = useState<'save-revision' | 'discard' | 'unlock' | 'lock-blueprint' | null>(null);
  const [jsonError, setJsonError] = useState<string | null>(null);
  const [showAdvancedMode, setShowAdvancedMode] = useState(false);
  const initializedModeArtifactRef = useRef<string | null>(null);

  /* ── Reset store when artifact ID changes to prevent cross-artifact state leakage ── */
  useEffect(() => {
    if (artifactId && loadedArtifactId && loadedArtifactId !== artifactId) {
      resetForNewArtifact();
    }
  }, [artifactId, loadedArtifactId, resetForNewArtifact]);

  /* ── Single query for artifact detail (eliminates the duplicate-key bug) ── */
  const artifactQuery = useQuery({
    queryKey: ['artifact-editor', artifactId],
    queryFn: () => getArtifactDetail(artifactId!),
    enabled: !!artifactId,
  });
  const isLoading = artifactQuery.isLoading;
  const isError = artifactQuery.isError;
  const refetch = artifactQuery.refetch;

  const editorProfileQuery = useQuery({
    queryKey: ['artifact-editor-profile', artifactId],
    queryFn: async () => (await getArtifactEditorProfile(artifactId!)) ?? null,
    enabled: !!artifactId,
  });

  useEffect(() => {
    const incoming = artifactQuery.data?.artifact;
    if (!incoming) return;
    /* Identity guard: only load if the incoming artifact matches the URL */
    const incomingId = incoming.metadata?.id;
    if (incomingId && artifactId && incomingId !== artifactId) return;
    loadArtifact(incoming);
  }, [artifactQuery.data, loadArtifact, artifactId]);
  useEffect(() => {
    if (!artifactQuery.data?.project_id) return;
    setCurrentProject(
      artifactQuery.data.project_id,
      artifactQuery.data.project_title ?? artifactQuery.data.project_id,
    );
  }, [artifactQuery.data?.project_id, artifactQuery.data?.project_title, setCurrentProject]);
  useEffect(() => {
    const canonicalMode = editorProfileQuery.data?.canonical_mode;
    if (canonicalMode && artifactId && initializedModeArtifactRef.current !== artifactId) {
      setMode(canonicalMode);
      initializedModeArtifactRef.current = artifactId;
    }
  }, [artifactId, editorProfileQuery.data?.canonical_mode, setMode]);

  useEffect(() => {
    const handleBeforeUnload = (event: BeforeUnloadEvent) => {
      if (!isDirty) return;
      event.preventDefault();
      event.returnValue = '';
    };
    window.addEventListener('beforeunload', handleBeforeUnload);
    return () => window.removeEventListener('beforeunload', handleBeforeUnload);
  }, [isDirty]);

  const validateMutation = useMutation({
    mutationFn: () => {
      setValidating(true);
      const parsed = getParsedPayload();
      if (!parsed) return Promise.reject(new Error('Invalid JSON'));
      return validateArtifact(artifactId!, parsed);
    },
    onSuccess: (result) => {
      setValidationErrors(result.errors ?? []);
      setValidating(false);
      if (result.ok) {
        addToast('Readiness check passed', 'success');
      } else {
        addToast(`Readiness check failed: ${result.errors?.length ?? 0} errors`, 'warning');
      }
    },
    onError: () => {
      setValidating(false);
      addToast('Readiness check failed', 'error');
    },
  });

  const saveMutation = useMutation({
    mutationFn: (createRevision: boolean) => {
      markSaving();
      const parsed = getParsedPayload();
      if (!parsed) return Promise.reject(new Error('Invalid JSON'));
      return saveArtifact(artifactId!, {
        payload: parsed,
        editor: 'web-ui',
        parent_revision: artifact?.revision_id ?? null,
        create_revision: createRevision,
      });
    },
    onSuccess: (result) => {
      markSaved();
      resetDirty();
      if (result.artifact) {
        loadArtifact(result.artifact);
      }
      addToast('Saved successfully', 'success');
      setConfirmDialog(null);
    },
    onError: (err) => {
      const message = err instanceof Error ? err.message : 'Save failed';
      markSaveError(message);
      addToast(`Save failed: ${message}`, 'error');
      setConfirmDialog(null);
    },
  });

  const unlockMutation = useMutation({
    mutationFn: () => unlockArtifact(artifactId!),
    onSuccess: () => {
      refetch();
      addToast('Document unlocked', 'success');
      setConfirmDialog(null);
    },
    onError: () => {
      addToast('Failed to unlock document', 'error');
      setConfirmDialog(null);
    },
  });

  const validateAndLockMutation = useMutation({
    mutationFn: () => validateAndLockArtifact(artifactId!),
    onSuccess: (result) => {
      setValidationErrors(result.errors ?? []);
      if (!result.ok) {
        addToast(`Blueprint not locked: ${result.errors?.length ?? 0} readiness issues`, 'warning');
        return;
      }
      refetch();
      addToast('Blueprint checked and locked. Drafting is now available.', 'success');
    },
    onError: (error) => {
      const message = error instanceof Error ? error.message : 'an unexpected error occurred — retry or check your connection';
      addToast(`Failed to check and lock blueprint: ${message}`, 'error');
    },
  });

  const getParsedPayload = useCallback((): Record<string, unknown> | null => {
    try {
      const parsed = JSON.parse(editedPayload) as Record<string, unknown>;
      setJsonError(null);
      return parsed;
    } catch {
      setJsonError('The document source has a formatting error — fix the issue before saving.');
      return null;
    }
  }, [editedPayload]);

  const handleStructuredChange = useCallback(
    (path: string, value: unknown) => {
      try {
        const current = JSON.parse(editedPayload) as Record<string, unknown>;
        const updated = setNestedValue(current, path, value);
        updatePayload(JSON.stringify(updated, null, 2));
      } catch {
        addToast('Could not apply this field change — try again or switch to Source view.', 'error');
      }
    },
    [editedPayload, updatePayload, addToast],
  );

  const handleSave = useCallback(() => {
    if (isLocked) {
      setConfirmDialog('save-revision');
    } else {
      saveMutation.mutate(false);
    }
  }, [isLocked, saveMutation]);

  if (isLoading) return <LoadingSpinner message="Loading document editor…" />;

  if (isError || !artifact) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load editor document"
        message="The document editor is temporarily unavailable."
        detail="Retry to restore the current version, governance checks, and edit actions."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  let parsedPayload: Record<string, unknown> | null = null;
  try {
    parsedPayload = JSON.parse(editedPayload) as Record<string, unknown>;
  } catch {
    // handled by jsonError state
  }

  const isNovelSpec = isNovelSpecArtifact(artifact);
  const isSpecReviewFlow = searchParams.get('workflow') === 'spec-review' && isNovelSpec;
  const artifactProjectId = artifactQuery.data?.project_id ?? null;
  const documentClass = classifyWriterDocumentType(artifact.metadata.type);
  const chapterRouteId = typeof artifact.chapter_id === 'string' && artifact.chapter_id.trim().length > 0
    ? artifact.chapter_id
    : null;
  const packetRouteId = typeof artifact.packet_id === 'string' && artifact.packet_id.trim().length > 0
    ? artifact.packet_id
    : null;
  const compatibilityOwnerPath = documentClass === 'blueprint_section'
    ? buildProjectPath('/blueprint', artifactProjectId, { artifact_id: artifact.metadata.id })
    : documentClass === 'planning_document'
      ? buildProjectPath('/planning', artifactProjectId, { artifact_id: artifact.metadata.id })
      : documentClass === 'chapter_text'
        ? buildProjectPath('/workstation', artifactProjectId, {
          ...(chapterRouteId ? { chapter_id: chapterRouteId } : {}),
          ...(!chapterRouteId && packetRouteId ? { packet_id: packetRouteId } : {}),
          ...(!chapterRouteId && !packetRouteId ? { artifact_id: artifact.metadata.id } : {}),
        })
        : null;
  const compatibilityOwnerLabel = documentClass === 'blueprint_section'
    ? WRITER_SURFACE_LABELS.blueprint
    : documentClass === 'planning_document'
      ? WRITER_SURFACE_LABELS.planning_studio
      : documentClass === 'chapter_text'
        ? WRITER_SURFACE_LABELS.writing_studio
        : null;
  const ownerScopedCompatibilityDocument = compatibilityOwnerPath !== null;
  const compatibilityOwnerActionLabel = compatibilityOwnerPath
    ? `Open ${compatibilityOwnerLabel}`
    : null;
  const canNavigateToCompatibilityOwner = Boolean(compatibilityOwnerPath);
  const compatibilityDetailPath = buildProjectPath(
    `/artifacts/${encodeURIComponent(artifact.metadata.id)}`,
    artifactProjectId,
  );
  const compatibilityOwnershipDetail = !artifactProjectId
    ? 'Project linkage is missing for this owned document, so this compatibility route stays inspection-only until project context is restored. Use the owning surface deep-link when available.'
    : 'Use this route for deep links and inspection only. Editing is intentionally deferred to the owning surface.';
  const dependencies = artifact.dependencies ?? [];
  const downstreamImpactErrors = dependencies
    .filter((dep) => dep.needs_reconcile || dep.needs_review || dep.reconcile_state === 'required' || dep.freshness_state !== 'fresh')
    .map((dep) => ({
      field: dep.document_id,
      type: dep.needs_reconcile || dep.reconcile_state === 'required' ? 'reconcile_required' : 'review_required',
      message: dep.impact_summary ?? 'Downstream document should be reviewed after this save.',
    }));
  const guidedLabel = editorProfileQuery.data?.guided_label ?? 'Guided editor';
  const sourceModeLabel = editorProfileQuery.data?.source_mode_label ?? 'Advanced Source';
  const styleDirectionOptions = editorProfileQuery.data?.field_options?.['style_controls.palette_id'] ?? [];
  const styleDirectionId = typeof (parsedPayload?.style_controls as Record<string, unknown> | undefined)?.palette_id === 'string'
    ? String((parsedPayload?.style_controls as Record<string, unknown>).palette_id)
    : null;
  const styleDirectionLabel = styleDirectionId
    ? styleDirectionOptions.find((option) => option.id === styleDirectionId)?.label ?? 'Style direction details are not available.'
    : null;
  const modeGuidance = mode === 'structured'
    ? `${guidedLabel} is the primary Blueprint workspace and keeps readiness issues tied to real controls.`
    : mode === 'manuscript'
      ? 'Manuscript mode focuses on prose editing while preserving the surrounding document structure.'
      : 'Source view shows the raw document data. Use it for precise changes not available in the guided editor.';

  const renderStructuredEditor = () => {
    if (!parsedPayload) {
      return (
        <div className="editor-body">
          <EmptyState
            variant="error"
            title="Guided editor blocked"
            message="The document source is invalid, so the guided editor cannot safely render."
            detail="Fix the source formatting in Advanced Source before returning to the guided editor."
          />
        </div>
      );
    }
    if (editorProfileQuery.data?.guided_surface === 'blueprint') {
      return (
        <BlueprintGuidedEditor
          data={parsedPayload}
          readonly={isLocked}
          validationErrors={validationErrors}
          profile={editorProfileQuery.data}
          onChange={(next) => updatePayload(JSON.stringify(next, null, 2))}
          onRequestAdvancedMode={() => {
            setShowAdvancedMode(true);
            setMode('raw');
          }}
        />
      );
    }
    const schema = editorProfileQuery.data?.json_schema as Record<string, unknown> | undefined;
    const uiSchema = editorProfileQuery.data?.ui_schema as Record<string, unknown> | undefined;
    if (schema && uiSchema) {
      return (
        <div className="editor-body">
          <JsonFormsArtifactEditor
            data={parsedPayload}
            schema={schema}
            uiSchema={uiSchema}
            readonly={isLocked}
            onChange={(next) => updatePayload(JSON.stringify(next, null, 2))}
          />
        </div>
      );
    }
    return (
      <div className="editor-body">
        <EmptyState
          variant="error"
          title="Guided editor unavailable"
          message="This document type requires a schema definition that is not yet configured."
          detail="Use Source view to inspect and edit the document directly, or retry to restore the guided editor."
          action={{ label: 'Retry', onClick: () => editorProfileQuery.refetch() }}
        />
      </div>
    );
  };

  const renderManuscriptEditor = () => {
    const profile = editorProfileQuery.data;
    const renderManuscriptUnavailable = (title: string, detail: string) => (
      <div className="editor-body">
        <EmptyState
          variant="error"
          title={title}
          message="Manuscript editor is unavailable for this document."
          detail={detail}
          action={{ label: 'Retry', onClick: () => editorProfileQuery.refetch() }}
        />
      </div>
    );

    if (!parsedPayload) {
      return renderManuscriptUnavailable(
        'Manuscript editor blocked',
        'The document source is invalid. Fix formatting in Source view before reopening manuscript mode.',
      );
    }
    if (!profile || !profile.manuscript_field) {
      return renderManuscriptUnavailable(
        'Manuscript editor unavailable',
        'A required writing field is missing from the editor contract. Switch to Source view or retry loading the contract.',
      );
    }
    const manuscriptContent = getNestedValue(parsedPayload, profile.manuscript_field);
    if (typeof manuscriptContent !== 'string') {
      return renderManuscriptUnavailable(
        'Manuscript content unavailable',
        'The manuscript writing field is in an unexpected format. Switch to Source view to inspect the payload, then retry.',
      );
    }
    return (
      <div className="editor-body">
        <TiptapManuscriptEditor
          content={manuscriptContent}
          disabled={isLocked}
          onChange={(nextContent) => handleStructuredChange(profile.manuscript_field!, nextContent)}
        />
      </div>
    );
  };

  const renderRawEditor = () => (
    <div className="editor-body">
      <textarea
        className="editor-raw"
        value={editedPayload}
        onChange={(e) => {
          updatePayload(e.target.value);
          try {
            JSON.parse(e.target.value);
            setJsonError(null);
          } catch {
            setJsonError('The document source has a formatting error — fix the issue before saving.');
          }
        }}
        spellCheck={false}
      />
      {jsonError && <p className="form-error mt-2">{jsonError}</p>}
      {isDirty && (
        <div className="mt-4">
          <h4 className="mb-2">Unsaved vs Saved</h4>
          <DiffPanel diff={createLocalDiff(originalPayload, editedPayload)} />
        </div>
      )}
    </div>
  );

  if (ownerScopedCompatibilityDocument) {
    return (
      <EmptyState
        variant="blocked"
        title="Compatibility editor is read-only for owned documents"
        message={`This document is owned by ${compatibilityOwnerLabel}.`}
        detail={compatibilityOwnershipDetail}
        action={canNavigateToCompatibilityOwner && compatibilityOwnerActionLabel
          ? {
            label: compatibilityOwnerActionLabel,
            onClick: () => navigate(compatibilityOwnerPath),
          }
          : {
            label: 'Open Compatibility Detail',
            onClick: () => navigate(compatibilityDetailPath),
          }}
      />
    );
  }

  return (
    <div className="editor-wrapper workspace-density workspace-editor-page">
      {isSpecReviewFlow && (
        <div className="card editor-spec-review-card">
          <div className="card-header">
            <div className="card-header-text">
              <h2 className="card-title">Pre-Draft Review</h2>
              <p className="card-subtitle">
                Review the governing blueprint, run the readiness check, and lock it before drafting.
              </p>
            </div>
            <Badge label={isLocked ? 'Blueprint Locked' : 'Awaiting Approval'} variant={isLocked ? 'success' : 'warning'} />
          </div>
          <div className="card-body">
            <ol className="editor-spec-review-checklist">
              <li>Confirm the premise, story structure, cast, world rules, chapter outline, and story controls.</li>
              <li>Save any edits to the current blueprint version.</li>
              <li>Run the readiness check and lock the blueprint to begin drafting.</li>
            </ol>
            {isDirty && (
              <p className="text-muted text-sm" role="status">
                Save your edits before locking so the checked document exactly matches the approved blueprint.
              </p>
            )}
            {isLocked && (
              <p className="text-muted text-sm">
                This blueprint is locked. You can return to the document details page or save a new version if changes are needed.
              </p>
            )}
          </div>
        </div>
      )}

      {/* Active editorial controls — show when the artifact carries governing matrix posture data */}
      {(() => {
        const govMatrix = (artifact as Record<string, unknown> | null | undefined)?.governing_matrix as Record<string, unknown> | null | undefined;
        const posture = govMatrix?.editorial_posture as Record<string, unknown> | undefined;
        if (!posture) return null;
        return (
          <div className="mb-4">
            <EditorialPostureSummary editorialPosture={posture} />
          </div>
        );
      })()}

      {/* Editor header */}
      <div className="editor-header">
        <div className="editor-header-left">
          <Link to={buildProjectPath(`/artifacts/${encodeURIComponent(artifactId!)}`, artifactProjectId)} className="btn btn-ghost btn-sm">
            ← Back
          </Link>
          <span className="font-semibold">
            {artifact?.metadata?.type ? `Edit ${formatArtifactType(artifact.metadata.type as string)}` : artifactId}
          </span>
          <Badge
            label={isLocked ? 'Locked' : 'Unlocked'}
            variant={isLocked ? 'locked' : 'unlocked'}
          />
            {styleDirectionLabel && (
              <Badge
                label={`Style Direction: ${styleDirectionLabel}`}
                variant="info"
              />
            )}
          {/* Only show SaveStateIndicator when it conveys a non-trivial state;
              "No changes" (idle) is suppressed when isDirty is true to avoid
              contradicting the "Unsaved changes" badge that follows. */}
          {(saveState !== 'idle' || !isDirty) && (
            <SaveStateIndicator state={saveState} error={saveError ?? undefined} />
          )}
          {isDirty && <span className="badge badge-warning">Unsaved changes</span>}
        </div>

        <div className="editor-header-right">
          {/* Mode toggle — only show tabs known to the editor contract */}
          <div className="toolbar">
            {editorProfileQuery.data?.supported_modes?.includes('structured') && (
              <button
                className={`btn btn-sm ${mode === 'structured' ? 'btn-primary' : 'btn-ghost'}`}
                onClick={() => setMode('structured')}
              >
                {guidedLabel}
              </button>
            )}
            {editorProfileQuery.data?.supported_modes?.includes('manuscript') && (
              <button
                className={`btn btn-sm ${mode === 'manuscript' ? 'btn-primary' : 'btn-ghost'}`}
                onClick={() => setMode('manuscript')}
              >
                Manuscript
              </button>
            )}
            {showAdvancedMode || mode === 'raw' ? (
              <button
                className={`btn btn-sm ${mode === 'raw' ? 'btn-primary' : 'btn-ghost'}`}
                onClick={() => setMode('raw')}
              >
                {sourceModeLabel}
              </button>
            ) : (
              <button
                className="btn btn-sm btn-ghost text-xs"
                onClick={() => setShowAdvancedMode(true)}
                aria-label="Show advanced source"
                title="Show the full document source for power-user editing"
              >
                ⋯
              </button>
            )}
          </div>

          <div className="toolbar-divider" />

          <button
            className="btn btn-secondary btn-sm"
            onClick={() => validateMutation.mutate()}
            disabled={isValidating}
            title="Check that all required fields are complete and consistent"
          >
            {isValidating ? '…' : '✓'} Run Readiness Check
          </button>
          {isSpecReviewFlow && !isLocked && (
            <button
              className="btn btn-primary btn-sm"
              onClick={() => setConfirmDialog('lock-blueprint')}
              disabled={isDirty || saveMutation.isPending || validateAndLockMutation.isPending}
              aria-disabled={isDirty || saveMutation.isPending || validateAndLockMutation.isPending}
              aria-label={
                isDirty
                  ? 'Check and lock blueprint disabled until edits are saved'
                  : 'Check and lock blueprint'
              }
              title={isDirty ? 'Save your edits before locking the blueprint.' : undefined}
            >
              {validateAndLockMutation.isPending ? '🔒 Locking…' : '🔒 Check & Lock Blueprint'}
            </button>
          )}
          <button
            className="btn btn-primary btn-sm"
            onClick={handleSave}
            disabled={!isDirty || saveMutation.isPending}
          >
            💾 Save
          </button>
          {isLocked && (
            <button
              className="btn btn-secondary btn-sm"
              onClick={() => setConfirmDialog('save-revision')}
              disabled={!isDirty || saveMutation.isPending}
            >
              📋 Save New Version
            </button>
          )}
          <button
            className="btn btn-ghost btn-sm"
            onClick={() => {
              if (isDirty) {
                setConfirmDialog('discard');
              } else {
                navigate(buildProjectPath(`/artifacts/${encodeURIComponent(artifactId!)}`, artifactProjectId));
              }
            }}
          >
            Discard
          </button>
        </div>
      </div>
      <p className="text-xs text-muted" style={{ margin: '8px 0 12px' }}>
        Review and refine this document using the guided editor. Run readiness checks to confirm completeness before saving or locking.
      </p>
      <p className="text-xs text-muted" role="status" style={{ margin: '0 0 12px' }}>
        {modeGuidance}
      </p>
      {dependencies.length > 0 && (isDirty || isSpecReviewFlow) && (
        <div className="card mb-3">
          <h3 className="text-sm font-semibold mb-2">Documents Affected by This Change</h3>
          <ImpactSummary
            dependencies={dependencies}
            title="Downstream documents affected by this edit"
            showSurfaceLinks
          />
          {downstreamImpactErrors.length > 0 && (
            <div className="mt-3">
              <ValidationCallout errors={downstreamImpactErrors} isValid={false} />
            </div>
          )}
          {artifactProjectId && (
            <div className="mt-3">
              <GovernancePanel projectId={artifactProjectId} documentId={artifact.metadata.id} compact />
            </div>
          )}
        </div>
      )}

      {/* Lock banner */}
      {isLocked && (
        <div className="lock-banner">
          <span>🔒</span>
          <span>This document is finalized. To make changes, save a new version or unlock the document.</span>
          <button className="btn btn-ghost btn-sm" onClick={() => setConfirmDialog('unlock')}>
            Unlock
          </button>
        </div>
      )}

      {/* Editor body — raw/debug mode bypasses profile requirement; guided/manuscript require a valid contract */}
      {editorProfileQuery.isLoading && mode !== 'raw' ? (
        <div className="editor-body">
          <LoadingSpinner message="Loading editor contract…" />
        </div>
      ) : mode === 'raw' ? (
        renderRawEditor()
      ) : editorProfileQuery.isError || !editorProfileQuery.data ? (
        <div className="editor-body">
          <EmptyState
            variant="error"
            title="Guided editor unavailable"
            message="The editor configuration could not be loaded for this document."
            detail="Switch to Source view to inspect and edit the document directly, or retry to restore the guided editor."
            action={{ label: 'Retry', onClick: () => editorProfileQuery.refetch() }}
          />
        </div>
      ) : mode === 'manuscript'
        ? renderManuscriptEditor()
        : renderStructuredEditor()}

      {/* Confirm dialogs */}
      <ConfirmDialog
        open={confirmDialog === 'save-revision'}
        title="Save New Version"
        message="Your changes will be saved as a new version. The previous version stays in version history so you can compare or revert later."
        onConfirm={() => saveMutation.mutate(true)}
        onCancel={() => setConfirmDialog(null)}
      />
      <ConfirmDialog
        open={confirmDialog === 'discard'}
        title="Discard Changes"
        message="You have unsaved changes that will be lost. This cannot be undone."
        onConfirm={() => {
          discardChanges();
          setConfirmDialog(null);
          navigate(buildProjectPath(`/artifacts/${encodeURIComponent(artifactId!)}`, artifactProjectId));
        }}
        onCancel={() => setConfirmDialog(null)}
      />
      <ConfirmDialog
        open={confirmDialog === 'unlock'}
        title="Unlock Document"
        message="Unlocking allows direct edits to the document. If this is a blueprint, unlocking may affect chapters that depend on it."
        onConfirm={() => unlockMutation.mutate()}
        onCancel={() => setConfirmDialog(null)}
      />
      <ConfirmDialog
        open={confirmDialog === 'lock-blueprint'}
        title="Check and Lock Blueprint"
        message="This action validates the blueprint and locks this version for governed drafting."
        detail="After locking, direct edits are blocked until you unlock or save a new version. Downstream chapters rely on this approved blueprint."
        onConfirm={() => {
          validateAndLockMutation.mutate();
          setConfirmDialog(null);
        }}
        onCancel={() => setConfirmDialog(null)}
      />
    </div>
  );
}
