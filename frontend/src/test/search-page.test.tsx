import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { SearchPage } from '../pages/SearchPage';
import { renderWithProviders, renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  globalSearch: vi.fn(),
}));

import { globalSearch } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div data-testid="location-echo">{location.pathname}{location.search}</div>;
}

describe('SearchPage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(globalSearch).mockResolvedValue({ results: [] } as never);
  });

  it('renders dedicated search controls with compact empty guidance', async () => {
    renderWithRoute(<SearchPage />, '/search', '/search');

    expect(screen.getByRole('heading', { name: 'Search' })).toBeInTheDocument();
    expect(screen.getByRole('group', { name: 'Search scope' })).toBeInTheDocument();
    expect(screen.getByText(/Search everything in your project/i)).toBeInTheDocument();
    expect(screen.getByText(/Find chapter drafts, Blueprint documents/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /^Blueprint$/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /^Chapter draft$/i })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /archive siege chapter packet/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /runtime quick draft run/i })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /all results/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /workflow runs/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /compatibility docs/i })).toBeInTheDocument();

    const input = screen.getByLabelText('Project, workflow, and document search');
    await waitFor(() => {
      expect(document.activeElement).toBe(input);
    });
  });

  it('renders desktop two-column layout with sidebar and main area', async () => {
    renderWithRoute(<SearchPage />, '/search', '/search');

    // The sidebar holds the search controls and suggestions
    expect(screen.getByRole('complementary')).toBeInTheDocument(); // <aside>
    // The main empty hint is in the main area
    expect(screen.getByTestId('search-main-empty-hint')).toBeInTheDocument();
  });

  it('runs search and shows grouped results actions', async () => {
    vi.mocked(globalSearch).mockResolvedValue({
      results: [
        {
          id: 'RUN-1',
          kind: 'run',
          summary: {
            project_id: 'TEST-001',
            project_title: 'Test Project',
            title: 'Workflow Run',
          },
        },
      ],
    } as never);

    const user = userEvent.setup();
    renderWithRoute(<SearchPage />, '/search', '/search');

    await user.type(screen.getByLabelText('Project, workflow, and document search'), 'workflow');

    await waitFor(() => {
      expect(globalSearch).toHaveBeenCalledWith('workflow');
    });

    expect(await screen.findByText('Results (1)')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Workflow' })).toBeInTheDocument();
  });

  it('shows owner cues and owner-first CTA labels for artifact hits', async () => {
    vi.mocked(globalSearch).mockResolvedValue({
      results: [
        {
          id: 'BP-1',
          kind: 'artifact',
          summary: {
            project_id: 'TEST-001',
            project_title: 'Test Project',
            title: 'World Rules',
            type: 'novel_spec',
          },
        },
        {
          id: 'PLAN-1',
          kind: 'artifact',
          summary: {
            project_id: 'TEST-001',
            project_title: 'Test Project',
            title: 'Chapter Packet 1',
            type: 'chapter_packet',
          },
        },
      ],
    } as never);

    const user = userEvent.setup();
    renderWithRoute(<SearchPage />, '/search', '/search');
    await user.type(screen.getByLabelText('Project, workflow, and document search'), 'ch');

    expect(await screen.findByText(/Owned by Blueprint/i)).toBeInTheDocument();
    expect(await screen.findByText(/Owned by Planning Studio/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Planning Studio' })).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: 'Inspect Compatibility Detail' }).length).toBe(2);
  });

  it('routes owner-typed artifacts to owning surfaces first and preserves search return context', async () => {
    vi.mocked(globalSearch).mockResolvedValue({
      results: [
        {
          id: 'CHD-1',
          kind: 'artifact',
          summary: {
            project_id: 'TEST-001',
            project_title: 'Test Project',
            title: 'Chapter 1',
            type: 'chapter_draft',
            chapter_id: 'CH-1',
          },
        },
      ],
    } as never);

    const user = userEvent.setup();
    renderWithProviders(
      <Routes>
        <Route path="/search" element={<SearchPage />} />
        <Route path="/workstation" element={<LocationEcho />} />
      </Routes>,
      ['/search'],
    );

    await user.type(screen.getByLabelText('Project, workflow, and document search'), 'chapter');
    await user.click(await screen.findByRole('button', { name: 'Open Writing Studio' }));

    await waitFor(() => {
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/workstation?project_id=TEST-001&chapter_id=CH-1');
    });
    expect(screen.getByTestId('location-echo')).toHaveTextContent('from=search');
    expect(screen.getByTestId('location-echo')).toHaveTextContent('return_to=%2Fsearch%3Fproject_id%3DTEST-001%26q%3Dchapter');
  });

  it('shows neutral fallback title for results with no backend title', async () => {
    vi.mocked(globalSearch).mockResolvedValue({
      results: [
        {
          id: 'RUN-2',
          kind: 'run',
          summary: { project_id: 'TEST-001', project_title: 'Test Project' },
        },
        {
          id: 'ART-1',
          kind: 'artifact',
          summary: { project_id: 'TEST-001', project_title: 'Test Project' },
        },
      ],
    } as never);

    const user = userEvent.setup();
    renderWithRoute(<SearchPage />, '/search', '/search');
    await user.type(screen.getByLabelText('Project, workflow, and document search'), 'te');

    await waitFor(() => {
      expect(screen.getByText('Results (2)')).toBeInTheDocument();
    });

    // Fallback labels must be descriptive, not hollow generic strings
    expect(screen.getByText('Untitled workflow run')).toBeInTheDocument();
    expect(screen.getByText('Untitled document')).toBeInTheDocument();
    // Old "Workflow run result" / "Document result" style must not appear
    expect(screen.queryByText('Workflow run result')).not.toBeInTheDocument();
    expect(screen.queryByText('Document result')).not.toBeInTheDocument();
  });

  it('renders explicit error state instead of no-results when search fails', async () => {
    vi.mocked(globalSearch).mockRejectedValue(new Error('network unavailable'));

    const user = userEvent.setup();
    renderWithRoute(<SearchPage />, '/search', '/search');
    await user.type(screen.getByLabelText('Project, workflow, and document search'), 'workflow');

    expect(await screen.findByText('Couldn’t load search results')).toBeInTheDocument();
    expect(screen.queryByText(/No matches found/i)).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Retry search' })).toBeInTheDocument();
  });
});
