import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { SearchPage } from '../pages/SearchPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  globalSearch: vi.fn(),
}));

import { globalSearch } from '../api/client';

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
