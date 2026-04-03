import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { useAppStore } from '../store/appStore';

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
    expect(screen.getByText('Select a project first. Use New Project in the global rail to create one.')).toBeInTheDocument();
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
