import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';
import { useAppStore } from '../store/appStore';

const addToastMock = vi.fn();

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
    artifact: { title: 'Archive Siege', genre: 'Thriller', premise: 'A city archive becomes a weapon.', tone: 'Pressured' },
  }),
  getChapterPackets: vi.fn().mockResolvedValue({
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
  updateChapterPacket: vi.fn().mockResolvedValue({ ok: true, packet: {}, release_state: {} }),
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
    useAppStore.setState({ addToast: addToastMock });
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('shows a truthful initial save-state label for persisted chapter prose', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    expect(screen.getByText('Previously saved draft loaded')).toBeInTheDocument();
    expect(screen.queryByText('No saves in this session yet')).not.toBeInTheDocument();
  });

  it('starts in the chapter list state', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('writing-studio-chapter-list')).toBeInTheDocument();
    expect(screen.getAllByText('Opening Move').length).toBeGreaterThan(0);
    expect(screen.getByTestId('writing-studio-signal-state-CHPK-1')).toHaveTextContent('Planned');
    expect(screen.getByTestId('writing-studio-signal-words-CHPK-1')).toHaveTextContent('2 words');
  });

  it('opens the chapter editor, saves prose, and keeps drafting in the editor', async () => {
    const { updateChapterPacket } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    expect(screen.getByTestId('writing-studio-chapter-editor')).toBeInTheDocument();
    expect(screen.getByTestId('writing-studio-word-count')).toHaveTextContent('2 words');
    await user.click(screen.getByText('rewrite'));
    await user.click(screen.getByRole('button', { name: 'Save now' }));

    await waitFor(() => expect(vi.mocked(updateChapterPacket)).toHaveBeenCalled());
    expect(addToastMock).toHaveBeenCalledWith('Chapter prose saved.', 'success');
    await waitFor(() => expect(screen.getByTestId('writing-studio-chapter-editor')).toBeInTheDocument());
  });

  it('does not emit success toasts for autosave updates while drafting', async () => {
    const { updateChapterPacket } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(vi.mocked(updateChapterPacket)).toHaveBeenCalled(), { timeout: 4000 });
    expect(addToastMock).not.toHaveBeenCalledWith('Chapter prose saved.', 'success');
  });

  it('keeps the editor editable and prevents manual save overlap while autosave is in flight', async () => {
    const { updateChapterPacket } = await import('../api/client');
    const deferred = createDeferred<{ ok: boolean; packet: Record<string, unknown>; release_state: Record<string, unknown> }>();
    vi.mocked(updateChapterPacket).mockReturnValueOnce(deferred.promise as never);
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(vi.mocked(updateChapterPacket)).toHaveBeenCalledTimes(1), { timeout: 4000 });
    expect(vi.mocked(updateChapterPacket).mock.calls[0]?.[1]).toMatchObject({ manuscriptHtml: '<p>Rewritten chapter</p>' });
    await waitFor(() => expect(screen.getByRole('button', { name: 'Save now' })).toBeDisabled());
    expect(screen.getByText('Saving changes…')).toBeInTheDocument();
    expect(screen.getByTestId('mock-editor-disabled')).toHaveTextContent('editable');

    await user.click(screen.getByText('expand'));
    await user.click(screen.getByRole('button', { name: 'Save now' }));
    expect(vi.mocked(updateChapterPacket)).toHaveBeenCalledTimes(1);

    deferred.resolve({ ok: true, packet: {}, release_state: {} });
    await waitFor(() => expect(screen.getByText('Changes not saved yet')).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Save now' })).toBeEnabled();
    expect(addToastMock).not.toHaveBeenCalledWith('Chapter prose saved.', 'success');
  });

  it('shows manual-save-specific inline error text when manual save fails', async () => {
    const { updateChapterPacket } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(updateChapterPacket).mockRejectedValueOnce(new Error('save failed'));
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    await user.click(screen.getByRole('button', { name: 'Save now' }));

    await waitFor(() => expect(screen.getByText('Save failed. Try Save now again.')).toBeInTheDocument());
    expect(screen.queryByText('Autosave paused. Use Save now to retry.')).not.toBeInTheDocument();
  });

  it('shows autosave-specific inline error text and keeps editor editable when autosave fails', async () => {
    const { updateChapterPacket } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(updateChapterPacket).mockRejectedValueOnce(new Error('autosave failed'));
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await user.click(await screen.findByTestId('writing-studio-open-CHPK-1'));
    await user.click(screen.getByText('rewrite'));

    await waitFor(() => expect(screen.getByText('Autosave paused. Use Save now to retry.')).toBeInTheDocument(), { timeout: 4000 });
    expect(screen.getByTestId('mock-editor-disabled')).toHaveTextContent('editable');
    expect(screen.getByRole('button', { name: 'Save now' })).toBeEnabled();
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
    await user.click(screen.getByTestId('writing-studio-open-CHPK-1'));
    expect(screen.getByTestId('writing-studio-reference-preview')).toHaveTextContent('Opening Move');
    expect(screen.getByTestId('writing-studio-reference-ownership')).toHaveTextContent('From Planning Studio');
    expect(screen.getByText('Scene Card:')).toBeInTheDocument();
    expect(screen.queryByText('Edit in Blueprint')).not.toBeInTheDocument();
    expect(screen.queryByText('Edit in Planning Studio')).not.toBeInTheDocument();
    expect(screen.queryByText(/Advanced Source/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Writer Actions/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Governance/i)).not.toBeInTheDocument();
  });

  it('uses a non-ambiguous chapter open CTA label', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByText('Open chapter')).toBeInTheDocument();
    expect(screen.queryByText('Draft chapter')).not.toBeInTheDocument();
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

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:premise_positioning')).toBeInTheDocument());
  });

  it('shows an explicit error state when Blueprint status fails to load and recovers on retry', async () => {
    const { getArtifacts } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getArtifacts).mockRejectedValueOnce(new Error('Blueprint status unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: Blueprint status\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:premise_positioning')).toBeInTheDocument());
  });

  it('shows an explicit error state when Blueprint details fail to load and recovers on retry', async () => {
    const { getArtifactDetail } = await import('../api/client');
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockRejectedValueOnce(new Error('Blueprint details unavailable'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Couldn’t load Writing Studio')).toBeInTheDocument();
    expect(screen.getByText(/Retry to restore: Blueprint details\./i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Retry' }));

    await waitFor(() => expect(screen.getByTestId('reference-item-blueprint:premise_positioning')).toBeInTheDocument());
  });

  it('blocks Writing Studio if the project Blueprint is missing instead of opening in a degraded state', async () => {
    const { getArtifacts } = await import('../api/client');
    vi.mocked(getArtifacts).mockResolvedValueOnce({ artifacts: [] } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    expect(await screen.findByText('Blueprint is required before Writing Studio can open')).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-chapter-list')).not.toBeInTheDocument();
  });
});
