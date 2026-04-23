/**
 * V2ImportModal — Shared file-upload and review modal for V2 planning-document imports.
 *
 * Handles file selection, upload, validation, review, and commit for all
 * four planning-document families.
 */

import { type ChangeEvent, useRef, useState } from 'react';
import * as Dialog from '@radix-ui/react-dialog';
import type { PlanningDocumentKind } from '../../../planning/authority';
import type { ReviewArtifact, V2ImportError } from './types';
import { CLASSIFICATION_COLORS, CLASSIFICATION_LABELS, isCommitAllowed } from './types';

const V2_ACCEPTED_EXTENSIONS = '.json,.md';
const V2_ACCEPTED_LABEL = '.json, .md';

type UploadState =
  | { kind: 'idle' }
  | { kind: 'uploading' }
  | { kind: 'review'; artifact: ReviewArtifact }
  | { kind: 'committing' }
  | { kind: 'committed' }
  | { kind: 'error'; message: string }
  | { kind: 'commit-error'; artifact: ReviewArtifact; message: string };

export interface V2ImportModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  projectId: string;
  documentKind: PlanningDocumentKind;
  documentId: string;
  documentLabel: string;
  onUpload: (file: File) => Promise<ReviewArtifact>;
  onCommit: (artifact: ReviewArtifact) => Promise<void>;
}

function normalizeErrorMessage(err: unknown, fallback: string): string {
  if (typeof err === 'string' && err.trim().length > 0) return err;
  if (err instanceof Error && err.message.trim().length > 0) return err.message;
  if (
    typeof err === 'object'
    && err !== null
    && 'message' in err
    && typeof (err as { message?: unknown }).message === 'string'
    && (err as { message: string }).message.trim().length > 0
  ) {
    return (err as { message: string }).message;
  }
  return fallback;
}

