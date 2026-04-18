import { type ChangeEvent, useRef, useState } from 'react';
import * as Dialog from '@radix-ui/react-dialog';
import { importChapterDraftPreview } from '../../api/client';
import type { ChapterDraftImportPreviewResponse } from '../../api/client';
import { describeApiError } from '../../utils/apiErrors';

const ACCEPTED_EXTENSIONS = '.txt,.md,.docx';
const ACCEPTED_LABEL = '.txt, .md, .docx';

type PreviewState =
  | { kind: 'idle' }
  | { kind: 'loading' }
  | { kind: 'ready'; data: ChapterDraftImportPreviewResponse }
  | { kind: 'error'; message: string };

type CommitState =
  | { kind: 'idle' }
  | { kind: 'committing' }
  | { kind: 'error'; message: string };

interface ChapterDraftImportModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  projectId: string;
  currentHasContent: boolean;
  onConfirm: (importedContent: string, mode: 'replace' | 'append') => Promise<void>;
}

export function ChapterDraftImportModal({
  open,
  onOpenChange,
  projectId,
  currentHasContent,
  onConfirm,
}: ChapterDraftImportModalProps) {
  const [previewState, setPreviewState] = useState<PreviewState>({ kind: 'idle' });
  const [commitState, setCommitState] = useState<CommitState>({ kind: 'idle' });
  const [importMode, setImportMode] = useState<'replace' | 'append'>('replace');
  const [selectedFilename, setSelectedFilename] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const previewRequestIdRef = useRef(0);

  function reset() {
    previewRequestIdRef.current += 1;
    setPreviewState({ kind: 'idle' });
    setCommitState({ kind: 'idle' });
    setImportMode('replace');
    setSelectedFilename(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  }

  function handleOpenChange(nextOpen: boolean) {
    if (!nextOpen) reset();
    onOpenChange(nextOpen);
  }

  async function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    const requestId = ++previewRequestIdRef.current;

    setSelectedFilename(file.name);
    setCommitState({ kind: 'idle' });
    setPreviewState({ kind: 'loading' });

    try {
      const data = await importChapterDraftPreview(file, projectId);
      if (previewRequestIdRef.current !== requestId) return;
      setPreviewState({ kind: 'ready', data });
    } catch (err) {
      if (previewRequestIdRef.current !== requestId) return;
      setPreviewState({
        kind: 'error',
        message: describeApiError(err instanceof Error ? err : new Error(String(err)), 'Import preview could not be generated.'),
      });
    }
  }

  async function handleConfirm() {
    if (previewState.kind !== 'ready') return;

    setCommitState({ kind: 'committing' });
    try {
      await onConfirm(previewState.data.preview_content, importMode);
      handleOpenChange(false);
    } catch (err) {
      setCommitState({
        kind: 'error',
        message: describeApiError(err instanceof Error ? err : new Error(String(err)), 'Import could not be saved into the chapter.'),
      });
    }
  }

  const isCommitting = commitState.kind === 'committing';
  const isPreviewing = previewState.kind === 'loading';
  const canConfirm = previewState.kind === 'ready' && !isCommitting;

  const fileTypeLabel = previewState.kind === 'ready'
    ? previewState.data.file_type.toUpperCase()
    : null;
  const wordCount = previewState.kind === 'ready' ? previewState.data.word_count : null;

  return (
    <Dialog.Root open={open} onOpenChange={handleOpenChange}>
      <Dialog.Portal>
        <Dialog.Overlay className="dialog-overlay" />
        <Dialog.Content
          className="dialog"
          aria-describedby="import-modal-description"
          style={{
            position: 'fixed',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            zIndex: 101,
            width: 'min(90vw, 640px)',
            maxHeight: '90vh',
            display: 'flex',
            flexDirection: 'column',
            animation: 'radix-dialog-center-in 0.2s ease-out',
          }}
        >
          <Dialog.Title className="dialog-title">Import Chapter Draft</Dialog.Title>
          <Dialog.Description id="import-modal-description" className="dialog-message">
            Upload a .txt, .md, or .docx file to import prose into the current chapter.
            Preview it before choosing to replace or append.
          </Dialog.Description>

          <div style={{ overflowY: 'auto', flex: 1, display: 'flex', flexDirection: 'column', gap: '1rem', padding: '0.25rem 0' }}>
            {/* File picker */}
            <div>
              <label
                htmlFor="chapter-import-file-input"
                className="text-xs text-muted"
                style={{ display: 'block', marginBottom: '0.4rem', fontWeight: 600 }}
              >
                Select file ({ACCEPTED_LABEL})
              </label>
              <input
                id="chapter-import-file-input"
                ref={fileInputRef}
                type="file"
                accept={ACCEPTED_EXTENSIONS}
                onChange={handleFileChange}
                disabled={isCommitting}
                data-testid="chapter-import-file-input"
                aria-label="Choose a .txt, .md, or .docx file to import"
              />
            </div>

            {/* File metadata */}
            {selectedFilename && (
              <div className="text-xs text-muted" aria-live="polite">
                {selectedFilename}
                {fileTypeLabel && <span style={{ marginLeft: '0.5rem' }}>({fileTypeLabel})</span>}
                {wordCount != null && <span style={{ marginLeft: '0.5rem' }}>· ~{wordCount} words</span>}
              </div>
            )}

            {/* Preview state feedback */}
            {isPreviewing && (
              <div
                role="status"
                aria-busy="true"
                aria-live="polite"
                className="text-xs text-muted"
                data-testid="chapter-import-preview-loading"
              >
                Generating preview…
              </div>
            )}

            {previewState.kind === 'error' && (
              <div
                role="alert"
                className="text-sm"
                style={{ color: 'var(--color-error, #c0392b)', padding: '0.5rem', background: 'var(--color-error-bg, #fdf2f2)', borderRadius: '4px' }}
                data-testid="chapter-import-preview-error"
              >
                {previewState.message}
              </div>
            )}

            {/* Preview content */}
            {previewState.kind === 'ready' && (
              <div>
                <div className="text-xs text-muted" style={{ marginBottom: '0.4rem', fontWeight: 600 }}>
                  Preview
                </div>
                <div
                  role="region"
                  aria-label="Imported content preview"
                  data-testid="chapter-import-preview-content"
                  style={{
                    maxHeight: '220px',
                    overflowY: 'auto',
                    border: '1px solid var(--color-border, #e2e8f0)',
                    borderRadius: '4px',
                    padding: '0.75rem',
                    fontSize: '0.85rem',
                    lineHeight: 1.6,
                  }}
                  /* Content is sanitized by bleach on the backend before this point. */
                  dangerouslySetInnerHTML={{ __html: previewState.data.preview_content }}
                />
              </div>
            )}

            {/* Import mode */}
            {previewState.kind === 'ready' && (
              <fieldset style={{ border: 'none', padding: 0, margin: 0 }}>
                <legend className="text-xs text-muted" style={{ fontWeight: 600, marginBottom: '0.4rem' }}>
                  Import mode
                </legend>

                {currentHasContent && importMode === 'replace' && (
                  <div
                    role="note"
                    className="text-xs"
                    style={{ marginBottom: '0.5rem', color: 'var(--color-warning, #b7791f)', background: 'var(--color-warning-bg, #fffff0)', padding: '0.4rem 0.5rem', borderRadius: '4px' }}
                    data-testid="chapter-import-replace-warning"
                  >
                    Replacing will overwrite the current draft content in the editor.
                  </div>
                )}

                <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem', cursor: 'pointer' }}>
                  <input
                    type="radio"
                    name="import-mode"
                    value="replace"
                    checked={importMode === 'replace'}
                    onChange={() => setImportMode('replace')}
                    disabled={isCommitting}
                    data-testid="chapter-import-mode-replace"
                  />
                  <span>Replace current draft</span>
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                  <input
                    type="radio"
                    name="import-mode"
                    value="append"
                    checked={importMode === 'append'}
                    onChange={() => setImportMode('append')}
                    disabled={isCommitting}
                    data-testid="chapter-import-mode-append"
                  />
                  <span>Append to current draft</span>
                </label>
              </fieldset>
            )}

            {/* Commit error */}
            {commitState.kind === 'error' && (
              <div
                role="alert"
                className="text-sm"
                style={{ color: 'var(--color-error, #c0392b)', padding: '0.5rem', background: 'var(--color-error-bg, #fdf2f2)', borderRadius: '4px' }}
                data-testid="chapter-import-commit-error"
              >
                {commitState.message}
              </div>
            )}
          </div>

          <div className="dialog-actions" style={{ marginTop: '1rem' }}>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => handleOpenChange(false)}
              disabled={isCommitting}
              data-testid="chapter-import-cancel"
            >
              Cancel
            </button>
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleConfirm}
              disabled={!canConfirm}
              data-testid="chapter-import-confirm"
              aria-busy={isCommitting}
            >
              {isCommitting ? 'Importing…' : 'Import Draft'}
            </button>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
