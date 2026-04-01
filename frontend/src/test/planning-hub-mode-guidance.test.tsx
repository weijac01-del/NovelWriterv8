import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';
import { useModeStore } from '../store/modeStore';

vi.mock('../api/client', () => ({
  getPlanningBoards: vi.fn().mockResolvedValue({ planning_boards: [] }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
    setCurrentProject: vi.fn(),
  }),
}));

describe('PlanningHubPage mode guidance', () => {
  beforeEach(() => {
    useModeStore.getState().resetMode();
    useModeStore.getState().setMode('quick_draft');
  });

  it('renders mode-aware guidance for planning board surface', async () => {
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByText(/Quick Draft Mode Guidance/)).toBeInTheDocument();
    expect(screen.getByText(/Blueprint must be locked before drafting/)).toBeInTheDocument();
  });
});
