import { useState, useEffect, useCallback, useRef } from 'react';
import { useParams, Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import {
  getArtifactDetail,
  getArtifactEditorProfile,
  getRuntimeControlCatalog,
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
import { JsonFormsArtifactEditor } from '../components/editor/JsonFormsArtifactEditor';
import { BlueprintGuidedEditor } from '../components/editor/BlueprintGuidedEditor';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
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
    queryFn: () => getArtifactEditorProfile(artifactId!),
    enabled: !!artifactId,
  });
  const runtimeControlCatalogQuery = useQuery({
    queryKey: ['runtime-control-catalog', artifactQuery.data?.project_id],
    queryFn: () => getRuntimeControlCatalog(artifactQuery.data!.project_id!),
    enabled: !!artifactQuery.data?.project_id && editorProfileQuery.data?.guided_surface === 'blueprint',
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
      const message = error instanceof Error ? error.message : 'Unknown error';
      addToast(`Failed to check and lock blueprint: ${message}`, 'error');
    },
  });

  const getParsedPayload = useCallback((): Record<string, unknown> | null => {
    try {
      const parsed = JSON.parse(editedPayload) as Record<string, unknown>;
      setJsonError(null);
      return parsed;
    } catch {
      setJsonError('Invalid JSON syntax');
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
        addToast('Failed to update field', 'error');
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
        detail="Retry to restore the current revision, governance checks, and edit actions."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  let parsedPayload: Record<string, unknown> = {};
  try {
    parsedPayload = JSON.parse(editedPayload) as Record<string, unknown>;
  } catch {
    // handled by jsonError state
  }

  const isNovelSpec = isNovelSpecArtifact(parsedPayload);
  const isSpecReviewFlow = searchParams.get('workflow') === 'spec-review' && isNovelSpec;
  const artifactProjectId = artifactQuery.data?.project_id ?? null;
  const dependencies = artifact.dependencies ?? [];
  const downstreamImpactErrors = dependencies
    .filter((dep) => dep.needs_reconcile || dep.needs_review || dep.reconcile_state === 'required' || dep.freshness_state !== 'fresh')
    .map((dep) => ({
      field: dep.document_id,
      type: dep.needs_reconcile || dep.reconcile_state === 'required' ? 'reconcile_required' : 'review_required',
      message: dep.impact_summary ?? 'Downstream document should be reviewed after this save.',
    }));
  const selectedStyleLabel = runtimeControlCatalogQuery.data?.controls?.find(
    (control) => control.control_path === 'runtime_controls.style_preset_id',
  )?.label ?? null;
  const guidedLabel = editorProfileQuery.data?.guided_label ?? null;
  const modeGuidance = mode === 'structured'
    ? `${guidedLabel ?? 'Guided Editor'} keeps the Blueprint focused on writer-facing sections and is recommended for most edits.`
    : mode === 'manuscript'
      ? 'Manuscript mode focuses on prose editing while preserving the surrounding document structure.'
      : 'Source mode shows the full document JSON. Use it only for advanced troubleshooting or contract-level edits.';

  const renderStructuredEditor = () => {
    const schema = editorProfileQuery.data?.json_schema as Record<string, unknown> | undefined;
    const uiSchema = editorProfileQuery.data?.ui_schema as Record<string, unknown> | undefined;
    if (editorProfileQuery.data?.guided_surface === 'blueprint') {
      const frameworkOptions = runtimeControlCatalogQuery.data?.framework_registry ?? [];
      const styleLabel = runtimeControlCatalogQuery.data?.controls?.find(
        (control) => control.control_path === 'runtime_controls.style_preset_id',
      )?.label ?? null;
      return (
        <div className="editor-body">
          <BlueprintGuidedEditor
            data={parsedPayload}
            readonly={isLocked}
            validationErrors={validationErrors}
            frameworkOptions={frameworkOptions}
            styleLabel={styleLabel}
            onChange={(next) => updatePayload(JSON.stringify(next, null, 2))}
          />
        </div>
      );
    }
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
          title="Editor contract invalid"
          message="Guided editing is not available for this artifact type without a schema contract."
          detail="The structured editor requires both a JSON schema and a UI schema. Use Source (advanced) mode to edit the document source directly, or retry to restore guided editing."
          action={{ label: 'Retry', onClick: () => editorProfileQuery.refetch() }}
        />
      </div>
    );
  };

  const renderManuscriptEditor = () => {
    const profile = editorProfileQuery.data;
    if (!profile || !profile.manuscript_field) {
      return (
        <div className="editor-body">
          <p className="text-muted text-sm">
            Editor contract invalid: manuscript field is not specified. Editing is not available.
          </p>
        </div>
      );
    }
    const manuscriptContent = getNestedValue(parsedPayload, profile.manuscript_field);
    if (typeof manuscriptContent !== 'string') {
      return (
        <div className="editor-body">
          <p className="text-muted text-sm">
            Manuscript mode cannot render: the expected manuscript field does not contain a string value. Use Source (advanced) mode or reload the document.
          </p>
        </div>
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
      <div className="editor-advanced-shell">
        <div className="editor-advanced-callout">
          <strong>Advanced source editing</strong>
          <p className="text-sm text-muted">
            This is the raw document source for troubleshooting and contract-level edits.
            Most Blueprint work should stay in the guided editor.
          </p>
        </div>
        <textarea
          className="editor-raw"
          value={editedPayload}
          onChange={(e) => {
            updatePayload(e.target.value);
            try {
              JSON.parse(e.target.value);
              setJsonError(null);
            } catch {
              setJsonError('Invalid JSON syntax');
            }
          }}
          spellCheck={false}
        />
      </div>
      {jsonError && <p className="form-error mt-2">{jsonError}</p>}
      {isDirty && (
        <div className="mt-4">
          <h4 className="mb-2">Current source changes</h4>
          <DiffPanel diff={createLocalDiff(originalPayload, editedPayload)} />
        </div>
      )}
    </div>
  );

  return (
    <div className="editor-wrapper workspace-density workspace-editor-page">
      {isSpecReviewFlow && (
        <div className="editor-spec-review-bar">
          <div className="editor-spec-review-copy">
            <strong>Blueprint checkpoint</strong>
            <p className="text-sm text-muted">
              Edit the Blueprint here, save your changes, run a readiness check, then lock it for governed drafting.
            </p>
          </div>
          <div className="editor-spec-review-state">
            <Badge label={isLocked ? 'Blueprint locked' : isDirty ? 'Save before readiness' : 'Ready for readiness check'} variant={isLocked ? 'success' : isDirty ? 'warning' : 'info'} />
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
      <div className="editor-header editor-header--reframed">
        <div className="editor-header-left editor-header-left--stacked">
          <div className="editor-title-row">
            <Link to={buildProjectPath(`/artifacts/${encodeURIComponent(artifactId!)}`, artifactProjectId)} className="btn btn-ghost btn-sm">
              ← Back to document
            </Link>
            <div>
              <h1 className="editor-page-title">
                {artifact?.metadata?.type ? `Edit ${formatArtifactType(artifact.metadata.type as string)}` : 'Edit document'}
              </h1>
              <p className="editor-page-subtitle">
                {artifact?.metadata?.id ? `${artifact.metadata.id} · Writer-facing editing surface` : 'Writer-facing editing surface'}
              </p>
            </div>
          </div>
          <div className="editor-state-row">
            <Badge
              label={isLocked ? 'Locked for drafting' : 'Open for editing'}
              variant={isLocked ? 'locked' : 'unlocked'}
            />
            {(saveState !== 'idle' || !isDirty) && (
              <SaveStateIndicator state={saveState} error={saveError ?? undefined} />
            )}
            {isDirty && <span className="badge badge-warning">Unsaved changes</span>}
            {selectedStyleLabel && (
              <Badge
                label={`Style: ${selectedStyleLabel}`}
                variant="info"
              />
            )}
          </div>
        </div>

        <div className="editor-header-right editor-header-right--clustered">
          <div className="editor-action-group">
            <span className="editor-action-group-label">Editing surface</span>
            <div className="toolbar">
            {editorProfileQuery.data?.supported_modes?.includes('structured') && (
              <button
                className={`btn btn-sm ${mode === 'structured' ? 'btn-primary' : 'btn-ghost'}`}
                onClick={() => setMode('structured')}
              >
                {guidedLabel ?? 'Guided Editor'}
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
                Source (advanced)
              </button>
            ) : (
              <button
                className="btn btn-sm btn-ghost text-xs"
                onClick={() => setShowAdvancedMode(true)}
                aria-label="Show advanced source editor"
                title="Show full document source for power-user editing"
              >
                Source…
              </button>
            )}
            </div>
          </div>
          <div className="editor-action-group">
            <span className="editor-action-group-label">Next step</span>
            <div className="editor-primary-actions">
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
                  {validateAndLockMutation.isPending ? '🔒 Locking…' : '🔒 Lock Blueprint'}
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
        </div>
      </div>
      <div className="editor-guidance-strip">
        <p className="text-xs text-muted">
          Edit the Blueprint, save your changes, then move into readiness and lock when the story plan feels solid.
        </p>
        <p className="text-xs text-muted" role="status">
        {modeGuidance}
        </p>
      </div>
      <div className="editor-status-grid">
        <div className="editor-status-card">
          <span className="editor-status-label">Save posture</span>
          <strong>{isDirty ? 'You have unsaved Blueprint changes.' : 'The current Blueprint is synced.'}</strong>
          <p className="text-sm text-muted">
            {isDirty
              ? 'Save before running readiness or locking so the governing version matches what you reviewed.'
              : 'You can continue editing or move into readiness when the Blueprint feels solid.'}
          </p>
        </div>
        <div className="editor-status-card">
          <span className="editor-status-label">Readiness</span>
          <strong>{validationErrors.length ? `${validationErrors.length} issues still need attention.` : 'No readiness issues are recorded in this session.'}</strong>
          <p className="text-sm text-muted">
            Use the readiness check after editing to confirm the Blueprint is complete enough for governed drafting.
          </p>
        </div>
        <div className="editor-status-card editor-status-card--emphasis">
          <span className="editor-status-label">Current next action</span>
          <strong>
            {isLocked
              ? 'This Blueprint is locked for drafting.'
              : isDirty
                ? 'Save the Blueprint.'
                : 'Run readiness, then lock when approved.'}
          </strong>
          <p className="text-sm text-muted">
            {isLocked
              ? 'Unlock or save a new version only when the governing baseline truly needs to change.'
              : selectedStyleLabel
                ? `Current style direction: ${selectedStyleLabel}.`
                : 'Keep editing in the guided Blueprint surface rather than raw source mode.'}
          </p>
        </div>
      </div>
      {dependencies.length > 0 && (isDirty || isSpecReviewFlow) && (
        <div className="card mb-3">
          <h3 className="text-sm font-semibold mb-2">Downstream impact to review before saving or locking</h3>
          <ImpactSummary
            dependencies={dependencies}
            title="Downstream documents affected by this edit"
            projectId={artifactProjectId}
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
            title="Editor contract invalid"
            message="Guided and manuscript editing are not available for this artifact."
            detail="The editor profile could not be loaded. Use Source (advanced) mode to inspect the document source, or retry to restore guided editing."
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
