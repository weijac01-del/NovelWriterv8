import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { GovernedContentProvider } from '../components/governed/GovernedContentProvider';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';
import { useAppStore } from '../store/appStore';

const addToastMock = vi.fn();

function buildDefaultChapterResponse() {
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
      planning_snapshot: { summary: 'Scene packet summary', planning_notes: 'Packet notes' },
      trace_metadata: {},
      manuscript_html: '<p>Draft text</p>',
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
  } as const;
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

function buildWritingChapter({
  chapterId,
  packetId,
  chapterNumber,
  title,
  prose,
  activeVersionId,
  priorVersionId,
  priorHtml,
}: {
  chapterId: string;
  packetId: string;
  chapterNumber: number;
  title: string;
  prose: string;
  activeVersionId: string;
  priorVersionId: string;
  priorHtml: string;
}) {
  return {
    chapter_id: chapterId,
    packet_id: packetId,
    chapter_number: chapterNumber,
    title,
    prose,
    active_version_id: activeVersionId,
    versions: [
      { version_id: activeVersionId, source: 'ai_refresh', freshness_state: 'fresh', created_at: '2026-04-21T00:00:00Z', manuscript_html: prose },
      { version_id: priorVersionId, source: 'manual_authoring', freshness_state: 'stale', created_at: '2026-04-20T00:00:00Z', manuscript_html: priorHtml },
    ],
    chapter_state: 'fresh',
  };
}

function buildBatchRefreshRun() {
  return {
    document_type: 'batch_refresh_run',
    run_id: 'BRRUN-QUEUE',
    project_id: 'PROJ-001',
    operation_family: 'batch_chapter_refresh',
    status: 'partially_succeeded',
    initiated_at: '2026-04-21T00:00:00Z',
    completed_at: '2026-04-21T00:01:00Z',
    requested_chapter_ids: ['CH-2', 'CH-3', 'CH-1'],
    requested_packet_ids: ['CHPK-2', 'CHPK-3', 'CHPK-1'],
    target_ids: ['BRTGT-2', 'BRTGT-3', 'BRTGT-1'],
    target_count: 3,
    succeeded_count: 2,
    failed_count: 1,
    successful_targets: ['CH-2', 'CH-1'],
    failed_targets: ['CH-3'],
    targets: [
      {
        document_type: 'batch_refresh_target',
        target_id: 'BRTGT-2',
        run_id: 'BRRUN-QUEUE',
        project_id: 'PROJ-001',
        requested_order_index: 0,
        chapter_id: 'CH-2',
        packet_id: 'CHPK-2',
        status: 'succeeded',
        version_id: 'VER-2-NEW',
        operation_receipt_id: 'RCT-2',
        prior_version_id: 'VER-2-OLD',
        compare_version_id: 'VER-2-OLD',
        writing_studio_path: '/workstation?chapter_id=CH-2&batch_refresh_run_id=BRRUN-QUEUE&focus=provenance',
        error: null,
      },
      {
        document_type: 'batch_refresh_target',
        target_id: 'BRTGT-3',
        run_id: 'BRRUN-QUEUE',
        project_id: 'PROJ-001',
        requested_order_index: 1,
        chapter_id: 'CH-3',
        packet_id: 'CHPK-3',
        status: 'failed',
        version_id: null,
        operation_receipt_id: null,
        prior_version_id: 'VER-3-OLD',
        compare_version_id: null,
        writing_studio_path: null,
        error: 'Refresh gate failed',
      },
      {
        document_type: 'batch_refresh_target',
        target_id: 'BRTGT-1',
        run_id: 'BRRUN-QUEUE',
        project_id: 'PROJ-001',
        requested_order_index: 2,
        chapter_id: 'CH-1',
        packet_id: 'CHPK-1',
        status: 'succeeded',
        version_id: 'VER-1-NEW',
        operation_receipt_id: 'RCT-1',
        prior_version_id: 'VER-1-OLD',
        compare_version_id: 'VER-1-OLD',
        writing_studio_path: '/workstation?chapter_id=CH-1&batch_refresh_run_id=BRRUN-QUEUE&focus=provenance',
        error: null,
      },
    ],
  };
}

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: { title: 'Archive Siege', genre: 'Thriller', premise: 'A city archive becomes a weapon.', tone: 'Pressured' },
  }),
  getChapterPackets: vi.fn().mockImplementation(() => Promise.resolve(buildDefaultChapterResponse())),
  getWritingStudioChapters: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapters: [{
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      chapter_number: 1,
      title: 'Opening Move',
      prose: '<p>Draft text</p>',
      active_version_id: 'VER-NEW',
      versions: [
        { version_id: 'VER-NEW', source: 'ai_refresh', freshness_state: 'fresh', created_at: '2026-04-21T00:00:00Z', manuscript_html: '<p>Draft text</p>' },
        { version_id: 'VER-OLD', source: 'manual_authoring', freshness_state: 'stale', created_at: '2026-04-20T00:00:00Z', manuscript_html: '<p>Older draft words</p>' },
      ],
      chapter_state: 'fresh',
    }],
  }),
  getPlanningStudioChapterStaleState: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    state: 'stale',
    active_version: { version_id: 'VER-NEW', source: 'ai_refresh', freshness_state: 'stale' },
    changes: [{ impact: 'material', description: 'Chapter packet updated' }],
  }),
  getWritingStudioProvenanceSummary: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    active_version_id: 'VER-NEW',
    selected_version_id: 'VER-NEW',
    version_source: 'ai_refresh',
    provenance_granularity: 'chapter',
    authorship_mix: { ai_generated: 1, human_authored: 0, unknown: 0 },
    operation_family: 'chapter_refresh',
    composition_run_id: 'RUN-1',
    composition_snapshot_id: 'SNAP-1',
    operation_receipt_id: 'RCT-1',
    provenance_block_id: 'PB-1',
  }),
  getWritingStudioProvenanceRecords: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    selected_version_id: 'VER-NEW',
    provenance_records: [{ block_id: 'PB-1', granularity: 'chapter', authorship_type: 'ai_generated', commit_state: 'committed' }],
  }),
  getWritingStudioOperationReceipt: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    selected_version_id: 'VER-NEW',
    operation_receipt: {
      receipt_id: 'RCT-1',
      run_id: 'RUN-1',
      project_id: 'PROJ-001',
      chapter_id: 'CH-1',
      version_id: 'VER-NEW',
      initiated_at: '2026-04-21T00:00:00Z',
      completed_at: '2026-04-21T00:01:00Z',
      status: 'succeeded',
      pack_references: {},
      error: null,
      operation_family: 'chapter_refresh',
      prior_version_id: 'VER-OLD',
    },
  }),
  getPlanningStudioRefreshPreflight: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    requires_manual_edit_loss_warning: true,
    manual_word_count: 300,
    manual_added_words: 48,
    reason: 'Manual layer detected',
  }),
  getBatchRefreshRun: vi.fn().mockResolvedValue({
    document_type: 'batch_refresh_run',
    run_id: 'BRRUN-001',
    project_id: 'PROJ-001',
    operation_family: 'batch_chapter_refresh',
    status: 'succeeded',
    initiated_at: '2026-04-21T00:00:00Z',
    completed_at: '2026-04-21T00:01:00Z',
    requested_chapter_ids: ['CH-1'],
    requested_packet_ids: ['CHPK-1'],
    target_ids: ['BRTGT-1'],
    target_count: 1,
    succeeded_count: 1,
    failed_count: 0,
    successful_targets: ['CH-1'],
    failed_targets: [],
    targets: [{
      document_type: 'batch_refresh_target',
      target_id: 'BRTGT-1',
      run_id: 'BRRUN-001',
      project_id: 'PROJ-001',
      requested_order_index: 0,
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      status: 'succeeded',
      version_id: 'VER-NEW',
      operation_receipt_id: 'RCT-1',
      prior_version_id: 'VER-OLD',
      compare_version_id: 'VER-OLD',
      writing_studio_path: '/workstation?chapter_id=CH-1&batch_refresh_run_id=BRRUN-001&focus=provenance',
      error: null,
    }],
  }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-001',
    rows: [{
      id: 'ROW-1',
      order: 1,
      spec_id: 'SPEC-001',
      chapter_number: 1,
      title: 'Opening Move',
      structure_role: 'Act I',
      pov: 'Maya',
      target_words: 2500,
      status: 'planned',
      notes: 'Introduce the breach.',
    }],
  }),
  listChildDocuments: vi.fn().mockResolvedValue({
    documents: [{ document_type: 'story_structure', act_summaries: ['Act I'], midpoint_turn: 'Reveal' }],
    total: 1,
  }),
  saveWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
  revertWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
  importChapterDraftPreview: vi.fn().mockResolvedValue({
    ok: true,
    filename: 'chapter.txt',
    file_type: 'txt',
    preview_content: '<p>Imported prose.</p>',
    word_count: 2,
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
  TiptapManuscriptEditor: ({ content, onChange, disabled }: { content: string; onChange: (next: string) => void; disabled?: boolean }) => (
    <div>
      <div data-testid="mock-editor-disabled">{disabled ? 'disabled' : 'editable'}</div>
      <div>{content}</div>
      <label htmlFor="mock-chapter-editor">Chapter editor</label>
      <textarea id="mock-chapter-editor" value={content} onChange={(event) => onChange(event.target.value)} />
      <button type="button" onClick={() => onChange('<p>Rewritten chapter</p>')}>rewrite</button>
      <button type="button" onClick={() => onChange('<p>Expanded chapter prose</p>')}>expand</button>
    </div>
  ),
}));

