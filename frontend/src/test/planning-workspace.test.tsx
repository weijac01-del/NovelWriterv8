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
  it('redirects old run-scoped planning routes to the canonical Planning Studio surface', async () => {
    renderWithProviders(
      <Routes>
        <Route path="/runs/:runId/planning" element={<PlanningWorkspacePage />} />
        <Route path="/planning" element={<div>planning studio landing</div>} />
      </Routes>,
      ['/runs/RUN-1/planning'],
    );
    expect(await screen.findByText('planning studio landing')).toBeInTheDocument();
  });
});
