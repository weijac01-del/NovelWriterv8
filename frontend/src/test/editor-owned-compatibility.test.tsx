import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen } from '@testing-library/react';
import { EditorPage } from '../pages/EditorPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn().mockResolvedValue({
    project_id: null,
    artifact: {
      metadata: {
        id: 'CHPK-1',
        type: 'chapter_packet',
        status: 'ready',
        version: '1',
        created: '2026-01-01',
        updated: '2026-01-02',
      },
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      lock_status: 'unlocked',
    },
  }),
  getArtifactEditorProfile: vi.fn().mockResolvedValue({
    artifact_id: 'CHPK-1',
    artifact_type: 'chapter_packet',
    canonical_mode: 'manuscript',
    supported_modes: ['manuscript', 'raw'],
    manuscript_field: 'manuscript_html',
  }),
  saveArtifact: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: vi.fn().mockReturnValue({
    setCurrentProject: vi.fn(),
  }),
}));

describe('Editor compatibility ownership containment', () => {
  beforeEach(() => vi.clearAllMocks());

  it('keeps owned compatibility documents read-only when project linkage is missing', async () => {
    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/CHPK-1');

    expect(await screen.findByText('Compatibility editor is read-only for owned documents')).toBeInTheDocument();
    expect(screen.getByText(/project linkage is missing/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Save$/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /open writing studio/i })).not.toBeInTheDocument();
  });
});
