import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { Route, Routes } from 'react-router-dom';
import { renderWithProviders } from './utils';
import { PlanningWorkspacePage } from '../pages/PlanningWorkspacePage';

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

describe('legacy planning route', () => {
  it('renders a Planning Studio handoff instead of a competing run-scoped planning home', async () => {
    renderWithProviders(
      <Routes>
        <Route path="/runs/:runId/planning" element={<PlanningWorkspacePage />} />
      </Routes>,
      ['/runs/RUN-1/planning'],
    );
    expect(await screen.findByText(/Planning handoff for this guided session/i)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Open Planning Studio/i })).toHaveAttribute('href', '/planning?project_id=PROJ-001');
    expect(screen.getByRole('link', { name: /Back to session summary/i })).toHaveAttribute('href', '/runs/RUN-1?project_id=PROJ-001');
  });
});
