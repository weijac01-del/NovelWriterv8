import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';

const mockNavigate = vi.fn();

vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual<typeof import('react-router-dom')>('react-router-dom');
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({ isSpecLocked: true }),
}));

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [{ artifact_id: 'SPEC-1', type: 'novel_spec' }] }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    rows: [],
    sequence_notes: '',
    planning_notes: '',
  }),
  getChapterPackets: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    packets: [
      {
        artifact_id: 'CHPK-1',
        packet_id: 'CHPK-1',
        chapter_id: 'CH-1',
        chapter_number: 1,
        title: 'Opening Move',
        queue_state: 'planned',
        approval_status: 'pending',
        spec_id: 'SPEC-1',
        spec_revision_id: 'SPEC-1',
        planning_row_id: 'ROW-1',
        planning_snapshot: { planning_notes: 'Packet notes' },
        trace_metadata: {},
        manuscript_html: '<p>Draft</p>',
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
      },
    ],
    release_state: { ready: false, approved_count: 0, total_count: 1, blockers: [] },
  }),
  getPlanningStaleQueue: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    count: 1,
    chapters: [
      {
        chapter_id: 'CH-1',
        packet_id: 'CHPK-1',
        chapter_number: 1,
        title: 'Opening Move',
        state: 'stale',
        active_version_id: 'CDV-1',
        active_version_source: 'ai_composition',
        changes: [
          { key: 'blueprint_revision_id', previous: 'SPEC-1', current: 'SPEC-2', impact: 'stale' },
        ],
        queue_state: 'continuity_review',
        approval_status: 'pending',
      },
    ],
  }),
  getRefreshPreflight: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    requires_manual_edit_loss_warning: true,
    manual_word_count: 85,
    manual_added_words: 31,
    active_version_source: 'manual_authoring',
    active_version_id: 'CDV-1',
    ai_base_version_id: 'CDV-0',
    reason: 'Active draft contains meaningful manual-authored prose layered onto an AI base version.',
  }),
  composeChapter: vi.fn().mockResolvedValue({
    run_id: 'CRUN-1',
    snapshot_id: 'CSNAP-1',
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    status: 'succeeded',
    version_id: 'CDV-2',
    operation_receipt_id: 'RECEIPT-1',
    initiated_at: '2026-04-21T00:00:00Z',
    completed_at: '2026-04-21T00:00:01Z',
    error: null,
    writing_studio_path: '/workstation?chapter_id=CH-1&compose_run_id=CRUN-1&focus=provenance',
  }),
  refreshChapter: vi.fn().mockResolvedValue({
    run_id: 'RRUN-1',
    snapshot_id: 'CSNAP-2',
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    status: 'succeeded',
    version_id: 'CDV-3',
    operation_receipt_id: 'RECEIPT-2',
    initiated_at: '2026-04-21T00:00:00Z',
    completed_at: '2026-04-21T00:00:01Z',
    error: null,
    writing_studio_path: '/workstation?chapter_id=CH-1&refresh_run_id=RRUN-1&focus=provenance',
  }),
  preflightRefreshChapters: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    requested_chapter_ids: ['CH-1'],
    eligible_chapter_ids: ['CH-1'],
    ineligible_chapter_ids: [],
    rows: [{ chapter_id: 'CH-1', packet_id: 'CHPK-1', eligible: true, reasons: [] }],
  }),
  refreshChapters: vi.fn().mockResolvedValue({
    run: {
      document_type: 'batch_refresh_run',
      run_id: 'BRRUN-1',
      project_id: 'PROJ-001',
      operation_family: 'batch_chapter_refresh',
      status: 'succeeded',
      initiated_at: '2026-04-21T00:00:00Z',
      completed_at: '2026-04-21T00:00:01Z',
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
        run_id: 'BRRUN-1',
        project_id: 'PROJ-001',
        requested_order_index: 0,
        chapter_id: 'CH-1',
        packet_id: 'CHPK-1',
        status: 'succeeded',
        version_id: 'CDV-3',
        operation_receipt_id: 'OREC-3',
        prior_version_id: 'CDV-2',
        compare_version_id: 'CDV-2',
        writing_studio_path: '/workstation?chapter_id=CH-1&refresh_run_id=RRUN-1&compare_to=CDV-2',
        error: null,
      }],
    },
  }),
  getChapterComposeRun: vi.fn().mockResolvedValue({
    run_id: 'CRUN-1',
    snapshot_id: 'CSNAP-1',
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    operation_family: 'chapter_composition',
    status: 'succeeded',
    version_id: 'CDV-2',
    operation_receipt_id: 'RECEIPT-1',
    initiated_at: '2026-04-21T00:00:00Z',
    completed_at: '2026-04-21T00:00:01Z',
    error: null,
    writing_studio_path: '/workstation?chapter_id=CH-1&compose_run_id=CRUN-1&focus=provenance',
    snapshot: null,
    lookup_mode: 'latest_terminal',
  }),
  getChapterRefreshRun: vi.fn().mockResolvedValue({
    run_id: 'RRUN-1',
    snapshot_id: 'CSNAP-2',
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    operation_family: 'chapter_refresh',
    status: 'succeeded',
    version_id: 'CDV-3',
    operation_receipt_id: 'RECEIPT-2',
    initiated_at: '2026-04-21T00:00:00Z',
    completed_at: '2026-04-21T00:00:01Z',
    error: null,
    writing_studio_path: '/workstation?chapter_id=CH-1&refresh_run_id=RRUN-1&focus=provenance',
    snapshot: null,
    lookup_mode: 'latest_terminal',
  }),
  bootstrapChapterPackets: vi.fn(),
  updatePlanningRow: vi.fn(),
  updateChapterPacketPlanning: vi.fn(),
  updatePlanningDocumentNotes: vi.fn(),
}));