export function V2ImportModal({
  open,
  onOpenChange,
  projectId,
  documentKind,
  documentId,
  documentLabel,
  onUpload,
  onCommit,
}: V2ImportModalProps) {
  const [uploadState, setUploadState] = useState<UploadState>({ kind: 'idle' });
  const [selectedFilename, setSelectedFilename] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  function reset() {
    setUploadState({ kind: 'idle' });
    setSelectedFilename(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  }

  function handleOpenChange(nextOpen: boolean) {
    if (!nextOpen) {
      reset();
    }
    onOpenChange(nextOpen);
  }

  async function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setSelectedFilename(file.name);
    setUploadState({ kind: 'uploading' });
    try {
      const artifact = await onUpload(file);
      setUploadState({ kind: 'review', artifact });
    } catch (err) {
      setUploadState({ kind: 'error', message: normalizeErrorMessage(err, 'Upload failed') });
    }
  }

  async function handleCommit() {
    if (uploadState.kind !== 'review' && uploadState.kind !== 'commit-error') return;
    const { artifact } = uploadState;
    setUploadState({ kind: 'committing' });
    try {
      await onCommit(artifact);
      setUploadState({ kind: 'committed' });
    } catch (err) {
      setUploadState({ kind: 'commit-error', artifact, message: normalizeErrorMessage(err, 'Commit failed') });
    }
  }

  return (
    <Dialog.Root open={open} onOpenChange={handleOpenChange}>
      <Dialog.Portal>
        <Dialog.Overlay className="dialog-overlay" />
        <Dialog.Content className="dialog-content" aria-describedby="v2-import-description">
          <Dialog.Title>
            Import Planning Data — {documentLabel}
          </Dialog.Title>
          <p id="v2-import-description" className="text-muted">
            Upload an AI-generated result file for: <strong>{documentLabel}</strong>
          </p>
          <p className="text-xs text-muted">
            Target document type: <strong>{documentKind}</strong>
          </p>
          <p className="text-xs text-muted">
            Target context: <strong>{projectId}</strong> / <strong>{documentId}</strong>
          </p>

          {/* File input */}
          {(uploadState.kind === 'idle' || uploadState.kind === 'error') && (
            <div className="v2-import-upload">
              <label htmlFor="v2-import-file">
                Select result file ({V2_ACCEPTED_LABEL})
              </label>
              <input
                id="v2-import-file"
                ref={fileInputRef}
                type="file"
                accept={V2_ACCEPTED_EXTENSIONS}
                onChange={handleFileChange}
              />
              {selectedFilename && (
                <p className="text-sm">Selected: {selectedFilename}</p>
              )}
              {uploadState.kind === 'error' && (
                <p className="text-error" role="alert">{uploadState.message}</p>
              )}
            </div>
          )}

          {/* Loading */}
          {uploadState.kind === 'uploading' && (
            <p>Parsing and validating...</p>
          )}

          {/* Review (also shown on commit-error to preserve review context for retry) */}
          {(uploadState.kind === 'review' || uploadState.kind === 'commit-error') && (
            <>
              {uploadState.kind === 'commit-error' && (
                <p className="text-error" role="alert">{uploadState.message}</p>
              )}
              <V2ReviewPanel
                artifact={uploadState.artifact}
                onCommit={handleCommit}
                onCancel={reset}
              />
            </>
          )}

          {/* Committing */}
          {uploadState.kind === 'committing' && (
            <p>Committing...</p>
          )}

          {/* Committed */}
          {uploadState.kind === 'committed' && (
            <div>
              <p className="text-success">Import committed successfully.</p>
              <button type="button" onClick={() => handleOpenChange(false)}>Close</button>
            </div>
          )}

          <Dialog.Close asChild>
            <button type="button" className="dialog-close" aria-label="Close">
              ✕
            </button>
          </Dialog.Close>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

// ---------------------------------------------------------------------------
// Review panel sub-component
// ---------------------------------------------------------------------------

interface V2ReviewPanelProps {
  artifact: ReviewArtifact;
  onCommit: () => void;
  onCancel: () => void;
}

function V2ReviewPanel({ artifact, onCommit, onCancel }: V2ReviewPanelProps) {
  const canCommit = isCommitAllowed(artifact.classification);

  return (
    <div className="v2-review-panel">
      {/* Classification badge */}
      <div className="v2-classification-badge" data-state={artifact.classification}>
        <span
          style={{ color: CLASSIFICATION_COLORS[artifact.classification] }}
        >
          {CLASSIFICATION_LABELS[artifact.classification]}
        </span>
      </div>

      {/* Target summary */}
      <p><strong>Target:</strong> {artifact.target_summary}</p>
      <p><strong>Result status:</strong> {artifact.result_status}</p>

      {/* Synthesized preview */}
      {artifact.synthesized_preview && (
        <div className="v2-preview">
          <h4>Preview of imported content</h4>
          <pre>{artifact.synthesized_preview}</pre>
        </div>
      )}

      {/* Warnings */}
      {artifact.warnings.length > 0 && (
        <div className="v2-warnings">
          <h4>Warnings</h4>
          <ul>
            {artifact.warnings.map((w, i) => (
              <li key={i}>⚠️ {w}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Open questions */}
      {artifact.open_questions.length > 0 && (
        <div className="v2-open-questions">
          <h4>Open Questions</h4>
          <ul>
            {artifact.open_questions.map((q, i) => (
              <li key={i}>❓ {q}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Unmapped material */}
      {artifact.unmapped_source_material.length > 0 && (
        <div className="v2-unmapped">
          <h4>Unmapped Source Material</h4>
          <ul>
            {artifact.unmapped_source_material.map((m, i) => (
              <li key={i}>📎 {m}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Validation failures */}
      {artifact.validation_failures.length > 0 && (
        <div className="v2-validation-failures">
          <h4>Validation Issues</h4>
          <ul>
            {artifact.validation_failures.map((f: V2ImportError, i: number) => (
              <li key={i} className={`severity-${f.severity}`}>
                {f.message}
                {f.field_path && <span className="text-muted"> ({f.field_path})</span>}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Actions */}
      <div className="v2-review-actions">
        <button
          type="button"
          onClick={onCommit}
          disabled={!canCommit}
          className="btn-primary"
        >
          {canCommit ? 'Approve & Commit' : 'Cannot Commit'}
        </button>
        <button type="button" onClick={onCancel} className="btn-secondary">
          Cancel
        </button>
      </div>
    </div>
  );
}
