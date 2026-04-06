import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';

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
      {
        artifact_id: 'BOARD-MID',
        run_id: 'RUN-MID',
        spec_id: 'SPEC-1',
        variant_key: 'alt',
        branch_label: 'Mid branch',
        chapter_count: 6,
        updated_at: '2026-02-10T08:00:00Z',
        summary: 'Middle board',
      },
    ],
  }),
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

describe('PlanningHubPage board selection', () => {
  it('selects the most recently updated board as primary', async () => {
    renderWithProviders(<PlanningHubPage />);

    // The "Open Planning Board" link should route to the most recent board (RUN-NEW)
    const openLink = await screen.findByRole('link', { name: /Open Planning Board/ });
    expect(openLink.getAttribute('href')).toContain('RUN-NEW');
    expect(openLink.getAttribute('href')).not.toContain('RUN-OLD');
  });

  it('shows board count when multiple boards exist', async () => {
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByText(/3 boards available/)).toBeInTheDocument();
  });
});
