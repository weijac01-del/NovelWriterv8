/**
 * compatibility-redirects.test.tsx
 *
 * Proves that demoted old-surface routes (/runs, /artifacts, /analytics) redirect
 * to the correct primary surfaces while preserving the project_id query param.
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter, Routes, Route, useLocation } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ContextPreservingRedirect } from '../App';

function LocationCapture() {
  const location = useLocation();
  return (
    <div>
      <span data-testid="pathname">{location.pathname}</span>
      <span data-testid="search">{location.search}</span>
    </div>
  );
}

function renderRedirectRoutes(initialEntry: string) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={[initialEntry]}>
        <Routes>
          {/* Demoted compatibility routes — mirror App.tsx */}
          <Route path="/runs" element={<ContextPreservingRedirect to="/dashboard" />} />
          <Route path="/artifacts" element={<ContextPreservingRedirect to="/workstation" />} />
          <Route path="/analytics" element={<ContextPreservingRedirect to="/dashboard" />} />
          {/* Destination routes — just capture the resulting location */}
          <Route path="/dashboard" element={<LocationCapture />} />
          <Route path="/workstation" element={<LocationCapture />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

// ---------------------------------------------------------------------------
// /runs compatibility redirect
// ---------------------------------------------------------------------------

describe('/runs compatibility redirect', () => {
  it('redirects /runs to /dashboard', () => {
    renderRedirectRoutes('/runs');
    expect(screen.getByTestId('pathname').textContent).toBe('/dashboard');
  });

  it('preserves project_id when redirecting /runs?project_id=PROJ-001 → /dashboard?project_id=PROJ-001', () => {
    renderRedirectRoutes('/runs?project_id=PROJ-001');
    expect(screen.getByTestId('pathname').textContent).toBe('/dashboard');
    expect(screen.getByTestId('search').textContent).toBe('?project_id=PROJ-001');
  });

  it('drops old-surface-only filter params that have no meaning on the destination', () => {
    renderRedirectRoutes('/runs?project_id=PROJ-001&filter=active&sort=created_at');
    expect(screen.getByTestId('pathname').textContent).toBe('/dashboard');
    // Only project_id should survive — old filter params are irrelevant on /dashboard
    expect(screen.getByTestId('search').textContent).toBe('?project_id=PROJ-001');
    expect(screen.getByTestId('search').textContent).not.toContain('filter');
    expect(screen.getByTestId('search').textContent).not.toContain('sort');
  });

  it('redirects bare /runs (no params) cleanly without appending a query string', () => {
    renderRedirectRoutes('/runs');
    expect(screen.getByTestId('search').textContent).toBe('');
  });
});

// ---------------------------------------------------------------------------
// /analytics compatibility redirect
// ---------------------------------------------------------------------------

describe('/analytics compatibility redirect', () => {
  it('redirects /analytics to /dashboard', () => {
    renderRedirectRoutes('/analytics');
    expect(screen.getByTestId('pathname').textContent).toBe('/dashboard');
  });

  it('preserves project_id when redirecting /analytics?project_id=PROJ-001 → /dashboard?project_id=PROJ-001', () => {
    renderRedirectRoutes('/analytics?project_id=PROJ-001');
    expect(screen.getByTestId('pathname').textContent).toBe('/dashboard');
    expect(screen.getByTestId('search').textContent).toBe('?project_id=PROJ-001');
  });

  it('redirects bare /analytics (no params) cleanly without appending a query string', () => {
    renderRedirectRoutes('/analytics');
    expect(screen.getByTestId('search').textContent).toBe('');
  });
});

// ---------------------------------------------------------------------------
// /artifacts compatibility redirect
// ---------------------------------------------------------------------------

describe('/artifacts compatibility redirect', () => {
  it('redirects /artifacts to /workstation', () => {
    renderRedirectRoutes('/artifacts');
    expect(screen.getByTestId('pathname').textContent).toBe('/workstation');
  });

  it('preserves project_id when redirecting /artifacts?project_id=PROJ-001 → /workstation?project_id=PROJ-001', () => {
    renderRedirectRoutes('/artifacts?project_id=PROJ-001');
    expect(screen.getByTestId('pathname').textContent).toBe('/workstation');
    expect(screen.getByTestId('search').textContent).toBe('?project_id=PROJ-001');
  });

  it('redirects bare /artifacts (no params) cleanly without appending a query string', () => {
    renderRedirectRoutes('/artifacts');
    expect(screen.getByTestId('search').textContent).toBe('');
  });
});