describe('Writing Studio', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.unstubAllGlobals();
    useAppStore.setState({ addToast: addToastMock });
  });

  afterEach(() => {
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it('shows a truthful initial save-state label for persisted chapter prose', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    expect(screen.getByText('Saved')).toBeInTheDocument();
    expect(screen.queryByText('No saved changes yet')).not.toBeInTheDocument();
  });

  it('starts in the chapter list state', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('writing-studio-chapter-list')).toBeInTheDocument();
    expect(screen.getAllByText('Opening Move').length).toBeGreaterThan(0);
    expect(screen.getByTestId('writing-studio-signal-state-CH-1')).toHaveTextContent('Stale');
    expect(screen.getByTestId('writing-studio-signal-provenance-CH-1')).toHaveTextContent('AI 100%');
    expect(screen.getByTestId('writing-studio-signal-words-CH-1')).toHaveTextContent('2 words');
    expect(screen.getByLabelText('Open Chapter 1: Opening Move')).toBeInTheDocument();
    expect(screen.getByText('Open')).toBeInTheDocument();
    expect(screen.queryByText('Open chapter')).not.toBeInTheDocument();
  });

  it('renders provenance summary and receipt details for the active chapter', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));

    expect(screen.getByTestId('writing-studio-provenance-summary-card')).toHaveTextContent('AI 100%');
    expect(screen.getByTestId('writing-studio-receipt-card')).toHaveTextContent('Receipt: RCT-1');
    expect(screen.getByTestId('writing-studio-operation-receipt-detail')).toHaveTextContent('Prior version: VER-OLD');
    expect(screen.getByTestId('writing-studio-provenance-record-list')).toHaveTextContent('ai_generated');
  });

  it('shows refresh review compare context and supports revert in review mode', async () => {
    const {
      revertWritingStudioChapter,
      getPlanningStudioRefreshPreflight,
      getWritingStudioProvenanceSummary,
      getWritingStudioOperationReceipt,
      getWritingStudioProvenanceRecords,
    } = await import('../api/client');
    vi.mocked(getWritingStudioProvenanceSummary).mockImplementation(async (_chapterId, params) => ({
      project_id: 'PROJ-001',
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      active_version_id: 'VER-NEW',
      selected_version_id: params?.versionId ?? 'VER-NEW',
      version_source: params?.versionId === 'VER-OLD' ? 'manual_authoring' : 'ai_refresh',
      provenance_granularity: 'chapter',
      authorship_mix: params?.versionId === 'VER-OLD'
        ? { ai_generated: 0, human_authored: 1, unknown: 0 }
        : { ai_generated: 1, human_authored: 0, unknown: 0 },
      operation_family: params?.versionId === 'VER-OLD' ? null : 'chapter_refresh',
      composition_run_id: params?.versionId === 'VER-OLD' ? null : 'RUN-1',
      composition_snapshot_id: params?.versionId === 'VER-OLD' ? null : 'SNAP-1',
      operation_receipt_id: params?.versionId === 'VER-OLD' ? null : 'RCT-1',
      provenance_block_id: params?.versionId === 'VER-OLD' ? null : 'PB-1',
    }));
    vi.stubGlobal('confirm', vi.fn(() => true));
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?chapter_id=CH-1&refresh_run_id=RUN-1&compare_to=VER-OLD');

    await screen.findByTestId('writing-studio-refresh-review-card');
    expect(screen.getByTestId('writing-studio-refresh-review-prior')).toHaveTextContent('Older draft words');
    expect(screen.getByTestId('writing-studio-refresh-review-current')).toHaveTextContent('Draft text');
    await waitFor(() => expect(screen.getByTestId('writing-studio-refresh-review-prior-provenance')).toHaveTextContent('Manual'));
    await waitFor(() => expect(screen.getByTestId('writing-studio-refresh-review-current-provenance')).toHaveTextContent('AI refreshed'));
    expect(screen.getByTestId('writing-studio-manual-edit-warning')).toBeInTheDocument();
    await waitFor(() => expect(screen.getByTestId('writing-studio-manual-edit-preflight-warning')).toHaveTextContent('48 changed words'));
    await waitFor(() => expect(vi.mocked(getPlanningStudioRefreshPreflight)).toHaveBeenCalledWith('CH-1', 'PROJ-001'));
    await waitFor(() => {
      expect(vi.mocked(getWritingStudioProvenanceSummary)).toHaveBeenCalledWith('CH-1', expect.objectContaining({ versionId: 'VER-OLD' }));
      expect(vi.mocked(getWritingStudioOperationReceipt)).toHaveBeenCalledWith('CH-1', expect.objectContaining({ versionId: 'VER-OLD' }));
      expect(vi.mocked(getWritingStudioProvenanceRecords)).toHaveBeenCalledWith('CH-1', expect.objectContaining({ versionId: 'VER-OLD' }));
    });
    await user.click(screen.getByRole('button', { name: 'Revert refresh to prior version' }));
    await waitFor(() => expect(vi.mocked(revertWritingStudioChapter)).toHaveBeenCalledWith(
      'CH-1',
      expect.objectContaining({ version_id: 'VER-OLD' }),
      'PROJ-001',
    ));
    await waitFor(() => expect(screen.queryByTestId('writing-studio-refresh-review-card')).not.toBeInTheDocument());
  });

  it('allows finishing review without backend mutation and clears review mode', async () => {
    const { revertWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?chapter_id=CH-1&refresh_run_id=RUN-1&compare_to=VER-OLD');

    await screen.findByTestId('writing-studio-refresh-review-card');
    await user.click(screen.getByTestId('writing-studio-finish-review'));
    await waitFor(() => expect(screen.queryByTestId('writing-studio-refresh-review-card')).not.toBeInTheDocument());
    expect(vi.mocked(revertWritingStudioChapter)).not.toHaveBeenCalled();
  });

  it('lands batch refresh review from backend truth and excludes failed targets from the queue', async () => {
    const { getWritingStudioChapters, getBatchRefreshRun } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [
        buildWritingChapter({
          chapterId: 'CH-1',
          packetId: 'CHPK-1',
          chapterNumber: 1,
          title: 'Opening Move',
          prose: '<p>Opening refreshed words</p>',
          activeVersionId: 'VER-1-NEW',
          priorVersionId: 'VER-1-OLD',
          priorHtml: '<p>Opening prior words</p>',
        }),
        buildWritingChapter({
          chapterId: 'CH-2',
          packetId: 'CHPK-2',
          chapterNumber: 2,
          title: 'Middle Shift',
          prose: '<p>Second refreshed words</p>',
          activeVersionId: 'VER-2-NEW',
          priorVersionId: 'VER-2-OLD',
          priorHtml: '<p>Second prior words</p>',
        }),
        buildWritingChapter({
          chapterId: 'CH-3',
          packetId: 'CHPK-3',
          chapterNumber: 3,
          title: 'Failed Target',
          prose: '<p>Failed target stayed unchanged</p>',
          activeVersionId: 'VER-3-OLD',
          priorVersionId: 'VER-3-OLDER',
          priorHtml: '<p>Older failed target prose</p>',
        }),
      ],
    } as never);
    vi.mocked(getBatchRefreshRun).mockResolvedValueOnce(buildBatchRefreshRun() as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?batch_refresh_run_id=BRRUN-QUEUE');

    await screen.findByTestId('writing-studio-refresh-review-card');
    expect(vi.mocked(getBatchRefreshRun)).toHaveBeenCalledWith('BRRUN-QUEUE', 'PROJ-001');
    expect(screen.getByTestId('writing-studio-batch-review-progress')).toHaveTextContent('Batch review 1 of 2');
    expect(screen.getByTestId('writing-studio-batch-review-progress')).toHaveTextContent('1 failed target excluded');
    expect(screen.getByTestId('writing-studio-refresh-review-prior')).toHaveTextContent('Second prior words');
    expect(screen.getByTestId('writing-studio-refresh-review-current')).toHaveTextContent('Second refreshed words');
    expect(screen.getByTestId('writing-studio-batch-review-previous')).toBeDisabled();
    expect(screen.getByTestId('writing-studio-batch-review-next')).not.toBeDisabled();
    expect(screen.queryByText('Failed target stayed unchanged')).not.toBeInTheDocument();
  });

  it('refuses batch review when any successful target is missing compare context', async () => {
    const { getWritingStudioChapters, getBatchRefreshRun } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [
        buildWritingChapter({
          chapterId: 'CH-1',
          packetId: 'CHPK-1',
          chapterNumber: 1,
          title: 'Opening Move',
          prose: '<p>Opening refreshed words</p>',
          activeVersionId: 'VER-1-NEW',
          priorVersionId: 'VER-1-DIFFERENT',
          priorHtml: '<p>Opening prior words</p>',
        }),
        buildWritingChapter({
          chapterId: 'CH-2',
          packetId: 'CHPK-2',
          chapterNumber: 2,
          title: 'Middle Shift',
          prose: '<p>Second refreshed words</p>',
          activeVersionId: 'VER-2-NEW',
          priorVersionId: 'VER-2-OLD',
          priorHtml: '<p>Second prior words</p>',
        }),
      ],
    } as never);
    vi.mocked(getBatchRefreshRun).mockResolvedValueOnce({
      ...buildBatchRefreshRun(),
      targets: buildBatchRefreshRun().targets.filter((target) => target.status === 'succeeded'),
      failed_targets: [],
      failed_count: 0,
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?batch_refresh_run_id=BRRUN-QUEUE');

    expect(await screen.findByText(/compare context is invalid or missing/i)).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-refresh-review-card')).not.toBeInTheDocument();
  });

  it('navigates batch review by successful target order while preserving chapter compare context', async () => {
    const { getWritingStudioChapters, getBatchRefreshRun, getWritingStudioProvenanceSummary } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [
        buildWritingChapter({
          chapterId: 'CH-1',
          packetId: 'CHPK-1',
          chapterNumber: 1,
          title: 'Opening Move',
          prose: '<p>Opening refreshed words</p>',
          activeVersionId: 'VER-1-NEW',
          priorVersionId: 'VER-1-OLD',
          priorHtml: '<p>Opening prior words</p>',
        }),
        buildWritingChapter({
          chapterId: 'CH-2',
          packetId: 'CHPK-2',
          chapterNumber: 2,
          title: 'Middle Shift',
          prose: '<p>Second refreshed words</p>',
          activeVersionId: 'VER-2-NEW',
          priorVersionId: 'VER-2-OLD',
          priorHtml: '<p>Second prior words</p>',
        }),
        buildWritingChapter({
          chapterId: 'CH-3',
          packetId: 'CHPK-3',
          chapterNumber: 3,
          title: 'Failed Target',
          prose: '<p>Failed target stayed unchanged</p>',
          activeVersionId: 'VER-3-OLD',
          priorVersionId: 'VER-3-OLDER',
          priorHtml: '<p>Older failed target prose</p>',
        }),
      ],
    } as never);
    vi.mocked(getBatchRefreshRun).mockResolvedValueOnce(buildBatchRefreshRun() as never);

    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?batch_refresh_run_id=BRRUN-QUEUE');

    await screen.findByTestId('writing-studio-refresh-review-card');
    await waitFor(() => expect(vi.mocked(getWritingStudioProvenanceSummary)).toHaveBeenCalledWith(
      'CH-2',
      expect.objectContaining({ versionId: 'VER-2-OLD' }),
    ));

    await user.click(screen.getByTestId('writing-studio-batch-review-next'));
    await waitFor(() => expect(screen.getByTestId('writing-studio-batch-review-progress')).toHaveTextContent('Batch review 2 of 2'));
    expect(screen.getByTestId('writing-studio-refresh-review-prior')).toHaveTextContent('Opening prior words');
    expect(screen.getByTestId('writing-studio-refresh-review-current')).toHaveTextContent('Opening refreshed words');
    expect(screen.getByTestId('writing-studio-batch-review-next')).toBeDisabled();
    expect(screen.getByTestId('writing-studio-batch-review-previous')).not.toBeDisabled();
    await waitFor(() => expect(vi.mocked(getWritingStudioProvenanceSummary)).toHaveBeenCalledWith(
      'CH-1',
      expect.objectContaining({ versionId: 'VER-1-OLD' }),
    ));

    await user.click(screen.getByTestId('writing-studio-batch-review-previous'));
    await waitFor(() => expect(screen.getByTestId('writing-studio-batch-review-progress')).toHaveTextContent('Batch review 1 of 2'));
    expect(screen.getByTestId('writing-studio-refresh-review-prior')).toHaveTextContent('Second prior words');
  });

  it('finishes batch review without backend mutation or aggregate acceptance', async () => {
    const { getWritingStudioChapters, getBatchRefreshRun, revertWritingStudioChapter } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [
        buildWritingChapter({
          chapterId: 'CH-1',
          packetId: 'CHPK-1',
          chapterNumber: 1,
          title: 'Opening Move',
          prose: '<p>Opening refreshed words</p>',
          activeVersionId: 'VER-1-NEW',
          priorVersionId: 'VER-1-OLD',
          priorHtml: '<p>Opening prior words</p>',
        }),
        buildWritingChapter({
          chapterId: 'CH-2',
          packetId: 'CHPK-2',
          chapterNumber: 2,
          title: 'Middle Shift',
          prose: '<p>Second refreshed words</p>',
          activeVersionId: 'VER-2-NEW',
          priorVersionId: 'VER-2-OLD',
          priorHtml: '<p>Second prior words</p>',
        }),
      ],
    } as never);
    vi.mocked(getBatchRefreshRun).mockResolvedValueOnce({
      ...buildBatchRefreshRun(),
      requested_chapter_ids: ['CH-2', 'CH-1'],
      requested_packet_ids: ['CHPK-2', 'CHPK-1'],
      target_ids: ['BRTGT-2', 'BRTGT-1'],
      target_count: 2,
      succeeded_count: 2,
      failed_count: 0,
      successful_targets: ['CH-2', 'CH-1'],
      failed_targets: [],
      targets: buildBatchRefreshRun().targets.filter((target) => target.status === 'succeeded'),
    } as never);

    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?batch_refresh_run_id=BRRUN-QUEUE');

    await screen.findByTestId('writing-studio-refresh-review-card');
    await user.click(screen.getByTestId('writing-studio-finish-batch-review'));
    await waitFor(() => expect(screen.queryByTestId('writing-studio-refresh-review-card')).not.toBeInTheDocument());
    expect(screen.queryByTestId('writing-studio-batch-review-progress')).not.toBeInTheDocument();
    expect(vi.mocked(revertWritingStudioChapter)).not.toHaveBeenCalled();
  });

  it('clears review mode when closing editor', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?chapter_id=CH-1&refresh_run_id=RUN-1&compare_to=VER-OLD');
    await screen.findByTestId('writing-studio-refresh-review-card');
    await user.click(screen.getByRole('button', { name: 'Return to chapter list' }));
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    expect(screen.queryByTestId('writing-studio-refresh-review-card')).not.toBeInTheDocument();
  });

  it('clears review mode when switching chapters and does not preflight unrelated chapter', async () => {
    const { getWritingStudioChapters, getPlanningStudioRefreshPreflight } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [
        {
          chapter_id: 'CH-1',
          packet_id: 'CHPK-1',
          chapter_number: 1,
          title: 'Opening Move',
          prose: '<p>Draft text</p>',
          active_version_id: 'VER-NEW',
          versions: [
            { version_id: 'VER-NEW', source: 'ai_refresh', freshness_state: 'fresh', created_at: '2026-04-21T00:00:00Z', manuscript_html: '<p>Draft text</p>' },
            { version_id: 'VER-OLD', source: 'manual_authoring', freshness_state: 'stale', created_at: '2026-04-20T00:00:00Z', manuscript_html: '<p>Older draft words</p>' },
          ],
          chapter_state: 'fresh',
        },
        {
          chapter_id: 'CH-2',
          packet_id: 'CHPK-2',
          chapter_number: 2,
          title: 'Second Chapter',
          prose: '<p>Second prose</p>',
          active_version_id: 'VER-2',
          versions: [{ version_id: 'VER-2', source: 'manual_authoring', freshness_state: 'fresh', created_at: '2026-04-21T00:00:00Z', manuscript_html: '<p>Second prose</p>' }],
          chapter_state: 'fresh',
        },
      ],
    } as never);

    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?chapter_id=CH-1&refresh_run_id=RUN-1&compare_to=VER-OLD');
    await screen.findByTestId('writing-studio-refresh-review-card');
    await user.click(screen.getByRole('button', { name: 'Return to chapter list' }));
    await user.click(await screen.findByTestId('writing-studio-open-CH-2'));
    expect(screen.queryByTestId('writing-studio-refresh-review-card')).not.toBeInTheDocument();
    const preflightCalls = vi.mocked(getPlanningStudioRefreshPreflight).mock.calls.map((call) => call[0]);
    expect(preflightCalls.every((chapterId) => chapterId !== 'CH-2')).toBe(true);
  });

  it('uses writer-facing chapter status labels instead of backend queue jargon', async () => {
    const { getWritingStudioChapters, getPlanningStudioChapterStaleState } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapters: [{
        chapter_id: 'CH-2',
        packet_id: 'CHPK-2',
        chapter_number: 2,
        title: 'Middle Shift',
        prose: '<p>Mid draft</p>',
        active_version_id: 'VER-2',
        versions: [{ version_id: 'VER-2', source: 'ai_refresh', freshness_state: 'stale', created_at: '2026-04-21T00:00:00Z', manuscript_html: '<p>Mid draft</p>' }],
        chapter_state: 'fresh',
      }],
    } as never);
    vi.mocked(getPlanningStudioChapterStaleState).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      chapter_id: 'CH-2',
      packet_id: 'CHPK-2',
      state: 'conflicting',
      active_version: { version_id: 'VER-2', source: 'ai_refresh', freshness_state: 'conflicting' },
      changes: [],
    } as never);
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('writing-studio-signal-state-CH-2')).toHaveTextContent('Conflicting');
  });

  it('fails closed with explicit chapter-list provenance fallback when provenance summary lookup fails', async () => {
    const { getWritingStudioProvenanceSummary } = await import('../api/client');
    vi.mocked(getWritingStudioProvenanceSummary).mockRejectedValueOnce(new Error('provenance unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('writing-studio-signal-provenance-CH-1')).toHaveTextContent('Provenance unavailable');
  });

  it('opens the chapter editor, saves prose, and keeps drafting in the editor', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    expect(screen.getByTestId('writing-studio-chapter-editor')).toBeInTheDocument();
    expect(screen.getByTestId('writing-studio-word-count')).toHaveTextContent('2 words');
    await user.click(screen.getByText('rewrite'));
    await user.click(screen.getByRole('button', { name: 'Save' }));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled());
    expect(addToastMock).toHaveBeenCalledWith('Chapter prose saved.', 'success');
    await waitFor(() => expect(screen.getByTestId('writing-studio-chapter-editor')).toBeInTheDocument());
  });

  it('does not emit success toasts for autosave updates while drafting', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled(), { timeout: 4000 });
    expect(addToastMock).not.toHaveBeenCalledWith('Chapter prose saved.', 'success');
  });

  it('keeps the editor editable and prevents manual save overlap while autosave is in flight', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const deferred = createDeferred<{ ok: boolean; packet: Record<string, unknown>; release_state: Record<string, unknown> }>();
    vi.mocked(saveWritingStudioChapter).mockReturnValueOnce(deferred.promise as never);
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalledTimes(1), { timeout: 4000 });
    expect(vi.mocked(saveWritingStudioChapter).mock.calls[0]?.[1]).toMatchObject({ prose: '<p>Rewritten chapter</p>' });
    await waitFor(() => expect(screen.getByRole('button', { name: 'Save' })).toBeDisabled());
    expect(screen.getByText('Saving…')).toBeInTheDocument();
    expect(screen.getByTestId('mock-editor-disabled')).toHaveTextContent('editable');

    await user.click(screen.getByText('expand'));
    await user.click(screen.getByRole('button', { name: 'Save' }));
    expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalledTimes(1);

    const response = buildDefaultChapterResponse();
    deferred.resolve({
      ok: true,
      packet: response.packets[0],
      release_state: response.release_state,
    });
    await waitFor(() => expect(screen.getByText('Changes not saved yet')).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled();
    expect(addToastMock).not.toHaveBeenCalledWith('Chapter prose saved.', 'success');
  });

  it('shows manual-save-specific inline error text when manual save fails', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(saveWritingStudioChapter).mockRejectedValueOnce(new Error('save failed'));
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByRole('button', { name: 'Save' }));

    await waitFor(() => expect(screen.getByText('Save failed')).toBeInTheDocument());
    expect(screen.queryByText('Autosave paused')).not.toBeInTheDocument();
  });

  it('shows autosave-specific inline error text and keeps editor editable when autosave fails', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(saveWritingStudioChapter).mockRejectedValueOnce(new Error('autosave failed'));
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(screen.getByText('Autosave paused')).toBeInTheDocument(), { timeout: 4000 });
    expect(screen.getByTestId('mock-editor-disabled')).toHaveTextContent('editable');
    expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled();
  });

  it('toggles the read-only reference pane on and off', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByTestId('writing-studio-reference-pane')).toBeInTheDocument();
    await user.click(screen.getByTestId('writing-studio-reference-toggle'));
    expect(screen.queryByTestId('writing-studio-reference-pane')).not.toBeInTheDocument();
  });

  it('shows Blueprint Sections and Planning Documents as reference-only with owning-surface cues', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByTestId('reference-item-blueprint:premise_positioning')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-chapter-packet:CHPK-1')).toBeInTheDocument();
    await user.click(screen.getByTestId('writing-studio-open-CH-1'));
    expect(screen.getByTestId('writing-studio-reference-preview')).toHaveTextContent('Opening Move');
    expect(screen.getByTestId('writing-studio-reference-ownership')).toHaveTextContent('From Planning Studio');
    expect(screen.getByText('Scene Card:')).toBeInTheDocument();
    expect(screen.queryByText('Edit in Blueprint')).not.toBeInTheDocument();
    expect(screen.queryByText('Edit in Planning Studio')).not.toBeInTheDocument();
    expect(screen.queryByText(/Advanced Source/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Writer Actions/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Governance/i)).not.toBeInTheDocument();
  });

  it('surfaces governed writing cues as reachable read-only references', async () => {
    const user = userEvent.setup();
    vi.stubGlobal('fetch', vi.fn((url: string) => {
      const surface = (url as string).split('/').pop() ?? '';
      const emptyBundle = {
        bundle_id: `${surface}-bundle`,
        surface,
        schema_version: 'content.runtime-bundle.v1',
        description: `${surface} test bundle`,
        compactness_model: {},
        items: [],
      };
      if (surface !== 'writing_studio') {
        return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(emptyBundle) });
      }
      return Promise.resolve({
        ok: true,
        status: 200,
        json: () => Promise.resolve({
          ...emptyBundle,
          items: [
            {
              asset_id: 'scene_health',
              family: 'heuristics',
              subfamily: 'writing',
              kind: 'compact_reference',
              label: 'Scene Health',
              summary: 'Keep immediate scene pressure legible.',
              visibility: 'hidden_runtime_support',
              runtime_roles: ['diagnostics'],
              source_asset_path: 'content/test/scene_health.json',
              data: {
                reminders: [
                  'Give the scene a concrete immediate goal.',
                  'Increase friction so success stays uncertain.',
                ],
              },
            },
          ],
        }),
      });
    }));

    renderWithRoute(
      <GovernedContentProvider>
        <WorkstationPage />
      </GovernedContentProvider>,
      '/workstation',
      '/workstation',
    );

    expect(await screen.findByTestId('reference-item-governed-cue-scene_health')).toBeInTheDocument();
    await user.click(screen.getByTestId('reference-item-governed-cue-scene_health'));
    expect(screen.getByTestId('writing-studio-reference-preview')).toHaveTextContent('Scene Health');
    expect(screen.getByTestId('writing-studio-reference-preview')).toHaveTextContent('Give the scene a concrete immediate goal.');
    expect(screen.getByTestId('writing-studio-reference-ownership')).toHaveTextContent('From governed writing cues');
  });

  it('keeps Blueprint-degraded state honest when Blueprint excerpts are unavailable', async () => {
    const { getArtifactDetail, listChildDocuments } = await import('../api/client');
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({ artifact: {} } as never);
    vi.mocked(listChildDocuments).mockResolvedValueOnce({ documents: [], total: 0 } as never);
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByText('No Blueprint excerpts yet. Add section detail in Blueprint when you need reference context here.')).toBeInTheDocument();
    expect(screen.queryByText('Section content will appear here once Blueprint is filled in.')).not.toBeInTheDocument();
  });

  it('restores Blueprint references from legacy seeded artifacts when child documents are absent', async () => {
    const { getArtifacts, getArtifactDetail, listChildDocuments } = await import('../api/client');
    vi.mocked(getArtifacts).mockResolvedValueOnce({
      artifacts: [
        { artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 },
        { artifact_id: 'STRUCT-001', type: 'structure_model', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'CHARMAP-001', type: 'character_map', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'RELMAP-001', type: 'relationship_map', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'WORLD-001', type: 'world_rules', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'SCENES-001', type: 'scene_plan', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'NOTES-001', type: 'planning_notes', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'REV-001', type: 'revision_log', lock_status: 'unlocked', revision_count: 1 },
      ],
    } as never);
    vi.mocked(listChildDocuments).mockResolvedValueOnce({ documents: [], total: 0 } as never);
    vi.mocked(getArtifactDetail).mockImplementation(async (artifactId: string) => {
      if (artifactId === 'SPEC-001') {
        return {
          artifact: {
            metadata: { summary: 'Archive Siege locked flagship Blueprint.' },
            governance: { notes: ['Blueprint remains locked for downstream review.'] },
            mode_metadata: { mode_note: 'Keep the suspense-clipped line pressure visible.' },
          },
        } as never;
      }
      if (artifactId === 'STRUCT-001') {
        return {
          artifact: {
            metadata: { summary: 'Beat scaffold derived from the approved Blueprint.' },
            framework_notes: 'The story runs on a Save the Cat thriller cadence.',
            beat_scaffold: [
              { label: 'Opening image', chapter_title: 'Opening Move' },
              { label: 'Catalyst', chapter_title: 'Middle Shift' },
              { label: 'Final image', chapter_title: 'Closing File' },
            ],
          },
        } as never;
      }
      if (artifactId === 'CHARMAP-001') {
        return {
          artifact: {
            metadata: { summary: 'Character logic stays governed upstream.' },
            entries: [
              { name: 'Mara Vale', role: 'Protagonist' },
              { name: 'Jonah Reed', role: 'Investigative ally' },
            ],
          },
        } as never;
      }
      if (artifactId === 'RELMAP-001') {
        return {
          artifact: {
            entries: [{ label: 'Frictional alliance', dynamic: 'Truth first, trust second.' }],
          },
        } as never;
      }
      if (artifactId === 'WORLD-001') {
        return {
          artifact: {
            metadata: { summary: 'World rules define what records can change and what breaks.' },
            entries: [{ domain: 'records', rule: 'Every rewrite leaves a visible checksum scar.' }],
          },
        } as never;
      }
      if (artifactId === 'SCENES-001') {
        return {
          artifact: {
            metadata: { summary: 'Chapter spine tracks the governed chapter path.' },
            rows: [
              { chapter_number: 1, title: 'Opening Move', structure_role: 'Opening image' },
              { chapter_number: 2, title: 'Middle Shift', structure_role: 'Catalyst' },
              { chapter_number: 3, title: 'Closing File', structure_role: 'Final image' },
            ],
          },
        } as never;
      }
      if (artifactId === 'NOTES-001') {
        return {
          artifact: {
            notes: [
              { label: 'Runtime posture', text: 'Keep pressure clipped and scene-led.' },
              { label: 'Revision guardrail', text: 'Do not soften the public-truth stakes.' },
            ],
          },
        } as never;
      }
      if (artifactId === 'REV-001') {
        return {
          artifact: {
            metadata: { summary: 'Revision guardrails were captured after editorial review.' },
            passes: [{ summary: 'Tightened evidentiary stakes without softening the thriller pace.' }],
          },
        } as never;
      }
      return { artifact: {} } as never;
    });

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-blueprint:cast')).toBeInTheDocument();
    expect(screen.queryByText('No Blueprint excerpts yet. Add section detail in Blueprint when you need reference context here.')).not.toBeInTheDocument();
  });

  it('recovers Blueprint references from legacy artifacts even when no spec artifact is resolved', async () => {
    const { getArtifacts, getArtifactDetail, listChildDocuments } = await import('../api/client');
    vi.mocked(getArtifacts).mockResolvedValueOnce({
      artifacts: [
        { artifact_id: 'STRUCT-001', type: 'structure_model', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'CHARMAP-001', type: 'character_map', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'RELMAP-001', type: 'relationship_map', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'WORLD-001', type: 'world_rules', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'SCENES-001', type: 'scene_plan', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'NOTES-001', type: 'planning_notes', lock_status: 'unlocked', revision_count: 1 },
        { artifact_id: 'REV-001', type: 'revision_log', lock_status: 'unlocked', revision_count: 1 },
      ],
    } as never);
    vi.mocked(listChildDocuments).mockResolvedValueOnce({ documents: [], total: 0 } as never);
    vi.mocked(getArtifactDetail).mockImplementation(async (artifactId: string) => {
      if (artifactId === 'STRUCT-001') {
        return {
          artifact: {
            metadata: { summary: 'Beat scaffold derived from the approved Blueprint.' },
            framework_notes: 'The story runs on a Save the Cat thriller cadence.',
            beat_scaffold: [
              { label: 'Opening image', chapter_title: 'Opening Move' },
              { label: 'Catalyst', chapter_title: 'Middle Shift' },
              { label: 'Final image', chapter_title: 'Closing File' },
            ],
          },
        } as never;
      }
      if (artifactId === 'CHARMAP-001') {
        return {
          artifact: {
            metadata: { summary: 'Character logic stays governed upstream.' },
            entries: [
              { name: 'Mara Vale', role: 'Protagonist' },
              { name: 'Jonah Reed', role: 'Investigative ally' },
            ],
          },
        } as never;
      }
      if (artifactId === 'RELMAP-001') {
        return {
          artifact: {
            entries: [{ label: 'Frictional alliance', dynamic: 'Truth first, trust second.' }],
          },
        } as never;
      }
      if (artifactId === 'WORLD-001') {
        return {
          artifact: {
            metadata: { summary: 'World rules define what records can change and what breaks.' },
            entries: [{ domain: 'records', rule: 'Every rewrite leaves a visible checksum scar.' }],
          },
        } as never;
      }
      if (artifactId === 'SCENES-001') {
        return {
          artifact: {
            metadata: { summary: 'Chapter spine tracks the governed chapter path.' },
            rows: [
              { chapter_number: 1, title: 'Opening Move', structure_role: 'Opening image' },
              { chapter_number: 2, title: 'Middle Shift', structure_role: 'Catalyst' },
              { chapter_number: 3, title: 'Closing File', structure_role: 'Final image' },
            ],
          },
        } as never;
      }
      if (artifactId === 'NOTES-001') {
        return {
          artifact: {
            notes: [
              { label: 'Runtime posture', text: 'Keep pressure clipped and scene-led.' },
              { label: 'Revision guardrail', text: 'Do not soften the public-truth stakes.' },
            ],
          },
        } as never;
      }
      if (artifactId === 'REV-001') {
        return {
          artifact: {
            metadata: { summary: 'Revision guardrails were captured after editorial review.' },
            passes: [{ summary: 'Tightened evidentiary stakes without softening the thriller pace.' }],
          },
        } as never;
      }
      return { artifact: {} } as never;
    });

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByTestId('writing-studio-page')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-blueprint:cast')).toBeInTheDocument();
    expect(screen.queryByText('Blueprint is required before Writing Studio can open')).not.toBeInTheDocument();
  });

  it('shows an explicit error state when chapter packets fail to load and recovers on retry', async () => {
    const { getChapterPackets } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getChapterPackets).mockRejectedValueOnce(new Error('Chapter packets unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: chapter packets\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('writing-studio-chapter-list')).toBeInTheDocument());
  });

  it('shows an explicit error state when planning materials fail to load and recovers on retry', async () => {
    const { getPlanningGrid } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getPlanningGrid).mockRejectedValueOnce(new Error('Planning unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: planning materials\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-chapter-packet:CHPK-1')).toBeInTheDocument());
  });

  it('shows an explicit error state when Blueprint references fail to load and recovers on retry', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(listChildDocuments).mockRejectedValueOnce(new Error('Child docs unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: Blueprint references\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument());
  });

  it('shows an explicit error state when Blueprint status fails to load and recovers on retry', async () => {
    const { getArtifacts } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getArtifacts).mockRejectedValueOnce(new Error('Blueprint status unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: Blueprint status\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument());
  });

  it('shows an explicit error state when Blueprint details fail to load and recovers on retry', async () => {
    const { getArtifactDetail } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockRejectedValueOnce(new Error('Blueprint details unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: Blueprint details\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:story_structure')).toBeInTheDocument());
  });

  it('blocks Writing Studio if the project Blueprint is missing instead of opening in a degraded state', async () => {
    const { getArtifacts } = await import('../api/client');
    vi.mocked(getArtifacts).mockResolvedValueOnce({ artifacts: [] } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Blueprint is required before Writing Studio can open')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-chapter-list')).not.toBeInTheDocument();
  });

  it('routes chapter-packet dependency gaps to Planning Studio', async () => {
    const { getWritingStudioChapters } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({ project_id: 'PROJ-001', chapters: [] } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('No chapters ready yet')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Planning Studio' })).toBeInTheDocument();
  });

  it('routes chapter-packet dependency gaps to Blueprint when Blueprint is unlocked/required', async () => {
    const { getWritingStudioChapters, getProjectHandoffState } = await import('../api/client');
    vi.mocked(getProjectHandoffState).mockResolvedValueOnce({
      spec_locked: false,
      planning_ready: false,
      project_lifecycle: 'blueprint_in_progress',
      draft_ready: false,
      actions: { draft: { allowed: false, reasons: ['Blueprint must be locked before drafting.'] } },
    } as never);
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({ project_id: 'PROJ-001', chapters: [] } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('No chapters ready yet')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
  });

  it('routes chapter-packet dependency gaps to Planning Studio when Blueprint is locked but planning is missing', async () => {
    const { getWritingStudioChapters, getProjectHandoffState } = await import('../api/client');
    vi.mocked(getProjectHandoffState).mockResolvedValueOnce({
      spec_locked: true,
      planning_ready: false,
      project_lifecycle: 'planning_in_progress',
      draft_ready: false,
      actions: { draft: { allowed: false, reasons: ['Chapter packets have not been bootstrapped yet.'] } },
      recommended_surfaces: [{ surface: 'planning-studio', label: 'Planning Studio', reason: 'Create chapter packets first.', priority: 1, params: {} }],
    } as never);
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({ project_id: 'PROJ-001', chapters: [] } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('No chapters ready yet')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Planning Studio' })).toBeInTheDocument();
  });
});
