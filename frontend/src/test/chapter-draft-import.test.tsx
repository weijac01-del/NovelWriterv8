/**
 * Frontend tests for V1 Chapter Draft Import.
 *
 * Covers:
 * - Import button only visible when chapter editor is open
 * - Modal opens and closes
 * - File selection triggers preview request
 * - Preview renders extracted content
 * - Replace mode uses imported content only
 * - Append mode adds imported content after current content
 * - Preview error is surfaced correctly
 * - Save error is surfaced correctly
 * - No false success state after failure
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { getChapterPackets } from '../api/client';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';
import { useAppStore } from '../store/appStore';
import type { ChapterPacketListResponse } from '../types/api';
import type { ChapterDraftImportPreviewResponse } from '../api/client';

const addToastMock = vi.fn();

function buildChapterPacketsResponse(prose = '<p>Existing draft prose.</p>'): ChapterPacketListResponse {
  return {
    project_id: 'PROJ-001',
    spec_id: 'SPEC-001',
    packets: [{
      artifact_id: 'CHPK-1',
      packet_id: 'CHPK-1',
      chapter_id: 'CH-1',
      chapter_number: 1,
      title: 'Opening Move',
      queue_state: 'planned',
      approval_status: 'pending',
      spec_id: 'SPEC-001',
      spec_revision_id: 'SPEC-001',
      planning_row_id: 'ROW-1',
      planning_snapshot: {},
      trace_metadata: {},
      manuscript_html: prose,
      manuscript_revision_ids: [],
      continuity_proposals: [],
      qa_gate_results: [],
      revision_tasks: [],
      revision_lane_summary: [],
      blocking_reasons: [],
      regeneration_budget: 1,
      regeneration_used: 0,
      state_history: [],
      checkpoint_id: 'draft',
      release_ready: false,
      release_blockers: [],
    }],
    release_state: { ready: false, approved_count: 0, total_count: 1, blockers: [] },
  };
}

function createDeferred<T>() {
  let resolve: (value: T | PromiseLike<T>) => void = () => {};
  let reject: (reason?: unknown) => void = () => {};
  const promise = new Promise<T>((res, rej) => {
    resolve = res;
    reject = rej;
  });
  return { promise, resolve, reject };
}

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: { title: 'Archive Siege', genre: 'Thriller', premise: 'Test premise.', tone: 'Pressured' },
  }),
  getChapterPackets: vi.fn().mockResolvedValue(buildChapterPacketsResponse()),
  getWritingStudioChapters: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapters: [{
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      chapter_number: 1,
      title: 'Opening Move',
      prose: '<p>Base prose.</p>',
      active_version_id: 'VER-1',
      versions: [{ version_id: 'VER-1', source: 'manual_authoring', freshness_state: 'fresh', created_at: '2026-04-21T00:00:00Z', manuscript_html: '<p>Base prose.</p>' }],
      chapter_state: 'fresh',
    }],
  }),
  getPlanningStudioChapterStaleState: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    state: 'fresh',
    active_version: { version_id: 'VER-1', source: 'manual_authoring', freshness_state: 'fresh' },
    changes: [],
  }),
  getWritingStudioProvenanceSummary: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    active_version_id: 'VER-1',
    selected_version_id: 'VER-1',
    version_source: 'manual_authoring',
    provenance_granularity: 'chapter',
    authorship_mix: { ai_generated: 0, human_authored: 1, unknown: 0 },
    operation_family: null,
    composition_run_id: null,
    composition_snapshot_id: null,
    operation_receipt_id: null,
    provenance_block_id: null,
  }),
  getWritingStudioProvenanceRecords: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', chapter_id: 'CH-1', selected_version_id: 'VER-1', provenance_records: [] }),
  getWritingStudioOperationReceipt: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', chapter_id: 'CH-1', selected_version_id: 'VER-1', operation_receipt: null }),
  getPlanningStudioRefreshPreflight: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    requires_manual_edit_loss_warning: false,
    manual_word_count: 0,
    reason: 'No meaningful manual-on-AI layer detected for active draft.',
  }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-001',
    rows: [],
  }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [], total: 0 }),
  saveWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
  revertWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
  importChapterDraftPreview: vi.fn().mockResolvedValue({
    ok: true,
    filename: 'chapter.txt',
    file_type: 'txt',
    preview_content: '<p>Imported prose content.</p>',
    word_count: 3,
    warnings: [],
  }),
  getProjectHandoffState: vi.fn().mockResolvedValue({
    spec_locked: true,
    planning_ready: true,
    project_lifecycle: 'drafting',
    draft_ready: true,
    actions: { draft: { allowed: true, reasons: [] } },
  }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: ({ content, onChange }: { content: string; onChange: (next: string) => void }) => (
    <div>
      <div data-testid="mock-editor-content">{content}</div>
      <textarea
        aria-label="Manuscript editor"
        value={content}
        onChange={(e) => onChange(e.target.value)}
      />
    </div>
  ),
}));

function renderWorkstation() {
  return renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
}

describe('Chapter Draft Import — V1', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useAppStore.setState({ addToast: addToastMock });
    vi.mocked(getChapterPackets).mockResolvedValue(buildChapterPacketsResponse());
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('does not show the import button when no chapter is selected', async () => {
    renderWorkstation();
    await screen.findByTestId('writing-studio-chapter-list');
    expect(screen.queryByTestId('chapter-import-open-modal')).not.toBeInTheDocument();
  });

  it('shows the Import Chapter Draft button when a chapter is open', async () => {
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    expect(screen.getByTestId('chapter-import-open-modal')).toBeInTheDocument();
    expect(screen.getByTestId('chapter-import-open-modal')).toHaveTextContent('Import Chapter Draft');
  });

  it('opens the import modal when the button is clicked', async () => {
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    expect(await screen.findByRole('dialog')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Import Chapter Draft' })).toBeInTheDocument();
  });

  it('closes the modal when Cancel is clicked', async () => {
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');
    await user.click(screen.getByTestId('chapter-import-cancel'));
    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
  });

  it('file selection triggers the preview API', async () => {
    const { importChapterDraftPreview } = await import('../api/client');
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Once upon a time.'], 'chapter.txt', { type: 'text/plain' });
    const fileInput = screen.getByTestId('chapter-import-file-input');
    await user.upload(fileInput, file);

    await waitFor(() => expect(vi.mocked(importChapterDraftPreview)).toHaveBeenCalledTimes(1));
    expect(vi.mocked(importChapterDraftPreview)).toHaveBeenCalledWith(
      expect.any(File),
      'PROJ-001',
    );
  });

  it('renders the preview content after a successful preview call', async () => {
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Imported prose content.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);

    await waitFor(() => expect(screen.getByTestId('chapter-import-preview-content')).toBeInTheDocument());
    expect(screen.getByTestId('chapter-import-preview-content')).toBeInTheDocument();
    expect(screen.getByTestId('chapter-import-mode-replace')).toBeInTheDocument();
    expect(screen.getByTestId('chapter-import-mode-append')).toBeInTheDocument();
    expect(screen.getByTestId('chapter-import-confirm')).not.toBeDisabled();
  });

  it('shows replace warning when current draft has content and replace mode is selected', async () => {
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['New prose.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);

    await waitFor(() => expect(screen.getByTestId('chapter-import-replace-warning')).toBeInTheDocument());
  });

  it('uses replace mode: commit saves imported content only', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Imported content.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);
    await waitFor(() => expect(screen.getByTestId('chapter-import-mode-replace')).toBeInTheDocument());

    // replace is default
    await user.click(screen.getByTestId('chapter-import-confirm'));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled());
    const savedHtml = vi.mocked(saveWritingStudioChapter).mock.calls[0]?.[1]?.prose ?? '';
    expect(savedHtml).toBe('<p>Imported prose content.</p>');
    expect(savedHtml).not.toContain('Base prose');
  });

  it('uses append mode: commit saves current content plus imported content', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Appended content.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);
    await waitFor(() => expect(screen.getByTestId('chapter-import-mode-append')).toBeInTheDocument());

    await user.click(screen.getByTestId('chapter-import-mode-append'));
    await user.click(screen.getByTestId('chapter-import-confirm'));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled());
    const savedHtml = vi.mocked(saveWritingStudioChapter).mock.calls[0]?.[1]?.prose ?? '';
    expect(savedHtml).toContain('<p>Base prose.</p>');
    expect(savedHtml).toContain('<p>Imported prose content.</p>');
  });

  it('treats empty paragraph markup as logically empty content for replace warning and append behavior', async () => {
    vi.mocked(getChapterPackets).mockResolvedValueOnce(buildChapterPacketsResponse('<p></p>'));
    const { saveWritingStudioChapter, getWritingStudioChapters } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [{
        chapter_id: 'CH-1',
        packet_id: 'CHPK-1',
        chapter_number: 1,
        title: 'Opening Move',
        prose: '<p></p>',
        active_version_id: 'VER-1',
        versions: [{ version_id: 'VER-1', source: 'manual_authoring', freshness_state: 'fresh', created_at: '2026-04-21T00:00:00Z', manuscript_html: '<p></p>' }],
        chapter_state: 'fresh',
      }],
    } as never);
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Appended content.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);
    await waitFor(() => expect(screen.getByTestId('chapter-import-mode-append')).toBeInTheDocument());

    expect(screen.queryByTestId('chapter-import-replace-warning')).not.toBeInTheDocument();

    await user.click(screen.getByTestId('chapter-import-mode-append'));
    await user.click(screen.getByTestId('chapter-import-confirm'));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled());
    const savedHtml = vi.mocked(saveWritingStudioChapter).mock.calls[0]?.[1]?.prose ?? '';
    expect(savedHtml).toBe('<p>Imported prose content.</p>');
  });

  it('shows a preview error when the API fails', async () => {
    const { importChapterDraftPreview } = await import('../api/client');
    vi.mocked(importChapterDraftPreview).mockRejectedValueOnce(new Error('Unsupported file type. Allowed types: .docx, .md, .txt.'));

    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    // Use an accepted extension (.txt) so user-event v14 doesn't block the upload;
    // the backend rejection is simulated by the mock above.
    const file = new File(['content'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);

    await waitFor(() => expect(screen.getByTestId('chapter-import-preview-error')).toBeInTheDocument());
    expect(screen.getByTestId('chapter-import-confirm')).toBeDisabled();
  });

  it('keeps the latest overlapping preview success and ignores stale success responses', async () => {
    const { importChapterDraftPreview } = await import('../api/client');
    const first = createDeferred<ChapterDraftImportPreviewResponse>();
    const second = createDeferred<ChapterDraftImportPreviewResponse>();
    vi.mocked(importChapterDraftPreview)
      .mockImplementationOnce(() => first.promise)
      .mockImplementationOnce(() => second.promise);

    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const fileInput = screen.getByTestId('chapter-import-file-input');
    await user.upload(fileInput, new File(['File A'], 'chapter-a.txt', { type: 'text/plain' }));
    await user.upload(fileInput, new File(['File B'], 'chapter-b.txt', { type: 'text/plain' }));

    second.resolve({
      ok: true,
      filename: 'chapter-b.txt',
      file_type: 'txt',
      preview_content: '<p>Preview from B.</p>',
      word_count: 3,
      warnings: [],
    });

    await waitFor(() => expect(screen.getByTestId('chapter-import-preview-content')).toHaveTextContent('Preview from B.'));
    expect(screen.getByText('chapter-b.txt')).toBeInTheDocument();

    first.resolve({
      ok: true,
      filename: 'chapter-a.txt',
      file_type: 'txt',
      preview_content: '<p>Preview from A.</p>',
      word_count: 3,
      warnings: [],
    });

    await waitFor(() => expect(screen.getByTestId('chapter-import-preview-content')).toHaveTextContent('Preview from B.'));
    expect(screen.queryByText('Preview from A.')).not.toBeInTheDocument();
    expect(screen.getByText('chapter-b.txt')).toBeInTheDocument();
  });

  it('keeps the latest overlapping preview success and ignores stale errors', async () => {
    const { importChapterDraftPreview } = await import('../api/client');
    const first = createDeferred<ChapterDraftImportPreviewResponse>();
    const second = createDeferred<ChapterDraftImportPreviewResponse>();
    vi.mocked(importChapterDraftPreview)
      .mockImplementationOnce(() => first.promise)
      .mockImplementationOnce(() => second.promise);

    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const fileInput = screen.getByTestId('chapter-import-file-input');
    await user.upload(fileInput, new File(['File A'], 'chapter-a.txt', { type: 'text/plain' }));
    await user.upload(fileInput, new File(['File B'], 'chapter-b.txt', { type: 'text/plain' }));

    second.resolve({
      ok: true,
      filename: 'chapter-b.txt',
      file_type: 'txt',
      preview_content: '<p>Fresh preview.</p>',
      word_count: 2,
      warnings: [],
    });

    await waitFor(() => expect(screen.getByTestId('chapter-import-preview-content')).toHaveTextContent('Fresh preview.'));

    first.reject(new Error('Stale preview failure'));

    await waitFor(() => expect(screen.getByTestId('chapter-import-preview-content')).toHaveTextContent('Fresh preview.'));
    expect(screen.queryByTestId('chapter-import-preview-error')).not.toBeInTheDocument();
    expect(screen.queryByText('Stale preview failure')).not.toBeInTheDocument();
  });

  it('shows a commit error when save fails and keeps the save-state UI honest', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    vi.mocked(saveWritingStudioChapter).mockRejectedValueOnce(new Error('save failed'));

    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));

    await user.clear(screen.getByLabelText('Manuscript editor'));
    await user.type(screen.getByLabelText('Manuscript editor'), '<p>Unsaved local change.</p>');
    expect(screen.getByText('Changes not saved yet')).toBeInTheDocument();

    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Some text.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);
    await waitFor(() => expect(screen.getByTestId('chapter-import-confirm')).not.toBeDisabled());

    await user.click(screen.getByTestId('chapter-import-confirm'));

    await waitFor(() => expect(screen.getByTestId('chapter-import-commit-error')).toBeInTheDocument());
    // Modal stays open so the user can see the error
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    expect(screen.getByText('Save failed')).toBeInTheDocument();
    expect(screen.queryByText('Saved')).not.toBeInTheDocument();
    expect(addToastMock).toHaveBeenCalledWith('save failed', 'error');
  });

  it('does not duplicate appended prose when retrying after a failed import save', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    vi.mocked(saveWritingStudioChapter)
      .mockRejectedValueOnce(new Error('save failed'))
      .mockResolvedValueOnce({ ok: true });

    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Some text.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);
    await waitFor(() => expect(screen.getByTestId('chapter-import-confirm')).not.toBeDisabled());

    await user.click(screen.getByTestId('chapter-import-mode-append'));
    await user.click(screen.getByTestId('chapter-import-confirm'));
    await waitFor(() => expect(screen.getByTestId('chapter-import-commit-error')).toBeInTheDocument());

    const firstSavedHtml = vi.mocked(saveWritingStudioChapter).mock.calls[0]?.[1]?.prose ?? '';
    expect(firstSavedHtml).toBe('<p>Base prose.</p><p></p><p>Imported prose content.</p>');

    await user.click(screen.getByTestId('chapter-import-confirm'));
    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalledTimes(2));

    const secondSavedHtml = vi.mocked(saveWritingStudioChapter).mock.calls[1]?.[1]?.prose ?? '';
    expect(secondSavedHtml).toBe(firstSavedHtml);
    expect(secondSavedHtml.match(/Imported prose content\./g)).toHaveLength(1);
  });

  it('surfaces import success through the real Writing Studio save state', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));

    await user.clear(screen.getByLabelText('Manuscript editor'));
    await user.type(screen.getByLabelText('Manuscript editor'), '<p>Unsaved local change.</p>');
    expect(screen.getByText('Changes not saved yet')).toBeInTheDocument();

    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Text.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);
    await waitFor(() => expect(screen.getByTestId('chapter-import-confirm')).not.toBeDisabled());

    await user.click(screen.getByTestId('chapter-import-confirm'));
    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled());

    await waitFor(() => expect(addToastMock).toHaveBeenCalledWith('Chapter prose saved.', 'success'));
    expect(screen.getByText('Saved')).toBeInTheDocument();
    expect(screen.queryByText('Changes not saved yet')).not.toBeInTheDocument();
    expect(screen.getByTestId('mock-editor-content')).toHaveTextContent('<p>Imported prose content.</p>');
  });

  it('modal closes after successful import', async () => {
    const user = userEvent.setup();
    renderWorkstation();
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByTestId('chapter-import-open-modal'));
    await screen.findByRole('dialog');

    const file = new File(['Some prose.'], 'chapter.txt', { type: 'text/plain' });
    await user.upload(screen.getByTestId('chapter-import-file-input'), file);
    await waitFor(() => expect(screen.getByTestId('chapter-import-confirm')).not.toBeDisabled());

    await user.click(screen.getByTestId('chapter-import-confirm'));

    await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
  });
});
