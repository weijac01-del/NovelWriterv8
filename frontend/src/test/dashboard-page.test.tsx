import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { DashboardPage } from '../pages/DashboardPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';
import { useAppStore } from '../store/appStore';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getProject: vi.fn(),
  getRuns: vi.fn(),
}));

import { getArtifacts, getProject, getRuns } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div>{location.pathname}{location.search}</div>;
}

describe('dashboard project context behavior', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({
      lastSurface: 'planning-board',
      lastProjectId: 'PROJ-001',
      currentProjectId: 'PROJ-001',
      currentProjectTitle: 'Test Project',
      currentProjectRecord: DEFAULT_TEST_PROJECT,
    });
    vi.mocked(getProject).mockResolvedValue(DEFAULT_TEST_PROJECT as never);
    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'RUN-001',
          status: 'completed',
          project_id: 'PROJ-001',
          project_title: 'Test Project',
          created_at: '2026-01-01T00:00:00Z',
          token_total: 1234,
        },
      ],
    } as never);
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'SPEC-000001',
          type: 'novel_spec',
          lock_status: 'locked',
          project_id: 'PROJ-001',
          checkpoint_id: 'RUN-001',
          producer_step: 'spec',
          project_ids: ['PROJ-001'],
          run_ids: ['RUN-001'],
          revision_id: 'SPEC-000001',
          revision_count: 1,
          updated_at: '2026-01-01T00:00:00Z',
          updated_by: 'test',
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

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'Project Overview' })).toBeInTheDocument(),
    );

    await user.click(screen.getByRole('button', { name: '📋 Planning Board' }));

    await waitFor(() =>
      expect(screen.getByText('/planning?project_id=PROJ-001')).toBeInTheDocument(),
    );
  });

  it('shows an explicit no-project state instead of loading project data implicitly', async () => {
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: null },
    );

    expect(
      await screen.findByText('Select a project to open Project Overview.'),
    ).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Choose Project' })).toBeInTheDocument();
    expect(getRuns).not.toHaveBeenCalled();
    expect(getArtifacts).not.toHaveBeenCalled();
  });

  it('surfaces invalid deep links as invalid project context', async () => {
    vi.mocked(getProject).mockRejectedValue(new Error('missing project') as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard?project_id=PROJ-MISSING'],
      { project: null },
    );

    await waitFor(() => expect(getProject).toHaveBeenCalledWith('PROJ-MISSING'));
    expect(
      await screen.findByText('This link does not resolve to a valid project.'),
    ).toBeInTheDocument();
    expect(
      screen.getByText('The requested project "PROJ-MISSING" is not available. Choose a project to continue.'),
    ).toBeInTheDocument();
  });
});
