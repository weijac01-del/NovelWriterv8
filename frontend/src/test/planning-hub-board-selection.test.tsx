import { describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-1', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    sequence_notes: 'Move the breach reveal later so the chapter handoff lands harder.',
    planning_notes: 'Draft the packet only after continuity evidence is locked.',
    rows: [{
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
    }],
  }),
  getChapterPackets: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    packets: [{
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
    }],
    release_state: { ready: false, approved_count: 0, total_count: 1, blockers: [] },
  }),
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
    expect(screen.getByTestId('planning-document-item-chapter-packet:CHPK-1')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-item-sequence-notes')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-item-planning-notes')).toBeInTheDocument();
    expect(screen.getByTestId('planning-document-editor')).toBeInTheDocument();
  });

  it('lets the writer switch from a scene card to a chapter packet editor', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    expect(screen.getByLabelText('Chapter Packet Title')).toBeInTheDocument();
    expect(screen.getByLabelText('Chapter-Specific Drafting Prep')).toHaveValue('Packet notes');
  });

  it('saves chapter packets inside Planning Studio instead of routing them into Writing Studio', async () => {
    const { updateChapterPacketPlanning } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    await user.type(screen.getByLabelText('Chapter-Specific Drafting Prep'), ' updated');
    await user.click(screen.getByRole('button', { name: 'Save Chapter Packet' }));

    await waitFor(() => expect(vi.mocked(updateChapterPacketPlanning)).toHaveBeenCalled());
    expect(screen.queryByRole('link', { name: /Writing Studio/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Writing Studio/i })).not.toBeInTheDocument();
  });

  it('keeps Sequence Notes editable in Planning Studio as a bounded planning document', async () => {
    const { updatePlanningDocumentNotes } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-sequence-notes'));
    expect(screen.getByLabelText('Sequence Logic, Pacing, and Reveal Notes')).toHaveValue(
      'Move the breach reveal later so the chapter handoff lands harder.',
    );

    await user.type(
      screen.getByLabelText('Sequence Logic, Pacing, and Reveal Notes'),
      ' Keep the transition between Chapters 3 and 4 explicit.',
    );
    await user.click(screen.getByRole('button', { name: 'Save Sequence Notes' }));

    await waitFor(() => expect(vi.mocked(updatePlanningDocumentNotes)).toHaveBeenCalledWith(
      'sequence_notes',
      expect.objectContaining({
        notes: expect.stringContaining('Keep the transition between Chapters 3 and 4 explicit.'),
      }),
      expect.anything(),
    ));
  });

  it('auto-selects a visible item when switching list filters', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByRole('button', { name: 'Scene Cards' }));
    expect(screen.getByLabelText('Scene Label')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Chapter Packets' }));
    expect(screen.getByLabelText('Chapter Packet Title')).toBeInTheDocument();
    expect(screen.queryByText(/Select a document in the active list filter/i)).not.toBeInTheDocument();
  });
});
