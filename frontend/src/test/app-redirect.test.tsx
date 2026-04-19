import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { useAppStore } from '../store/appStore';
import { getProjects } from '../api/client';

const mockToasterProps = vi.hoisted(() => vi.fn());

vi.mock('../api/client', () => ({
  getProjects: vi.fn().mockResolvedValue({ projects: [] }),
  getRuns: vi.fn().mockResolvedValue({ runs: [] }),
}));

vi.mock('sonner', () => ({
  Toaster: (props: Record<string, unknown>) => {
    mockToasterProps(props);
    return (
      <div
        data-testid="app-toaster"
        data-position={String(props.position ?? '')}
        data-rich-colors={String(Boolean(props.richColors))}
        data-close-button={String(Boolean(props.closeButton))}
      />
    );
  },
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
      expect(screen.getByRole('heading', { name: /Start your first novel/ })).toBeInTheDocument(),
    );
  });

  it('renders the shared toaster at bottom-right with close button enabled', async () => {
    window.history.pushState({}, '', '/');
    render(<App />);

    // Sonner renders a <section aria-label="Notifications ..."> wrapper
    await waitFor(() =>
      expect(screen.getByRole('region', { name: /notifications/i })).toBeInTheDocument(),
    );

    // The toaster list element (<ol data-sonner-toaster>) carries position attributes
    const toasterEl = document.querySelector('[data-sonner-toaster]');
    expect(toasterEl).not.toBeNull();
    // Sonner v2 splits "bottom-right" into separate data-x-position and data-y-position
    expect(toasterEl).toHaveAttribute('data-x-position', 'right');
    expect(toasterEl).toHaveAttribute('data-y-position', 'bottom');
  });

  it('redirects project-facing routes to project selection with return destination', async () => {
    window.history.pushState({}, '', '/runs?filter=active');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: /Start your first novel/ })).toBeInTheDocument(),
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
      expect(screen.getByRole('heading', { name: /Start your first novel/ })).toBeInTheDocument(),
    );

    expect(window.location.pathname).toBe('/projects');
    expect(window.location.search).toContain('project_gate=1');
    expect(decodeURIComponent(window.location.search)).toContain(
      'return_to=/workstation?project_id=TEST-001&tab=binder',
    );
  });

  it('mounts the shared toaster with the app-level placement and controls', async () => {
    window.history.pushState({}, '', '/projects');
    render(<App />);

    const toaster = await screen.findByTestId('app-toaster');
    expect(toaster).toHaveAttribute('data-position', 'top-right');
    expect(toaster).toHaveAttribute('data-rich-colors', 'true');
    expect(toaster).toHaveAttribute('data-close-button', 'true');
    expect(mockToasterProps).toHaveBeenCalled();
  });
});
