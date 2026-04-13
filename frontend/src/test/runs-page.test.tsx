import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { RunsPage } from '../pages/RunsPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';

vi.mock('../api/client', () => ({
  getRuns: vi.fn(),
}));

import { getRuns } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div>{location.pathname}{location.search}</div>;
}

describe('runs page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('shows an explicit Continue action for each run', async () => {
    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'run-123',
          status: 'running',
          project_id: 'proj-1',
          created_at: '2026-03-01T10:00:00Z',
          token_total: 1000,
          cost_total: 0.1234,
        },
      ],
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/runs" element={<RunsPage />} />
        <Route path="/new-run" element={<div>Run detail route</div>} />
      </Routes>,
      ['/runs'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => {
      expect(screen.getByText('run-123')).toBeInTheDocument();
    });

    const continueButton = screen.getByRole('button', { name: 'Open Workflow' });
    expect(continueButton).toBeInTheDocument();

    await userEvent.click(continueButton);
    expect(screen.getByText('Run detail route')).toBeInTheDocument();
  });

  it('keeps projectless runs on project-agnostic workflow routes', async () => {
    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'run-unscoped',
          status: 'running',
          project_id: null,
          project_title: null,
          created_at: '2026-03-01T10:00:00Z',
          token_total: 1000,
          cost_total: 0.1234,
        },
      ],
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/runs" element={<RunsPage />} />
        <Route path="/new-run" element={<LocationEcho />} />
      </Routes>,
      ['/runs'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => {
      expect(screen.getByText('run-unscoped')).toBeInTheDocument();
    });

    await userEvent.click(screen.getByRole('button', { name: 'Open Workflow' }));

    expect(screen.getByText('/new-run?run_id=run-unscoped&resume=1')).toBeInTheDocument();
  });

  it('sends projectless runs to the project picker for Writing Studio', async () => {
    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'run-unscoped',
          status: 'running',
          project_id: null,
          project_title: null,
          created_at: '2026-03-01T10:00:00Z',
          token_total: 1000,
          cost_total: 0.1234,
        },
      ],
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/runs" element={<RunsPage />} />
        <Route path="/new-run" element={<LocationEcho />} />
      </Routes>,
      ['/runs'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => {
      expect(screen.getByText('run-unscoped')).toBeInTheDocument();
    });

    await userEvent.click(screen.getByRole('button', { name: 'Open Workflow' }));

    expect(screen.getByText('/new-run?run_id=run-unscoped&resume=1')).toBeInTheDocument();
  });
});
