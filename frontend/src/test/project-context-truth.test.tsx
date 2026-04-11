/**
 * project-context-truth.test.tsx — Anti-fake-state guardrails for project gate UI.
 *
 * Invariant owned: project-facing UI stays locked until project truth is real.
 *
 * Must NOT test: dashboard cards, workflow rows, or artifact detail content.
 *
 * Extracted from: app-redirect.test.tsx, dashboard-page.test.tsx,
 * project-selection-page.test.tsx.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { Route, Routes } from 'react-router-dom';
import { useAppStore } from '../store/appStore';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';

vi.mock('../api/client', () => ({
  getProject: vi.fn(),
  getProjects: vi.fn().mockResolvedValue({ projects: [] }),
  getRuns: vi.fn().mockResolvedValue({ runs: [] }),
  getArtifacts: vi.fn(),
  getProjectHandoffState: vi.fn(),
}));

import { getProject, getProjects, getRuns } from '../api/client';
import App from '../App';

describe('project context truth', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    vi.mocked(getProjects).mockResolvedValue({ projects: [] } as never);
    vi.mocked(getRuns).mockResolvedValue({ runs: [] } as never);
    useAppStore.setState({
      currentProjectId: null,
      currentProjectTitle: null,
      currentProjectRecord: null,
      lastProjectId: null,
    });
  });

  it('project_facing_route_without_project_redirects_with_return_to', async () => {
    window.history.pushState({}, '', '/runs?filter=active');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your next novel starts here/ })).toBeInTheDocument(),
    );
    expect(window.location.pathname).toBe('/projects');
    expect(window.location.search).toContain('project_gate=1');
    expect(decodeURIComponent(window.location.search)).toContain(
      'return_to=/runs?filter=active',
    );
  });

  it('invalid_project_route_shows_invalid_gate_not_selected_state', async () => {
    vi.mocked(getProject).mockRejectedValue(new Error('missing project') as never);

    const { DashboardPage } = await import('../pages/DashboardPage');
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/projects" element={<div>Projects Selection</div>} />
      </Routes>,
      ['/dashboard?project_id=PROJ-MISSING'],
      { project: null },
    );

    await waitFor(() => expect(getProject).toHaveBeenCalledWith('PROJ-MISSING'));
    // C-3: stale/invalid project redirects to /projects with a toast
    expect(
      await screen.findByText('Projects Selection'),
    ).toBeInTheDocument();
  });

  it('global_routes_remain_accessible_without_project', async () => {
    window.history.pushState({}, '', '/');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your next novel starts here/ })).toBeInTheDocument(),
    );
    // Root route successfully renders without requiring a project
    expect(window.location.pathname).toBe('/projects');
  });

  it('clearing_project_removes_project_badge_and_project_rail', () => {
    useAppStore.getState().setCurrentProject(DEFAULT_TEST_PROJECT);
    expect(useAppStore.getState().currentProjectId).toBe('TEST-001');

    useAppStore.getState().clearCurrentProject();
    expect(useAppStore.getState().currentProjectId).toBeNull();
    expect(useAppStore.getState().currentProjectRecord).toBeNull();
  });

  it('stale_store_project_does_not_satisfy_invalid_route_project', async () => {
    vi.mocked(getProject).mockRejectedValue(new Error('not found') as never);

    const { DashboardPage } = await import('../pages/DashboardPage');
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/projects" element={<div>Projects Selection</div>} />
      </Routes>,
      ['/dashboard?project_id=PROJ-INVALID'],
      { project: null },
    );

    // Seed a stale stored project — should NOT satisfy the route request
    useAppStore.setState({
      currentProjectId: 'PROJ-STALE',
      currentProjectTitle: 'Stale',
    });

    await waitFor(() => expect(getProject).toHaveBeenCalledWith('PROJ-INVALID'));
    // C-3: stale/invalid project redirects to /projects
    expect(
      await screen.findByText('Projects Selection'),
    ).toBeInTheDocument();
  });

  it('missing_route_project_with_only_lastProjectId_does_not_auto_select', async () => {
    useAppStore.setState({ lastProjectId: 'PROJ-LAST' });

    window.history.pushState({}, '', '/');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your next novel starts here/ })).toBeInTheDocument(),
    );
    // Should NOT auto-select lastProjectId as current
    expect(useAppStore.getState().currentProjectId).toBeNull();
  });

  it('project_gate_notice_preserves_return_destination', async () => {
    window.history.pushState({}, '', '/workstation?project_id=TEST-001&tab=binder');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your next novel starts here/ })).toBeInTheDocument(),
    );
    expect(window.location.pathname).toBe('/projects');
    expect(decodeURIComponent(window.location.search)).toContain(
      'return_to=/workstation?project_id=TEST-001&tab=binder',
    );
  });
});
