import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { DashboardPage } from '../pages/DashboardPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';
import { useAppStore } from '../store/appStore';

vi.mock('../api/client', () => ({
  getDashboard: vi.fn(),
  getRuns: vi.fn(),
}));

import { getDashboard, getRuns } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div>{location.pathname}{location.search}</div>;
}

describe('dashboard planning reentry', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({
      lastSurface: 'planning-board',
      lastProjectId: 'PROJ-001',
      currentProjectId: 'PROJ-001',
      currentProjectTitle: 'Test Project',
    });
    vi.mocked(getDashboard).mockResolvedValue({
      repair_queue: 1,
      recent_artifacts: 3,
      continuity_warnings: 0,
      benchmark_summary: { runs: 1, latest: 'test' },
      recent_runs: [],
    } as never);
    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'RUN-001',
          status: 'completed',
          project_id: 'PROJ-001',
          created_at: '2026-01-01T00:00:00Z',
          token_total: 1234,
        },
      ],
    } as never);
  });

  it('routes the Planning Board quick action into the Planning Board hub', async () => {
    const user = userEvent.setup();
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/planning" element={<LocationEcho />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, title: 'Test Project' } },
    );

    await waitFor(() => expect(screen.getByRole('heading', { name: 'Project Overview' })).toBeInTheDocument());
    await waitFor(() => expect(screen.queryByText('Loading recent workflows…')).not.toBeInTheDocument());

    await user.click(screen.getByRole('button', { name: '📋 Planning Board' }));

    await waitFor(() => expect(screen.getByText('/planning?project_id=PROJ-001')).toBeInTheDocument());
  });
});
