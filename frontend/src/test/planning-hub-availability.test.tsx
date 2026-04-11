import { describe, it, expect, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';

vi.mock('../api/client', () => ({
  ApiError: class ApiError extends Error {
    status: number;
    endpoint?: string;
    errorCode?: string;
    constructor(status: number, message: string, _payload?: unknown, endpoint?: string, _method?: string, errorCode?: string) {
      super(message);
      this.status = status;
      this.endpoint = endpoint;
      this.errorCode = errorCode;
    }
  },
  getPlanningGrid: vi.fn(),
  getPlanningBoards: vi.fn().mockResolvedValue({ planning_boards: [] }),
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [] }),
  bootstrapChapterPackets: vi.fn(),
  reorderPlanningRows: vi.fn(),
  updatePlanningRow: vi.fn(),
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

describe('PlanningHub availability states', () => {
  it('shows unavailable state for planning-grid 404 responses', async () => {
    const { getPlanningGrid, ApiError } = await import('../api/client');
    vi.mocked(getPlanningGrid).mockRejectedValueOnce(
      new ApiError(404, 'planning-grid not found', {}, '/api/workstation/planning-grid', 'GET', 'feature_unavailable') as never,
    );
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByText('Planning Board unavailable')).toBeInTheDocument();
    expect(screen.getByText(/not expose the Planning Board endpoint yet/i)).toBeInTheDocument();
  });

  it('shows generic fetch failure state for non-404 errors', async () => {
    const { getPlanningGrid, ApiError } = await import('../api/client');
    vi.mocked(getPlanningGrid).mockRejectedValueOnce(new ApiError(500, 'backend down') as never);
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByText("Couldn't load Planning Board")).toBeInTheDocument();
  });

  it('shows empty seed state when endpoint works but rows are empty', async () => {
    const { getPlanningGrid } = await import('../api/client');
    vi.mocked(getPlanningGrid).mockResolvedValueOnce({
      rows: [],
      canonical_order: [],
      lock_status: 'unlocked',
      reorder_enabled: true,
      planning_source: 'planning-board',
    } as never);
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByTestId('planning-grid-empty')).toBeInTheDocument();
  });
});