describe('Planning Studio stale queue and Flow Through', () => {
  beforeEach(() => {
    mockNavigate.mockReset();
  });

  it('renders stale queue with status and changes', async () => {
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByTestId('planning-stale-queue-card')).toBeInTheDocument();
    expect(screen.getByTestId('stale-queue-item-CH-1')).toHaveTextContent('stale');
    expect(screen.getByText(/blueprint_revision_id: SPEC-1 → SPEC-2 \(stale\)/i)).toBeInTheDocument();
  });

  it('renders preflight warning before refresh and allows Flow Through', async () => {
    const { refreshChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByRole('button', { name: 'Review & Flow Through' }));
    await user.click(await screen.findByRole('button', { name: 'Flow Through' }));

    expect(await screen.findByTestId('refresh-preflight-warning-CH-1')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Proceed with Flow Through' }));
    await waitFor(() => expect(vi.mocked(refreshChapter)).toHaveBeenCalledWith('PROJ-001', {
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
    }));
  });

  it('starts compose and routes to Writing Studio on success', async () => {
    const { composeChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    await user.click(screen.getByRole('button', { name: 'Compose Chapter' }));

    await waitFor(() => expect(vi.mocked(composeChapter)).toHaveBeenCalled());
    await waitFor(() => expect(mockNavigate).toHaveBeenCalled());
  });

  it('surfaces explicit deferred capability notes for composition and Flow Through', async () => {
    renderWithProviders(<PlanningHubPage />);
    await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1');
    expect(
      screen.getByText(/partial-chapter composition is not available in this release/i),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/does not migrate manual edits automatically/i),
    ).toBeInTheDocument();
  });

  it('shows empty queue state', async () => {
    const { getPlanningStaleQueue } = await import('../api/client');
    vi.mocked(getPlanningStaleQueue).mockResolvedValueOnce({ project_id: 'PROJ-001', count: 0, chapters: [] } as never);
    renderWithProviders(<PlanningHubPage />);
    const empty = await screen.findByTestId('planning-stale-queue-empty');
    expect(empty).toBeInTheDocument();
    expect(empty).toHaveTextContent(/AI-composed or AI-refreshed/i);
  });

  it('shows queue error state', async () => {
    const { getPlanningStaleQueue } = await import('../api/client');
    vi.mocked(getPlanningStaleQueue).mockRejectedValueOnce(new Error('queue unavailable'));
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByText('Stale queue unavailable')).toBeInTheDocument();
  });

  it('recovers refresh truth from chapter-scoped refresh-run lookup after initiation error', async () => {
    const { refreshChapter, getChapterRefreshRun } = await import('../api/client');
    vi.mocked(refreshChapter).mockRejectedValueOnce(new Error('initiation failed'));
    vi.mocked(getChapterRefreshRun).mockResolvedValueOnce({
      run_id: 'RRUN-RECOVER',
      snapshot_id: 'CSNAP-RECOVER',
      project_id: 'PROJ-001',
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      operation_family: 'chapter_refresh',
      status: 'committed_pending_finalization',
      version_id: 'CDV-9',
      operation_receipt_id: 'OREC-9',
      initiated_at: '2026-04-21T00:00:00Z',
      completed_at: '2026-04-21T00:00:01Z',
      error: 'Chapter version committed; lifecycle finalization incomplete.',
      writing_studio_path: '/workstation?chapter_id=CH-1&refresh_run_id=RRUN-RECOVER&focus=provenance',
      snapshot: null,
      lookup_mode: 'latest_terminal',
    } as never);
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByRole('button', { name: 'Review & Flow Through' }));
    await user.click(await screen.findByRole('button', { name: 'Flow Through' }));
    await user.click(await screen.findByRole('button', { name: 'Proceed with Flow Through' }));

    await waitFor(() => expect(vi.mocked(getChapterRefreshRun)).toHaveBeenCalledWith('CH-1', 'PROJ-001'));
    expect(await screen.findByTestId('planning-operation-banner-refresh-CH-1')).toHaveTextContent(
      /finalization is still in progress/i,
    );
    expect(screen.queryByText(/Flow Through failed with no recoverable run state/i)).not.toBeInTheDocument();
    await waitFor(() => expect(mockNavigate).toHaveBeenCalled());
  });

  it('uses refresh-run lookup when initiation returns non-clean status', async () => {
    const { refreshChapter, getChapterRefreshRun } = await import('../api/client');
    vi.mocked(refreshChapter).mockResolvedValueOnce({
      run_id: 'RRUN-FAILED',
      snapshot_id: 'CSNAP-FAILED',
      project_id: 'PROJ-001',
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      status: 'failed',
      version_id: null,
      operation_receipt_id: 'OREC-FAIL',
      initiated_at: '2026-04-21T00:00:00Z',
      completed_at: '2026-04-21T00:00:01Z',
      error: 'gate blocked',
      writing_studio_path: null,
    } as never);
    vi.mocked(getChapterRefreshRun).mockResolvedValueOnce({
      run_id: 'RRUN-FAILED',
      snapshot_id: 'CSNAP-FAILED',
      project_id: 'PROJ-001',
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      operation_family: 'chapter_refresh',
      status: 'failed',
      version_id: null,
      operation_receipt_id: 'OREC-FAIL',
      initiated_at: '2026-04-21T00:00:00Z',
      completed_at: '2026-04-21T00:00:01Z',
      error: 'gate blocked',
      writing_studio_path: null,
      snapshot: null,
      lookup_mode: 'latest_terminal',
    } as never);

    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);
    await user.click(await screen.findByRole('button', { name: 'Review & Flow Through' }));
    await user.click(await screen.findByRole('button', { name: 'Flow Through' }));
    await user.click(await screen.findByRole('button', { name: 'Proceed with Flow Through' }));

    await waitFor(() => expect(vi.mocked(getChapterRefreshRun)).toHaveBeenCalledWith('CH-1', 'PROJ-001'));
    expect(await screen.findByTestId('planning-operation-banner-refresh-CH-1')).toHaveTextContent(/failed/i);
  });

  it('recovers compose truth from chapter-scoped compose-run lookup after initiation error', async () => {
    const { composeChapter, getChapterComposeRun } = await import('../api/client');
    vi.mocked(composeChapter).mockRejectedValueOnce(new Error('compose initiation failed'));
    vi.mocked(getChapterComposeRun).mockResolvedValueOnce({
      run_id: 'CRUN-RECOVER',
      snapshot_id: 'CSNAP-RECOVER',
      project_id: 'PROJ-001',
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      operation_family: 'chapter_composition',
      status: 'running',
      version_id: null,
      operation_receipt_id: 'OREC-4',
      initiated_at: '2026-04-21T00:00:00Z',
      completed_at: null,
      error: null,
      writing_studio_path: null,
      snapshot: null,
      lookup_mode: 'running',
    } as never);
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    await user.click(screen.getByRole('button', { name: 'Compose Chapter' }));

    await waitFor(() => expect(vi.mocked(getChapterComposeRun)).toHaveBeenCalledWith('CH-1', 'PROJ-001'));
    expect(await screen.findByTestId('planning-operation-banner-compose-CH-1')).toHaveTextContent(
      /compose run is still running/i,
    );
  });

  it('routes to Writing Studio from recovered compose run truth when path exists', async () => {
    const { composeChapter, getChapterComposeRun } = await import('../api/client');
    vi.mocked(composeChapter).mockRejectedValueOnce(new Error('compose initiation failed'));
    vi.mocked(getChapterComposeRun).mockResolvedValueOnce({
      run_id: 'CRUN-RECOVER-2',
      snapshot_id: 'CSNAP-RECOVER-2',
      project_id: 'PROJ-001',
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      operation_family: 'chapter_composition',
      status: 'succeeded',
      version_id: 'CDV-99',
      operation_receipt_id: 'OREC-99',
      initiated_at: '2026-04-21T00:00:00Z',
      completed_at: '2026-04-21T00:00:01Z',
      error: null,
      writing_studio_path: '/workstation?chapter_id=CH-1&compose_run_id=CRUN-RECOVER-2&focus=provenance',
      snapshot: null,
      lookup_mode: 'latest_terminal',
    } as never);

    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);
    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    await user.click(screen.getByRole('button', { name: 'Compose Chapter' }));

    await waitFor(() => expect(vi.mocked(getChapterComposeRun)).toHaveBeenCalledWith('CH-1', 'PROJ-001'));
    await waitFor(() => expect(mockNavigate).toHaveBeenCalled());
  });

  it('batch launches with only eligible chapters from latest preflight result', async () => {
    const { preflightRefreshChapters, refreshChapters } = await import('../api/client');
    vi.mocked(preflightRefreshChapters).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      requested_chapter_ids: ['CH-1', 'CH-2'],
      eligible_chapter_ids: ['CH-1'],
      ineligible_chapter_ids: ['CH-2'],
      rows: [
        { chapter_id: 'CH-1', packet_id: 'CHPK-1', eligible: true, reasons: [] },
        { chapter_id: 'CH-2', packet_id: 'CHPK-2', eligible: false, reasons: ['Chapter is not AI-composed or AI-refreshed.'] },
      ],
    } as never);
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByLabelText('Select CH-1 for batch Flow Through'));
    await user.click(screen.getByRole('button', { name: 'Batch Flow Through selected' }));

    await waitFor(() => expect(vi.mocked(preflightRefreshChapters)).toHaveBeenCalled());
    await waitFor(() => expect(vi.mocked(refreshChapters)).toHaveBeenCalledWith('PROJ-001', ['CH-1']));
  });
});
