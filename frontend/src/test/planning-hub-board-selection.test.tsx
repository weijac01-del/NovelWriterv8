import { describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';
import { plainTextToRichTextHtml, richTextToPlainText } from '../utils/richText';

function plainTextFromHtml(value: string): string {
  return richTextToPlainText(value);
}

function plainTextToHtml(value: string): string {
  return plainTextToRichTextHtml(value);
}

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: ({
    content,
    onChange,
    ariaLabel,
  }: {
    content: string;
    onChange: (value: string) => void;
    ariaLabel?: string;
  }) => (
    <textarea
      aria-label={ariaLabel ?? 'Rich text editor'}
      value={plainTextFromHtml(content)}
      onChange={(event) => onChange(plainTextToHtml(event.target.value))}
    />
  ),
}));

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-1', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    sequence_notes: 'Move the breach reveal later so the chapter handoff lands harder.',
    planning_notes: 'Draft the packet only after continuity evidence is locked.',
    rows: [
      {
        id: 'ROW-1',
        order: 1,
        spec_id: 'SPEC-1',
        chapter_number: 1,
        title: 'Opening Move',
        structure_role: 'Act I',
        pov: 'Maya',
        target_words: 2500,
        status: 'planned',
        notes: 'Introduce the breach.',
      },
      {
        id: 'ROW-2',
        order: 2,
        spec_id: 'SPEC-1',
        chapter_number: 2,
        title: 'Audit Pressure',
        structure_role: 'Act I escalation',
        pov: 'Jonah',
        target_words: 2700,
        status: 'planned',
        notes: 'Audit the ledger and expose the tampering.',
      },
    ],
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
      {
        artifact_id: 'CHPK-2',
        packet_id: 'CHPK-2',
        chapter_id: 'CH-2',
        chapter_number: 2,
        title: 'Audit Pressure',
        queue_state: 'planned',
        approval_status: 'pending',
        spec_id: 'SPEC-1',
        spec_revision_id: 'SPEC-1',
        planning_row_id: 'ROW-2',
        planning_snapshot: { planning_notes: 'Ledger notes' },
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
    release_state: { ready: false, approved_count: 0, total_count: 2, blockers: [] },
  }),
  getPlanningStaleQueue: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', count: 0, chapters: [] }),
  getRefreshPreflight: vi.fn().mockResolvedValue({ requires_manual_edit_loss_warning: false, reason: 'n/a', project_id: 'PROJ-001', chapter_id: 'CH-1', packet_id: 'CHPK-1', manual_word_count: 0 }),
  composeChapter: vi.fn(),
  refreshChapter: vi.fn(),
  getChapterComposeRun: vi.fn(),
  getChapterRefreshRun: vi.fn(),
  updatePlanningRow: vi.fn().mockResolvedValue({ ok: true }),
  updateChapterPacketPlanning: vi.fn().mockResolvedValue({ ok: true }),
  updatePlanningDocumentNotes: vi.fn().mockResolvedValue({ ok: true }),
  bootstrapChapterPackets: vi.fn().mockResolvedValue({ ok: true }),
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

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({ isSpecLocked: true }),
}));

