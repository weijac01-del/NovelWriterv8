import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ArtifactBrowserPage } from '../pages/ArtifactBrowserPage';
import { DEFAULT_TEST_PROJECT, renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getArtifactDetail: vi.fn(),
}));

import { getArtifacts, getArtifactDetail } from '../api/client';

const mockedArtifacts = [
  { artifact_id: 'artifact-a', type: 'novel_spec', producer_step: 'spec', checkpoint_id: 'run-1', project_id: 'proj-1' },
  { artifact_id: 'artifact-b', type: 'chapter_packet', producer_step: 'draft', checkpoint_id: 'run-2', project_id: 'proj-2' },
  { artifact_id: 'artifact-c', type: 'normalized_brief', producer_step: 'normalize', checkpoint_id: 'run-3', project_id: 'proj-3' },
];

describe('artifact browser', () => {
  beforeEach(() => {
    vi.mocked(getArtifacts).mockResolvedValue({ artifacts: mockedArtifacts });
    vi.mocked(getArtifactDetail).mockImplementation(async (id: string) => ({
      artifact: {
        metadata: { id, type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        revision_id: id === 'artifact-a' ? 'rev-1' : '',
        lock_status: id === 'artifact-a' ? 'locked' : 'unlocked',
      },
    } as never));
  });

  it('renders artifacts and filters by project', async () => {
    renderWithRoute(<ArtifactBrowserPage />, '/artifacts', '/artifacts', { project: DEFAULT_TEST_PROJECT });

    await waitFor(() => expect(screen.getByText('artifact-a')).toBeInTheDocument());

    await userEvent.selectOptions(screen.getAllByRole('combobox')[2], 'proj-1');
    expect(screen.getByText('artifact-a')).toBeInTheDocument();
    expect(screen.queryByText('artifact-b')).not.toBeInTheDocument();
  });

  it('derives type filter options from active artifact data', async () => {
    renderWithRoute(<ArtifactBrowserPage />, '/artifacts', '/artifacts', { project: DEFAULT_TEST_PROJECT });

    await waitFor(() => expect(screen.getByText('artifact-a')).toBeInTheDocument());

    const typeFilter = screen.getAllByRole('combobox')[1];
    expect(screen.getByRole('option', { name: 'Chapter Packet' })).toBeInTheDocument();
    expect(screen.getByRole('option', { name: 'Normalized Brief' })).toBeInTheDocument();

    await userEvent.selectOptions(typeFilter, 'normalized_brief');
    await waitFor(() => {
      expect(vi.mocked(getArtifacts)).toHaveBeenLastCalledWith({
        query: undefined,
        artifact_type: 'normalized_brief',
        project_id: 'PROJ-001',
      });
    });
  });
});
