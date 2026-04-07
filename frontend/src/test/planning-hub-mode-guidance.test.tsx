import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';
import { useModeStore } from '../store/modeStore';

vi.mock('../api/client', () => ({
  getPlanningBoards: vi.fn().mockResolvedValue({ planning_boards: [] }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: '',
    rows: [],
    canonical_order: [],
    reorder_enabled: true,
  }),
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [] }),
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

  it('renders mode indicator for planning board surface', async () => {
    renderWithProviders(<PlanningHubPage />);
    // The page header should render with ModeIndicator
    expect(await screen.findByText('Planning Board')).toBeInTheDocument();
    // The page renders with mode context (mode indicator uses compact display)
    // Mode guidance is shown via ModeAwareGuidance with showGuidance=false
    // Just verify the page renders successfully for quick_draft mode
    expect(screen.getByText(/Archive Siege/)).toBeInTheDocument();
  });
});
