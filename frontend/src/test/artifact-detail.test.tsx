import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ArtifactDetailPage } from '../pages/ArtifactDetailPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  validateArtifact: vi.fn(),
  lockArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
  getArtifactHistory: vi.fn(),
  getArtifactLineage: vi.fn(),
  getArtifactDiff: vi.fn(),
}));

import { getArtifactDetail, getArtifactHistory, getArtifactLineage, getArtifactDiff } from '../api/client';

describe('artifact detail page', () => {
  beforeEach(() => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'locked',
      },
    } as never);
    vi.mocked(getArtifactHistory).mockResolvedValue({ artifact_id: 'artifact-a', revisions: ['rev-1', 'rev-2'] } as never);
    vi.mocked(getArtifactLineage).mockResolvedValue({ artifact_id: 'artifact-a', parent_revision: 'rev-1', children: [], revision_history: ['rev-1', 'rev-2'] } as never);
    vi.mocked(getArtifactDiff).mockResolvedValue({ diff: '+ change' } as never);
  });

  it('shows rendered and diff tabs', async () => {
    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-a');

    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument());

    await userEvent.click(screen.getByRole('button', { name: 'Rendered' }));
    expect(screen.getByText('Story Architecture')).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: 'Diff / Compare' }));
    expect(screen.getByRole('option', { name: 'Select revision to compare…' })).toBeInTheDocument();
  });
});
