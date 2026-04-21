import { describe, it, expect, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [{ artifact_id: 'SPEC-1', type: 'novel_spec' }] }),
  getPlanningGrid: vi.fn(),
  getChapterPackets: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', spec_id: 'SPEC-1', packets: [], release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] } }),
  getPlanningStaleQueue: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', count: 0, chapters: [] }),
  getRefreshPreflight: vi.fn().mockResolvedValue({ requires_manual_edit_loss_warning: false, reason: 'n/a', project_id: 'PROJ-001', chapter_id: 'CH-1', packet_id: 'PKT-1', manual_word_count: 0 }),
  composeChapter: vi.fn(),
  refreshChapter: vi.fn(),
  getChapterComposeRun: vi.fn(),
  getChapterRefreshRun: vi.fn(),
  bootstrapChapterPackets: vi.fn(),
  updatePlanningRow: vi.fn(),
  updateChapterPacketPlanning: vi.fn(),
  updatePlanningDocumentNotes: vi.fn(),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Project',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: vi.fn().mockReturnValue({ isSpecLocked: true }),
}));

describe('Planning Studio availability states', () => {
  it('shows unavailable state for planning load failures', async () => {
    const { getPlanningGrid } = await import('../api/client');
    vi.mocked(getPlanningGrid).mockRejectedValueOnce(new Error('backend down'));
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByText('Planning Studio unavailable')).toBeInTheDocument();
  });

  it('shows initialization state when documents are empty', async () => {
    const { getPlanningGrid } = await import('../api/client');
    vi.mocked(getPlanningGrid).mockResolvedValueOnce({ project_id: 'PROJ-001', spec_id: 'SPEC-1', rows: [] } as never);
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByTestId('planning-studio-empty')).toBeInTheDocument();
    expect(screen.getByText(/start chapter planning/i)).toBeInTheDocument();
    expect(screen.queryByText(/operational planning/i)).not.toBeInTheDocument();
  });

  it('shows direct Blueprint recovery when Blueprint is unlocked and planning creation is gated', async () => {
    const { getPlanningGrid } = await import('../api/client');
    const { useProjectHandoffState } = await import('../hooks/useProjectHandoffState');
    vi.mocked(useProjectHandoffState).mockReturnValue({ isSpecLocked: false } as never);
    vi.mocked(getPlanningGrid).mockResolvedValueOnce({ project_id: 'PROJ-001', spec_id: 'SPEC-1', rows: [] } as never);
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByTestId('planning-studio-empty')).toBeInTheDocument();
    expect(screen.getByText(/Lock Blueprint before creating Planning Studio documents/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
  });

  it('routes Blueprint-missing planning state directly to Blueprint', async () => {
    const { getArtifacts, getPlanningGrid } = await import('../api/client');
    vi.mocked(getArtifacts).mockResolvedValueOnce({ artifacts: [] } as never);
    vi.mocked(getPlanningGrid).mockResolvedValueOnce({ project_id: 'PROJ-001', spec_id: null, rows: [] } as never);
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByTestId('planning-studio-empty-blueprint')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
  });
});
