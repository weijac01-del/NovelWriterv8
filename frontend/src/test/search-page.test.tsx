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
});
