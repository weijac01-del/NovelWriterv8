import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes } from 'react-router-dom';
import { ProjectSelectionPage } from '../pages/ProjectSelectionPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders, renderWithRoute } from './utils';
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
      expect(screen.getByText('Continue with')).toBeInTheDocument(),
    );
    expect(screen.getByText('Choose a project to continue.')).toBeInTheDocument();
    expect(screen.getByText('Jump back into the project already open in this session.')).toBeInTheDocument();
    expect(screen.getByText('Test Project')).toBeInTheDocument();

    // Should show the project cards grid heading
    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your Projects/ })).toBeInTheDocument(),
    );
    const projectHeading = screen.getByRole('heading', { name: /Your Projects/ });
    expect(projectHeading.parentElement).toContainElement(
      screen.getByText('Pick up where you left off with your story world, planning, and chapter work.'),
    );

    // Should show both projects as cards and no duplicate creation CTA
    expect(screen.getByText('Second Project')).toBeInTheDocument();
    expect(screen.getByText(/Need a new one\? Use/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Mode: Hybrid/i).length).toBeGreaterThan(0);
    expect(screen.queryByText(/Drafting is active for this project/i)).not.toBeInTheDocument();
    expect(screen.getAllByText('Test Project')).toHaveLength(1);
    expect(screen.queryByRole('button', { name: /create your first project/i })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /continue project$/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /continue project second project/i })).toBeInTheDocument();
    expect(document.querySelectorAll('.project-card')).toHaveLength(1);
  });

  it('renders a direct in-page New Project CTA when no projects exist', async () => {
    vi.mocked(getProjects).mockResolvedValue({ projects: [] } as never);
    useAppStore.setState({
      currentProjectId: null,
      currentProjectTitle: null,
      currentProjectRecord: null,
      lastProjectId: null,
    });

    renderWithRoute(<ProjectSelectionPage />, '/projects', '/projects');

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Start your first novel/ })).toBeInTheDocument(),
    );
    expect(screen.getByText(/create a project to begin planning/i)).toBeInTheDocument();
    // In-content CTA must be present as a direct link — not rail-only
    expect(screen.getByRole('link', { name: /new project/i })).toBeInTheDocument();
    // Rail hint should also remain visible as secondary guidance
    const railHint = screen.getByText(/You can also use/i);
    expect(railHint).toBeInTheDocument();
    // Must not surface old button-only CTAs
    expect(screen.queryByRole('button', { name: /new project/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /create your first project/i })).not.toBeInTheDocument();
  });

  it('renders project cards in a grid container for multi-project density', async () => {
    useAppStore.setState({
      currentProjectId: null,
      currentProjectTitle: null,
      currentProjectRecord: null,
      lastProjectId: null,
    });

    renderWithRoute(<ProjectSelectionPage />, '/projects', '/projects');

    // Wait for projects to load
    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your Projects/ })).toBeInTheDocument(),
    );

    // Project cards must be rendered inside .project-cards-grid for CSS grid layout
    const grid = document.querySelector('.project-cards-grid');
    expect(grid).not.toBeNull();

    // Both projects render as article elements inside the grid
    const cards = grid?.querySelectorAll('article.project-card');
    expect(cards?.length).toBeGreaterThanOrEqual(2);

    // Each card shows a project title
    expect(screen.getByText('Test Project')).toBeInTheDocument();
    expect(screen.getByText('Second Project')).toBeInTheDocument();
  });

  it('selecting an existing project still navigates to that project dashboard', async () => {
    const user = userEvent.setup();

    renderWithProviders(
      <Routes>
        <Route path="/projects" element={<ProjectSelectionPage />} />
        <Route path="/dashboard" element={<div>Dashboard Route</div>} />
      </Routes>,
      ['/projects'],
      { preserveProjectContext: true },
    );

    await user.click(await screen.findByRole('button', { name: /continue project second project/i }));

    expect(await screen.findByText('Dashboard Route')).toBeInTheDocument();
    expect(useAppStore.getState().currentProjectId).toBe('PROJ-002');
  });
});
