/**
 * use-resolved-project.test.tsx — Anti-fake-state guardrails for useResolvedProject hook.
 *
 * Invariant owned: requested project resolution stays truthful across
 * missing, resolving, resolved, and invalid states.
 *
 * Must NOT test: page layout, command palette rendering, or route-specific UI copy.
 */

import { render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { useAppStore } from '../store/appStore';
import { useResolvedProject } from '../hooks/useResolvedProject';
import type { ProjectRecord } from '../types/api';

vi.mock('../api/client', () => ({
  ApiError: class ApiError extends Error { status: number; constructor(status: number, message: string) { super(message); this.status = status; } },
  getProject: vi.fn(),
}));

import { getProject } from '../api/client';
import { ApiError } from '../api/client';

const FULL_RECORD: ProjectRecord = {
  project_id: 'PROJ-RESOLVED',
  title: 'Resolved Project',
  status: 'active',
  workflow_mode: 'hybrid',
  run_id: null,
  spec_id: null,
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
  is_demo: false,
};

// Test harness that renders hook output as text for assertion
function HookOutput() {
  const ctx = useResolvedProject();
  return (
    <div>
      <span data-testid="resolution">{ctx.resolution}</span>
      <span data-testid="requestedProjectId">{ctx.requestedProjectId ?? 'null'}</span>
      <span data-testid="routeProjectId">{ctx.routeProjectId ?? 'null'}</span>
      <span data-testid="currentProjectId">{ctx.currentProjectId ?? 'null'}</span>
      <span data-testid="hasProject">{String(ctx.hasProject)}</span>
      <span data-testid="isResolving">{String(ctx.isResolving)}</span>
    </div>
  );
}

function renderHook(
  initialEntry: string,
  opts: { seedStore?: Partial<ReturnType<typeof useAppStore.getState>> } = {},
) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });

  // Clear project context
  useAppStore.setState({
    currentProjectId: null,
    currentProjectTitle: null,
    currentProjectRecord: null,
    lastProjectId: null,
    ...opts.seedStore,
  });

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[initialEntry]}>
        <HookOutput />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe('useResolvedProject', () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('returns_missing_without_route_or_store_project', () => {
    renderHook('/');

    expect(screen.getByTestId('resolution')).toHaveTextContent('missing');
    expect(screen.getByTestId('requestedProjectId')).toHaveTextContent('null');
    expect(screen.getByTestId('hasProject')).toHaveTextContent('false');
    // getProject should not be called when there is no requested project
    expect(getProject).not.toHaveBeenCalled();
  });

  it('prefers_route_project_over_stored_current_project', () => {
    vi.mocked(getProject).mockResolvedValue(FULL_RECORD as never);

    renderHook('/?project_id=ROUTE-PROJ', {
      seedStore: {
        currentProjectId: 'STORE-PROJ',
        currentProjectTitle: 'Stored',
      },
    });

    expect(screen.getByTestId('requestedProjectId')).toHaveTextContent('ROUTE-PROJ');
    expect(screen.getByTestId('routeProjectId')).toHaveTextContent('ROUTE-PROJ');
    // Query fires for route project, not stored one
    expect(getProject).toHaveBeenCalledWith('ROUTE-PROJ');
  });

  it('trims_blank_route_project_to_missing', () => {
    renderHook('/?project_id=  ');

    expect(screen.getByTestId('routeProjectId')).toHaveTextContent('null');
    expect(screen.getByTestId('resolution')).toHaveTextContent('missing');
    expect(getProject).not.toHaveBeenCalled();
  });

  it('stays_resolving_while_query_in_flight', () => {
    // Make getProject hang forever
    vi.mocked(getProject).mockReturnValue(new Promise(() => {}));

    renderHook('/?project_id=PROJ-PENDING');

    expect(screen.getByTestId('resolution')).toHaveTextContent('resolving');
    expect(screen.getByTestId('isResolving')).toHaveTextContent('true');
    expect(screen.getByTestId('hasProject')).toHaveTextContent('false');
  });

  it('returns_resolved_and_hydrates_store_and_mode_from_query', async () => {
    vi.mocked(getProject).mockResolvedValue(FULL_RECORD as never);

    renderHook('/?project_id=PROJ-RESOLVED');

    await waitFor(() =>
      expect(screen.getByTestId('resolution')).toHaveTextContent('resolved'),
    );
    expect(screen.getByTestId('currentProjectId')).toHaveTextContent('PROJ-RESOLVED');
    expect(screen.getByTestId('hasProject')).toHaveTextContent('true');

    // Store should be hydrated
    expect(useAppStore.getState().currentProjectId).toBe('PROJ-RESOLVED');
  });

  it('returns_invalid_and_clears_store_on_query_error', async () => {
    vi.mocked(getProject).mockRejectedValue(new ApiError(404, 'not found') as never);

    renderHook('/?project_id=PROJ-BAD', {
      seedStore: {
        currentProjectId: 'PROJ-OLD',
        currentProjectTitle: 'Old',
      },
    });

    await waitFor(() =>
      expect(screen.getByTestId('resolution')).toHaveTextContent('invalid'),
    );
    expect(screen.getByTestId('hasProject')).toHaveTextContent('false');

    // Store should be cleared when query fails
    await waitFor(() =>
      expect(useAppStore.getState().currentProjectId).toBeNull(),
    );
    // Invalid project ID must not be preserved in lastProjectId (stale-ID resurrection prevention)
    await waitFor(() =>
      expect(useAppStore.getState().lastProjectId).toBeNull(),
    );
  });

  it('returns_error_without_clearing_store_on_non_404_error', async () => {
    vi.mocked(getProject).mockRejectedValue(new ApiError(500, 'server unavailable') as never);
    renderHook('/?project_id=PROJ-OLD', {
      seedStore: {
        currentProjectId: 'PROJ-OLD',
        currentProjectTitle: 'Old',
        currentProjectRecord: { ...FULL_RECORD, project_id: 'PROJ-OLD', title: 'Old' },
      },
    });
    await waitFor(() => expect(screen.getByTestId('resolution')).toHaveTextContent('error'));
    expect(useAppStore.getState().currentProjectId).toBe('PROJ-OLD');
  });

  it('does_not_reuse_stale_stored_record_for_different_requested_project', () => {
    vi.mocked(getProject).mockReturnValue(new Promise(() => {}));

    renderHook('/?project_id=PROJ-NEW', {
      seedStore: {
        currentProjectId: 'PROJ-OLD',
        currentProjectTitle: 'Old',
        currentProjectRecord: {
          ...FULL_RECORD,
          project_id: 'PROJ-OLD',
          title: 'Old',
        },
      },
    });

    // Should be resolving, not resolved (stored record is for a different project)
    expect(screen.getByTestId('resolution')).toHaveTextContent('resolving');
    expect(screen.getByTestId('currentProjectId')).toHaveTextContent('PROJ-NEW');
  });

  it('does_not_promote_lastProjectId_into_requested_project', () => {
    renderHook('/', {
      seedStore: { lastProjectId: 'PROJ-STALE' },
    });

    expect(screen.getByTestId('resolution')).toHaveTextContent('missing');
    expect(screen.getByTestId('requestedProjectId')).toHaveTextContent('null');
    expect(getProject).not.toHaveBeenCalled();
  });

  it('keeps_route_project_id_visible_while_resolution_pending', () => {
    vi.mocked(getProject).mockReturnValue(new Promise(() => {}));

    renderHook('/?project_id=PROJ-VISIBLE');

    expect(screen.getByTestId('routeProjectId')).toHaveTextContent('PROJ-VISIBLE');
    expect(screen.getByTestId('requestedProjectId')).toHaveTextContent('PROJ-VISIBLE');
  });

  it('does_not_set_current_project_when_no_requested_project_exists', () => {
    renderHook('/');

    expect(useAppStore.getState().currentProjectId).toBeNull();
    expect(useAppStore.getState().currentProjectRecord).toBeNull();
  });
});
