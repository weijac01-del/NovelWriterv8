import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ComparePage } from '../pages/ComparePage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  getArtifactDiff: vi.fn(),
  getArtifactHistory: vi.fn(),
}));

import { getArtifactDetail, getArtifactDiff, getArtifactHistory } from '../api/client';

describe('compare page', () => {
  beforeEach(() => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '' },
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'locked',
      },
    } as never);
    vi.mocked(getArtifactHistory).mockResolvedValue({ artifact_id: 'artifact-a', revisions: ['rev-1', 'rev-2'] } as never);
    vi.mocked(getArtifactDiff).mockResolvedValue({ diff: '+ hello' } as never);
  });

  it('renders metadata comparison and allows revision switching', async () => {
    renderWithRoute(<ComparePage />, '/compare/:artifactId/:otherRevision', '/compare/artifact-a/rev-1');

    await waitFor(() => expect(screen.getByText('Metadata Comparison')).toBeInTheDocument());
    expect(screen.getByText('Raw Diff')).toBeInTheDocument();

    await userEvent.selectOptions(screen.getByDisplayValue('rev-1'), 'rev-2');
    expect(screen.getByRole('link', { name: /back to document/i })).toBeInTheDocument();
  });

  // WS-4C — Compare page context header
  it('shows a context description explaining which revisions are being compared', async () => {
    renderWithRoute(<ComparePage />, '/compare/:artifactId/:otherRevision', '/compare/artifact-a/rev-1');

    await waitFor(() => expect(screen.getByText('Compare Versions')).toBeInTheDocument());
    // The page subtitle should describe both revisions in a single sentence
    const subtitle = screen.getByText(/Comparing revision/i);
    expect(subtitle).toHaveTextContent('rev-2');
    expect(subtitle).toHaveTextContent('rev-1');
  });
});
