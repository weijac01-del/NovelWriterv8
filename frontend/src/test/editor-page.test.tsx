import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EditorPage } from '../pages/EditorPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  saveArtifact: vi.fn(),
  validateArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
}));

import { getArtifactDetail, validateArtifact } from '../api/client';

describe('editor page', () => {
  beforeEach(() => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02', summary: 'Summary' },
        story_architecture: { genre: 'fantasy' },
        lock_status: 'unlocked',
      },
    } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
  });

  it('tracks dirty state and supports validation', async () => {
    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText('artifact-a')).toBeInTheDocument());

    const summaryInput = screen.getByDisplayValue('Summary');
    await userEvent.clear(summaryInput);
    await userEvent.type(summaryInput, 'Updated summary');

    expect(screen.getByText('Unsaved changes')).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: /validate/i }));
    await waitFor(() => expect(validateArtifact).toHaveBeenCalled());
  });
});
