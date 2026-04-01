import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ProjectSelectionPage } from '../pages/ProjectSelectionPage';
import { DEFAULT_TEST_PROJECT, renderWithRoute } from './utils';
import { useAppStore } from '../store/appStore';

vi.mock('../api/client', () => ({
  getProjects: vi.fn(),
  getRuns: vi.fn(),
}));

import { getProjects, getRuns } from '../api/client';

describe('project selection page', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({
      currentProjectId: 'TEST-001',
      currentProjectTitle: 'Test Project',
      currentProjectRecord: DEFAULT_TEST_PROJECT,
      lastProjectId: 'TEST-001',
    });
    vi.mocked(getProjects).mockResolvedValue({
      projects: [
        DEFAULT_TEST_PROJECT,
        {
          ...DEFAULT_TEST_PROJECT,
          project_id: 'PROJ-002',
          title: 'Second Project',
          is_demo: true,
        },
      ],
    } as never);
    vi.mocked(getRuns).mockResolvedValue({ runs: [] } as never);
  });

  it('shows the current project summary and lets the user clear it explicitly', async () => {
    const user = userEvent.setup();

    renderWithRoute(<ProjectSelectionPage />, '/projects', '/projects', { preserveProjectContext: true });

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'Project Selection' })).toBeInTheDocument(),
    );
    expect(screen.getByText('Current project')).toBeInTheDocument();
    expect(screen.getAllByText('Test Project')).toHaveLength(2);
    expect(screen.getAllByText('TEST-001')).toHaveLength(2);

    await user.click(screen.getByRole('button', { name: 'Clear Current Project' }));

    await waitFor(() => expect(useAppStore.getState().currentProjectId).toBeNull());
    expect(screen.queryByText('Current project')).not.toBeInTheDocument();
  });
});
