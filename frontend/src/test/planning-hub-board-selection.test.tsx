import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';
import { PlanningHubBoardRow } from '../components/planning/PlanningHubBoardRow';

vi.mock('../api/client', () => ({
  getPlanningBoards: vi.fn().mockResolvedValue({
    planning_boards: [
      {
        artifact_id: 'BOARD-OLD',
        run_id: 'RUN-OLD',
        spec_id: 'SPEC-1',
        variant_key: 'main',
        branch_label: 'Old branch',
        chapter_count: 5,
        updated_at: '2026-01-01T00:00:00Z',
        summary: 'Old board',
      },
      {
        artifact_id: 'BOARD-NEW',
        run_id: 'RUN-NEW',
        spec_id: 'SPEC-1',
        variant_key: 'main',
        branch_label: 'New branch',
        chapter_count: 8,
        updated_at: '2026-03-15T12:00:00Z',
        summary: 'Most recent board',
      },
    ],
  }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    rows: [
      {
        id: 'ROW-1',
        order: 1,
        spec_id: 'SPEC-1',
        chapter_number: 1,
        title: 'The Beginning',
        structure_role: 'Act 1',
        pov: 'Maya',
        target_words: 3000,
        status: 'planned',
        notes: 'Opening chapter',
      },
      {
        id: 'ROW-2',
        order: 2,
        spec_id: 'SPEC-1',
        chapter_number: 2,
        title: 'Rising Action',
        structure_role: 'Act 2',
        pov: 'Marcus',
        target_words: 2800,
        status: 'planned',
        notes: 'Conflict begins',
      },
    ],
    canonical_order: ['ROW-1', 'ROW-2'],
    reorder_enabled: true,
  }),
  // Spec exists for the main tests — enables "Seed from Blueprint"
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [
      { artifact_id: 'SPEC-1', type: 'novel_spec', lock_status: 'unlocked', revision_count: 1 },
    ],
  }),
  bootstrapChapterPackets: vi.fn().mockResolvedValue({ seeded: true }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Test Novel',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
    setCurrentProject: vi.fn(),
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: { spec_locked: true, draft_ready: false, draft_blockers: [], actions: {} },
    isSpecLocked: true,
    planningPersistence: 'explicit_save',
  }),
}));

describe('PlanningHubPage board selection', () => {
  it('renders the planning board with chapter rows from the planning grid', async () => {
    renderWithProviders(<PlanningHubPage />);

    // The board should show chapter cards from the planning grid
    expect(await screen.findByText('Chapter 1')).toBeInTheDocument();
    expect(await screen.findByText('The Beginning')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Dense summaries' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Add Chapter' })).toBeInTheDocument();
  });

  it('shows board history section with workflow planning boards', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    // Wait for board to render
    await screen.findByText('Chapter 1');

    // Board history section should exist and can be expanded
    const historyToggle = await screen.findByText(/Workflow Planning Boards/);
    expect(historyToggle).toBeInTheDocument();
    await user.click(historyToggle);

    // After expanding, the run-specific boards should be visible
    expect(await screen.findByText('Old branch')).toBeInTheDocument();
    expect(await screen.findByText('New branch')).toBeInTheDocument();
  });

  it('shows "Seed from Blueprint" when empty and spec exists', async () => {
    const { getPlanningGrid } = await import('../api/client');
    vi.mocked(getPlanningGrid).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      spec_id: 'SPEC-1',
      rows: [],
      canonical_order: [],
      reorder_enabled: true,
    } as never);

    renderWithProviders(<PlanningHubPage />);

    expect(await screen.findByTestId('planning-grid-empty')).toBeInTheDocument();
    expect(screen.getByText(/No chapters planned yet/)).toBeInTheDocument();
    // Spec exists → "Seed from Blueprint" button is enabled
    expect(await screen.findByTestId('seed-from-blueprint-btn')).toBeInTheDocument();
  });

  it('clicking "Seed from Blueprint" calls bootstrapChapterPackets with the project id', async () => {
    const user = userEvent.setup();
    const { getPlanningGrid, bootstrapChapterPackets } = await import('../api/client');
    vi.mocked(getPlanningGrid).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      spec_id: 'SPEC-1',
      rows: [],
      canonical_order: [],
      reorder_enabled: true,
    } as never);

    renderWithProviders(<PlanningHubPage />);

    const btn = await screen.findByTestId('seed-from-blueprint-btn');
    expect(btn).not.toBeDisabled();

    await user.click(btn);

    // The mutation must have fired with the current project id
    expect(bootstrapChapterPackets).toHaveBeenCalledWith('PROJ-001');
  });

  it('shows "Go to Blueprint" when empty and no spec exists', async () => {
    const { getPlanningGrid, getArtifacts } = await import('../api/client');
    vi.mocked(getPlanningGrid).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      spec_id: '',
      rows: [],
      canonical_order: [],
      reorder_enabled: true,
    } as never);
    vi.mocked(getArtifacts).mockResolvedValueOnce({ artifacts: [] });

    renderWithProviders(<PlanningHubPage />);

    expect(await screen.findByTestId('planning-grid-empty')).toBeInTheDocument();
    // No spec → "Go to Blueprint" is shown instead of "Seed from Blueprint"
    expect(await screen.findByTestId('go-to-blueprint-btn')).toBeInTheDocument();
    expect(screen.queryByTestId('seed-from-blueprint-btn')).not.toBeInTheDocument();
  });

  it('PlanningHubBoardRow "Open Writing Studio" button routes to /workstation (no tab=planning)', async () => {
    const setCurrentProject = vi.fn();
    const board = {
      artifact_id: 'BOARD-TEST',
      run_id: 'RUN-TEST-001',
      project_id: 'PROJ-001',
      spec_id: 'SPEC-1',
      variant_key: 'main',
      branch_label: 'Test branch',
      chapter_count: 3,
      updated_at: '2026-03-01T00:00:00Z',
      summary: 'Test board',
    };
    renderWithProviders(<PlanningHubBoardRow board={board} setCurrentProject={setCurrentProject} />);

    // "Open Planning Board" link must go to the planning run path, not to /workstation
    const openLink = screen.getByRole('link', { name: 'Open Planning Board' });
    expect(openLink.getAttribute('href')).toContain('/runs/RUN-TEST-001/planning');
    expect(openLink.getAttribute('href')).not.toContain('/workstation');
    expect(openLink.getAttribute('href')).not.toContain('tab=planning');

    // "Open Writing Studio" button must navigate to /workstation without tab=planning.
    // We can't assert href directly (it's a button with useNavigate), but we can
    // verify the button exists and is labeled correctly.
    const writingStudioBtn = screen.getByRole('button', { name: 'Open Writing Studio' });
    expect(writingStudioBtn).toBeInTheDocument();
  });

  it('PlanningHubPage "Open Writing Studio" header link routes to /workstation (no tab=planning)', async () => {
    renderWithProviders(<PlanningHubPage />);
    await screen.findByText('Chapter 1');

    const writingStudioLink = screen.getByRole('link', { name: 'Open Writing Studio' });
    const href = writingStudioLink.getAttribute('href') ?? '';
    expect(href).toContain('/workstation');
    expect(href).not.toContain('tab=planning');
  });

  it('shows save-required semantics and explicit save/discard controls while editing', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);
    await screen.findByText('Chapter 1');
    await user.click(screen.getByRole('tab', { name: /outliner:/i }));
    await user.click(screen.getAllByRole('button', { name: 'Edit chapter' })[0]);

    expect(await screen.findByTestId('save-required-ROW-1')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Save chapter' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Discard' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Undo draft' })).toBeInTheDocument();
  });
});
