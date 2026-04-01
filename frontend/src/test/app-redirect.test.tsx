import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';

vi.mock('../api/client', () => ({
  getProjects: vi.fn().mockResolvedValue({ projects: [] }),
  getRuns: vi.fn().mockResolvedValue({ runs: [] }),
}));

import App from '../App';

describe('app routes', () => {
  it('redirects root route to project selection', async () => {
    window.history.pushState({}, '', '/');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'Project Selection' })).toBeInTheDocument(),
    );
  });

  it('redirects project-facing routes to project selection with return destination', async () => {
    window.history.pushState({}, '', '/runs?filter=active');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'Project Selection' })).toBeInTheDocument(),
    );

    expect(window.location.pathname).toBe('/projects');
    expect(window.location.search).toContain('project_gate=1');
    expect(decodeURIComponent(window.location.search)).toContain('return_to=/runs?filter=active');
    expect(screen.getByText('Select or create project first.')).toBeInTheDocument();
  });

  it('preserves workstation return destination through project-gate redirect', async () => {
    window.history.pushState({}, '', '/workstation?project_id=TEST-001&tab=binder');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'Project Selection' })).toBeInTheDocument(),
    );

    expect(window.location.pathname).toBe('/projects');
    expect(window.location.search).toContain('project_gate=1');
    expect(decodeURIComponent(window.location.search)).toContain(
      'return_to=/workstation?project_id=TEST-001&tab=binder',
    );
  });
});
