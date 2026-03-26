import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ArtifactBrowserPage } from '../pages/ArtifactBrowserPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getArtifactDetail: vi.fn(),
}));

import { getArtifacts, getArtifactDetail } from '../api/client';

const mockedArtifacts = [
  { artifact_id: 'artifact-a', type: 'novel_spec', producer_step: 'spec', checkpoint_id: 'run-1', project_id: 'proj-1' },
  { artifact_id: 'artifact-b', type: 'chapter_draft', producer_step: 'draft', checkpoint_id: 'run-2', project_id: 'proj-2' },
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
    renderWithRoute(<ArtifactBrowserPage />, '/artifacts', '/artifacts');

    await waitFor(() => expect(screen.getByText('artifact-a')).toBeInTheDocument());

    await userEvent.selectOptions(screen.getAllByRole('combobox')[2], 'proj-1');
    expect(screen.getByText('artifact-a')).toBeInTheDocument();
    expect(screen.queryByText('artifact-b')).not.toBeInTheDocument();
  });
});
