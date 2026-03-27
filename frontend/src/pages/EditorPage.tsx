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
import { DiffPanel } from '../components/shared/DiffPanel';
import { isNovelSpecArtifact } from '../utils/artifacts';
import { JsonFormsArtifactEditor } from '../components/editor/JsonFormsArtifactEditor';
import { TiptapManuscriptEditor } from '../components/editor/TiptapManuscriptEditor';

interface EditorSectionProps {
  title: string;
  children: React.ReactNode;
  defaultOpen?: boolean;
}

function EditorSection({ title, children, defaultOpen = true }: EditorSectionProps) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="editor-section">
      <div className="editor-section-header" onClick={() => setOpen(!open)}>
        <h3 className="editor-section-title">{title}</h3>
        <span className={`editor-section-toggle ${open ? '' : 'collapsed'}`}>▾</span>
      </div>
      <div className={`editor-section-body ${open ? '' : 'collapsed'}`}>
        {children}
      </div>
    </div>
  );
}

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

  const artifact = useEditorStore((s) => s.artifact);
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
  const updatePayload = useEditorStore((s) => s.updatePayload);
  const markSaving = useEditorStore((s) => s.markSaving);
  const markSaved = useEditorStore((s) => s.markSaved);
  const markSaveError = useEditorStore((s) => s.markSaveError);
  const setValidationErrors = useEditorStore((s) => s.setValidationErrors);
  const setValidating = useEditorStore((s) => s.setValidating);
  const resetDirty = useEditorStore((s) => s.resetDirty);
  const discardChanges = useEditorStore((s) => s.discardChanges);

  const [confirmDialog, setConfirmDialog] = useState<'save-revision' | 'discard' | 'unlock' | null>(null);
  const [jsonError, setJsonError] = useState<string | null>(null);
  const initializedModeArtifactRef = useRef<string | null>(null);

  const { isLoading, isError, refetch } = useQuery({
    queryKey: ['artifact-editor', artifactId],
    queryFn: () => getArtifactDetail(artifactId!),
    enabled: !!artifactId,
    select: (data) => data.artifact,
    placeholderData: undefined,
  });
  const editorProfileQuery = useQuery({
    queryKey: ['artifact-editor-profile', artifactId],
    queryFn: () => getArtifactEditorProfile(artifactId!),
    enabled: !!artifactId,
  });

  const artifactData = useQuery({
    queryKey: ['artifact-editor', artifactId],
    queryFn: () => getArtifactDetail(artifactId!),
    enabled: !!artifactId,
  });

  useEffect(() => {
    if (artifactData.data?.artifact) {
      loadArtifact(artifactData.data.artifact);
    }
  }, [artifactData.data, loadArtifact]);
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
        addToast('Validation passed', 'success');
      } else {
        addToast(`Validation failed: ${result.errors?.length ?? 0} errors`, 'warning');
      }
    },
    onError: () => {
      setValidating(false);
      addToast('Validation failed', 'error');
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
      addToast('Artifact unlocked', 'success');
      setConfirmDialog(null);
    },
    onError: () => {
      addToast('Failed to unlock artifact', 'error');
      setConfirmDialog(null);
    },
  });

  const validateAndLockMutation = useMutation({
    mutationFn: () => validateAndLockArtifact(artifactId!),
    onSuccess: (result) => {
      setValidationErrors(result.errors ?? []);
      if (!result.ok) {
        addToast(`Spec not locked: ${result.errors?.length ?? 0} validation errors`, 'warning');
        return;
      }
      refetch();
      addToast('Spec validated and locked. Drafting is now unlocked.', 'success');
    },
    onError: (error) => {
      const message = error instanceof Error ? error.message : 'Unknown error';
      addToast(`Failed to validate and lock spec: ${message}`, 'error');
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

  if (isLoading) return <LoadingSpinner message="Loading editor…" />;

  if (isError || !artifact) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Failed to load artifact for editing.</p>
        <button className="btn btn-secondary" onClick={() => refetch()}>Retry</button>
      </div>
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

  const renderStructuredField = (label: string, path: string, multiline = false) => {
    const value = getNestedValue(parsedPayload, path);
    const strValue = typeof value === 'object' && value !== null
      ? JSON.stringify(value, null, 2)
      : String(value ?? '');

    const fieldErrors = validationErrors.filter((e) => e.field === path || e.field.startsWith(path + '.'));

    return (
      <div className="form-group">
        <label className="form-label">{label}</label>
        {multiline || (typeof value === 'object' && value !== null) ? (
          <textarea
            className={`textarea ${fieldErrors.length > 0 ? 'input-error' : ''}`}
            value={strValue}
            onChange={(e) => {
              let newValue: unknown = e.target.value;
              if (typeof value === 'object' && value !== null) {
                try { newValue = JSON.parse(e.target.value); } catch { newValue = e.target.value; }
              }
              handleStructuredChange(path, newValue);
            }}
            rows={typeof value === 'object' ? 6 : 3}
          />
        ) : (
          <input
            type="text"
            className={`input ${fieldErrors.length > 0 ? 'input-error' : ''}`}
            value={strValue}
            onChange={(e) => handleStructuredChange(path, e.target.value)}
          />
        )}
        {fieldErrors.map((err, i) => (
          <span key={i} className="form-error">{err.message}</span>
        ))}
      </div>
    );
  };

  const renderStructuredEditor = () => {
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
        {/* Metadata section */}
        <EditorSection title="Metadata">
          {renderStructuredField('Summary', 'metadata.summary', true)}
          {renderStructuredField('Status', 'metadata.status')}
          {renderStructuredField('Version', 'metadata.version')}
          {renderStructuredField('Tags', 'metadata.tags')}
        </EditorSection>

        {isNovelSpec && (
          <>
            <EditorSection title="Commercial Positioning">
              {renderStructuredField('Genre', 'commercial_positioning.genre')}
              {renderStructuredField('Subgenre', 'commercial_positioning.subgenre')}
              {renderStructuredField('Audience Segment', 'commercial_positioning.audience_segment')}
              {renderStructuredField('Promise Statement', 'commercial_positioning.promise_statement', true)}
              {renderStructuredField('Trope Bundle', 'commercial_positioning.trope_bundle', true)}
              {renderStructuredField('Comps Shape', 'commercial_positioning.comps_shape', true)}
              {renderStructuredField('Series Strategy', 'commercial_positioning.series_strategy', true)}
            </EditorSection>

            {/* Story Architecture */}
            <EditorSection title="Story Architecture">
              {renderStructuredField('Beat Model', 'story_architecture.beat_model')}
              {renderStructuredField('Act Summaries', 'story_architecture.act_summaries', true)}
              {renderStructuredField('Midpoint Turn', 'story_architecture.midpoint_turn', true)}
              {renderStructuredField('Climax Design', 'story_architecture.climax_design', true)}
              {renderStructuredField('Theme Statement', 'story_architecture.theme_statement', true)}
              {renderStructuredField('Twist Budget', 'story_architecture.twist_budget')}
            </EditorSection>

            {/* Characters */}
            <EditorSection title="Characters">
              {renderStructuredField('Characters', 'characters', true)}
            </EditorSection>

            {/* Settings */}
            <EditorSection title="Setting Plan">
              {renderStructuredField('Setting Overview', 'setting_plan.setting_overview', true)}
              {renderStructuredField('Rules', 'setting_plan.rules', true)}
              {renderStructuredField('Locations', 'setting_plan.locations', true)}
            </EditorSection>

            {/* Chapter Plan */}
            <EditorSection title="Chapter Plan">
              {renderStructuredField('Chapter Plan', 'chapter_plan', true)}
            </EditorSection>

            {/* Style Controls */}
            <EditorSection title="Style Controls">
              {renderStructuredField('Palette ID', 'style_controls.palette_id')}
              {renderStructuredField('Tone', 'style_controls.tone')}
              {renderStructuredField('Diction', 'style_controls.diction')}
              {renderStructuredField('Rhythm', 'style_controls.rhythm')}
              {renderStructuredField('Narration Distance', 'style_controls.narration_distance')}
              {renderStructuredField('Content Intensity', 'style_controls.content_intensity')}
              {renderStructuredField('Banned Moves', 'style_controls.banned_moves', true)}
            </EditorSection>

            <EditorSection title="Continuity Plan">
              {renderStructuredField('Canonical Facts', 'continuity_plan.canonical_facts', true)}
              {renderStructuredField('Setup / Payoff Pairs', 'continuity_plan.setup_payoff_pairs', true)}
              {renderStructuredField('Unresolved Threads', 'continuity_plan.unresolved_threads', true)}
            </EditorSection>
          </>
        )}

        {/* Generic payload fields for non-novel-spec */}
        {!isNovelSpec && (
          <EditorSection title="Payload">
            {Object.keys(parsedPayload)
              .filter(
                (k) =>
                  k !== 'metadata' && k !== 'revision_id' && k !== 'parent_revision' &&
                  k !== 'revision_history' && k !== 'updated_by' && k !== 'updated_at' &&
                  k !== 'lock_status',
              )
              .map((key) => renderStructuredField(key.replace(/_/g, ' '), key, true))}
          </EditorSection>
        )}

        {/* Validation errors */}
        {validationErrors.length > 0 && (
          <div className="mt-4">
            <ValidationCallout errors={validationErrors} isValid={false} />
          </div>
        )}
      </div>
    );
  };

  const renderManuscriptEditor = () => {
    const manuscriptField = editorProfileQuery.data?.manuscript_field ?? 'draft_text';
    const manuscriptContent = getNestedValue(parsedPayload, manuscriptField);
    return (
      <div className="editor-body">
        <TiptapManuscriptEditor
          content={typeof manuscriptContent === 'string' ? manuscriptContent : ''}
          disabled={isLocked}
          onChange={(nextContent) => handleStructuredChange(manuscriptField, nextContent)}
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
            setJsonError('Invalid JSON syntax');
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

  return (
    <div className="editor-wrapper">
      {isSpecReviewFlow && (
        <div className="card editor-spec-review-card">
          <div className="card-header">
            <div className="card-header-text">
              <h2 className="card-title">MVP Spec Review Gate</h2>
              <p className="card-subtitle">
                Review the control surface, validate it, then lock it before drafting.
              </p>
            </div>
            <Badge label={isLocked ? 'Drafting unlocked' : 'Awaiting lock'} variant={isLocked ? 'success' : 'warning'} />
          </div>
          <div className="card-body">
            <ol className="editor-spec-review-checklist">
              <li>Confirm the story architecture, character roster, chapter plan, and style controls.</li>
              <li>Save any edits to the current spec revision.</li>
              <li>Run the blocking validation-and-lock gate to unlock downstream drafting.</li>
            </ol>
            {isDirty && (
              <p className="text-muted text-sm" role="status">
                Save your edits before locking so the validated artifact exactly matches the reviewed spec.
              </p>
            )}
            {isLocked && (
              <p className="text-muted text-sm">
                This spec is locked. You can return to the artifact detail page or create a new revision if changes are needed.
              </p>
            )}
          </div>
        </div>
      )}

      {/* Editor header */}
      <div className="editor-header">
        <div className="editor-header-left">
          <Link to={`/artifacts/${encodeURIComponent(artifactId!)}`} className="btn btn-ghost btn-sm">
            ← Back
          </Link>
          <span className="font-semibold">{artifactId}</span>
          <Badge
            label={isLocked ? 'Locked' : 'Unlocked'}
            variant={isLocked ? 'locked' : 'unlocked'}
          />
          <SaveStateIndicator state={saveState} error={saveError ?? undefined} />
          {isDirty && <span className="badge badge-warning">Unsaved changes</span>}
        </div>

        <div className="editor-header-right">
          {/* Mode toggle */}
          <div className="toolbar">
            {(editorProfileQuery.data?.supported_modes ?? ['structured', 'raw']).includes('structured') && (
              <button
                className={`btn btn-sm ${mode === 'structured' ? 'btn-primary' : 'btn-ghost'}`}
                onClick={() => setMode('structured')}
              >
                Guided
              </button>
            )}
            {(editorProfileQuery.data?.supported_modes ?? ['structured', 'raw']).includes('manuscript') && (
              <button
                className={`btn btn-sm ${mode === 'manuscript' ? 'btn-primary' : 'btn-ghost'}`}
                onClick={() => setMode('manuscript')}
              >
                Manuscript
              </button>
            )}
            <button
              className={`btn btn-sm ${mode === 'raw' ? 'btn-primary' : 'btn-ghost'}`}
              onClick={() => setMode('raw')}
            >
              Raw JSON
            </button>
          </div>

          <div className="toolbar-divider" />

          <button
            className="btn btn-secondary btn-sm"
            onClick={() => validateMutation.mutate()}
            disabled={isValidating}
          >
            {isValidating ? '…' : '✓'} Validate
          </button>
          {isSpecReviewFlow && !isLocked && (
            <button
              className="btn btn-primary btn-sm"
              onClick={() => validateAndLockMutation.mutate()}
              disabled={isDirty || saveMutation.isPending || validateAndLockMutation.isPending}
              aria-disabled={isDirty || saveMutation.isPending || validateAndLockMutation.isPending}
              aria-label={
                isDirty
                  ? 'Validate and lock spec disabled until edits are saved'
                  : 'Validate and lock spec'
              }
              title={isDirty ? 'Save your edits before locking the spec.' : undefined}
            >
              {validateAndLockMutation.isPending ? '🔒 Locking…' : '🔒 Validate & Lock Spec'}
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
              📋 Save as Revision
            </button>
          )}
          <button
            className="btn btn-ghost btn-sm"
            onClick={() => {
              if (isDirty) {
                setConfirmDialog('discard');
              } else {
                navigate(`/artifacts/${encodeURIComponent(artifactId!)}`);
              }
            }}
          >
            Discard
          </button>
        </div>
      </div>

      {/* Lock banner */}
      {isLocked && (
        <div className="lock-banner">
          <span>🔒</span>
          <span>This artifact is locked. Direct saves are disabled — use &quot;Save as Revision&quot; instead.</span>
          <button className="btn btn-ghost btn-sm" onClick={() => setConfirmDialog('unlock')}>
            Unlock
          </button>
        </div>
      )}

      {/* Editor body */}
      {mode === 'raw'
        ? renderRawEditor()
        : mode === 'manuscript'
          ? renderManuscriptEditor()
          : renderStructuredEditor()}

      {/* Confirm dialogs */}
      <ConfirmDialog
        open={confirmDialog === 'save-revision'}
        title="Save as New Revision"
        message="This will create a new revision of the artifact. The current revision will be preserved in history."
        onConfirm={() => saveMutation.mutate(true)}
        onCancel={() => setConfirmDialog(null)}
      />
      <ConfirmDialog
        open={confirmDialog === 'discard'}
        title="Discard Changes"
        message="You have unsaved changes. Are you sure you want to discard them?"
        onConfirm={() => {
          discardChanges();
          setConfirmDialog(null);
        }}
        onCancel={() => setConfirmDialog(null)}
      />
      <ConfirmDialog
        open={confirmDialog === 'unlock'}
        title="Unlock Artifact"
        message="Unlocking this artifact will allow direct edits. Are you sure?"
        onConfirm={() => unlockMutation.mutate()}
        onCancel={() => setConfirmDialog(null)}
      />
    </div>
  );
}
