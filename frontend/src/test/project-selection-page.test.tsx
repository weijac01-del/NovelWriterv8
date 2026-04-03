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

  it('shows the current project card and project grid when projects exist', async () => {
    renderWithRoute(<ProjectSelectionPage />, '/projects', '/projects', { preserveProjectContext: true });

    // Should show the current project card
    await waitFor(() =>
      expect(screen.getByText('Current Project')).toBeInTheDocument(),
    );
    expect(screen.getByText('Test Project')).toBeInTheDocument();

    // Should show the project cards grid heading
    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your Projects/ })).toBeInTheDocument(),
    );

    // Should show both projects as cards + the "New Project" card
    expect(screen.getByText('Second Project')).toBeInTheDocument();
    expect(screen.getByText('New Project')).toBeInTheDocument();
  });
});
