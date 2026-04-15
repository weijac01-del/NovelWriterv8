import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { useAppStore } from '../store/appStore';
import { getProjects } from '../api/client';

vi.mock('../api/client', () => ({
  getProjects: vi.fn().mockResolvedValue({ projects: [] }),
  getRuns: vi.fn().mockResolvedValue({ runs: [] }),
}));

import App from '../App';

describe('app routes', () => {
  beforeEach(() => {
    useAppStore.setState({
      currentProjectId: null,
      currentProjectTitle: null,
      currentProjectRecord: null,
      lastProjectId: null,
      lastSurface: 'dashboard',
    });
  });
  it('redirects root route to project selection', async () => {
    window.history.pushState({}, '', '/');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your next novel starts here/ })).toBeInTheDocument(),
    );
  });

  it('redirects project-facing routes to project selection with return destination', async () => {
    window.history.pushState({}, '', '/runs?filter=active');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your next novel starts here/ })).toBeInTheDocument(),
    );

    expect(window.location.pathname).toBe('/projects');
    expect(window.location.search).toContain('project_gate=1');
    expect(decodeURIComponent(window.location.search)).toContain('return_to=/runs?filter=active');
    expect(screen.getByText('We couldn’t reopen that project. Choose an existing project or start a new one to continue.')).toBeInTheDocument();
  });



  it('drops stale persisted reentry project ids before navigation', async () => {
    vi.mocked(getProjects).mockResolvedValueOnce({
      projects: [{
        project_id: 'PROJ-LIVE',
        title: 'Live',
        status: 'active',
        workflow_mode: 'hybrid',
        run_id: null,
        spec_id: null,
        setup_context: {},
        is_demo: false,
        created_at: '2026-01-01T00:00:00Z',
        updated_at: '2026-01-01T00:00:00Z',
      }],
    } as never);
    useAppStore.setState({
      currentProjectId: null,
      currentProjectTitle: null,
      currentProjectRecord: null,
      lastProjectId: 'PROJ-STALE',
      lastSurface: 'writing-studio',
    });

    window.history.pushState({}, '', '/');
    render(<App />);

    await waitFor(() => expect(window.location.pathname).toBe('/projects'));
    expect(useAppStore.getState().lastProjectId).toBeNull();
  });

  it('preserves workstation return destination through project-gate redirect', async () => {
    window.history.pushState({}, '', '/workstation?project_id=TEST-001&tab=binder');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Your next novel starts here/ })).toBeInTheDocument(),
    );

    expect(window.location.pathname).toBe('/projects');
    expect(window.location.search).toContain('project_gate=1');
    expect(decodeURIComponent(window.location.search)).toContain(
      'return_to=/workstation?project_id=TEST-001&tab=binder',
    );
  });
});