describe('Planning Studio', () => {
  it('renders a planning-document list and selected editor', async () => {
    renderWithProviders(<PlanningHubPage />);

    expect(await screen.findByText('Planning Studio')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-list')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-item-scene-card:ROW-1')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-item-scene-card:ROW-2')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-item-chapter-packet:CHPK-1')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-item-chapter-packet:CHPK-2')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-item-sequence-notes')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-item-planning-notes')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-editor')).toBeInTheDocument();
    expect(screen.getByTestId('planning-authoring-status-note')).toHaveTextContent(
      'Status badges show Planning Studio authoring coverage from live writable fields only.',
    );
    expect(screen.getAllByText(/Authoring /i).length).toBeGreaterThan(0);
    expect(screen.queryByText('Open in editor')).not.toBeInTheDocument();
  });

  it('lets the writer switch from a scene card to a chapter packet editor', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    expect(screen.getByLabelText('Chapter Packet Title')).toBeInTheDocument();
    expect(screen.getByLabelText('Chapter Drafting Notes')).toHaveValue('Packet notes');
  });

  it('uses writer-facing scene-note labeling instead of watchpoint jargon', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-scene-card:ROW-1'));
    expect(screen.getByLabelText('Scene Drafting Notes')).toBeInTheDocument();
    expect(screen.getByLabelText('Scene Drafting Notes')).toHaveValue('Introduce the breach.');
    expect(screen.queryByLabelText('Scene Purpose & Watchpoints')).not.toBeInTheDocument();
  });

  it('saves chapter packets inside Planning Studio instead of routing them into Writing Studio', async () => {
    const { updateChapterPacketPlanning } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    await user.type(screen.getByLabelText('Chapter Drafting Notes'), 'updated');
    await user.click(screen.getByRole('button', { name: 'Save Chapter Packet' }));

    await waitFor(() => expect(vi.mocked(updateChapterPacketPlanning)).toHaveBeenCalled());
    expect(vi.mocked(updateChapterPacketPlanning)).toHaveBeenCalledWith(
      'CHPK-1',
      {
        title: 'Opening Move',
        planning_notes: expect.stringContaining('<p>Packet notesupdated</p>'),
      },
      'PROJ-001',
    );
    expect(screen.queryByRole('link', { name: /Writing Studio/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Writing Studio/i })).not.toBeInTheDocument();
  });

  it('saves scene drafting notes through the planning row update path as editor HTML', async () => {
    const { updatePlanningRow } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-scene-card:ROW-1'));
    await user.type(screen.getByLabelText('Scene Drafting Notes'), 'Revised');
    await user.click(screen.getByRole('button', { name: 'Save Scene Card' }));

    await waitFor(() => expect(vi.mocked(updatePlanningRow)).toHaveBeenCalled());
    expect(vi.mocked(updatePlanningRow)).toHaveBeenCalledWith(
      'ROW-1',
      {
        title: 'Opening Move',
        pov: 'Maya',
        structure_role: 'Act I',
        target_words: 2500,
        notes: expect.stringContaining('<p>Introduce the breach.Revised</p>'),
      },
      expect.objectContaining({ projectId: 'PROJ-001' }),
    );
  });

  it('keeps Sequence Notes editable in Planning Studio as a bounded planning document', async () => {
    const { updatePlanningDocumentNotes } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-sequence-notes'));
    const editor = screen.getByTestId('planning-document-editor');
    const sequenceNotesField = within(editor).getByRole('textbox', { name: 'Sequence Notes' });
    expect(within(editor).getAllByRole('heading', { name: 'Sequence Notes' }).length).toBeGreaterThan(0);
    expect(sequenceNotesField).toHaveValue(
      'Move the breach reveal later so the chapter handoff lands harder.',
    );
    expect(sequenceNotesField).toHaveClass('planning-notes-textarea');

    await user.type(
      sequenceNotesField,
      ' Keep the transition between Chapters 3 and 4 explicit.',
    );
    await user.click(screen.getByRole('button', { name: 'Save notes' }));

    await waitFor(() => expect(vi.mocked(updatePlanningDocumentNotes)).toHaveBeenCalledWith(
      'sequence_notes',
      {
        notes: expect.stringContaining('Keep the transition between Chapters 3 and 4 explicit.'),
      },
      expect.anything(),
    ));
    expect(screen.getByTestId('planning-notes-posture-sequence_notes')).toHaveTextContent(
      'Single notes body only',
    );
    expect(screen.getByTestId('planning-document-contract-sequence_notes')).toHaveTextContent(
      'Singleton sequence-level stitching notes',
    );
  });

  it('auto-selects a visible item when switching list filters', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByRole('button', { name: 'Scene Cards' }));
    expect(screen.getByLabelText('Scene Label')).toBeInTheDocument();
    expect(screen.getByRole('tablist', { name: 'Planning document groups' })).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Chapter Packets' }));
    expect(screen.getByLabelText('Chapter Packet Title')).toBeInTheDocument();
    expect(screen.queryByText(/Select a document in the active list filter/i)).not.toBeInTheDocument();
  });

  it('does not leak unsaved scene drafting editor state between scene cards', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-scene-card:ROW-1'));
    await user.type(screen.getByLabelText('Scene Drafting Notes'), 'Unsaved');
    expect(screen.getByLabelText('Scene Drafting Notes')).toHaveValue('Introduce the breach.Unsaved');

    await user.click(screen.getByTestId('planning-document-item-scene-card:ROW-2'));
    expect(screen.getByLabelText('Scene Drafting Notes')).toHaveValue('Audit the ledger and expose the tampering.');

    await user.click(screen.getByTestId('planning-document-item-scene-card:ROW-1'));
    expect(screen.getByLabelText('Scene Drafting Notes')).toHaveValue('Introduce the breach.');
    expect(screen.getByLabelText('Scene Drafting Notes')).not.toHaveValue('Introduce the breach.Unsaved');
  });

  it('does not leak unsaved chapter drafting editor state between chapter packets', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    await user.type(screen.getByLabelText('Chapter Drafting Notes'), 'Unsaved');
    expect(screen.getByLabelText('Chapter Drafting Notes')).toHaveValue('Packet notesUnsaved');

    await user.click(screen.getByTestId('planning-document-item-chapter-packet:CHPK-2'));
    expect(screen.getByLabelText('Chapter Drafting Notes')).toHaveValue('Ledger notes');

    await user.click(screen.getByTestId('planning-document-item-chapter-packet:CHPK-1'));
    expect(screen.getByLabelText('Chapter Drafting Notes')).toHaveValue('Packet notes');
    expect(screen.getByLabelText('Chapter Drafting Notes')).not.toHaveValue('Packet notesUnsaved');
  });
});
