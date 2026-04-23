import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes } from 'react-router-dom';
import { EditorPage } from '../pages/EditorPage';
import { renderWithProviders, renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  saveArtifact: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
}));

import { getArtifactDetail, getArtifactEditorProfile, saveArtifact, validateArtifact, validateAndLockArtifact } from '../api/client';

const blueprintArtifact = {
  metadata: {
    id: 'artifact-a',
    type: 'novel_spec',
    status: 'ready',
    version: '1',
    created: '2026-01-01',
    updated: '2026-01-02',
    summary: 'Summary',
  },
  revision_id: 'rev-1',
  lock_status: 'unlocked',
};

describe('editor page', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: blueprintArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'artifact-a', artifact: blueprintArtifact } as never);
  });

  it('keeps owned Blueprint documents read-only on the compatibility route when project linkage is missing', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: blueprintArtifact, project_id: null } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(null as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    expect(await screen.findByText('Compatibility editor is read-only for owned documents')).toBeInTheDocument();
    expect(screen.getByText(/This document is owned by Blueprint/i)).toBeInTheDocument();
    expect(screen.getByText(/project linkage is missing/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /open blueprint/i })).not.toBeInTheDocument();
  });

  it('routes owned Blueprint documents back to Blueprint when project linkage is present', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: blueprintArtifact, project_id: 'PROJ-001', project_title: 'Archive Siege' } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(null as never);

    renderWithProviders(
      <Routes>
        <Route path="/editor/:artifactId" element={<EditorPage />} />
        <Route path="/blueprint" element={<div>Blueprint Surface</div>} />
      </Routes>,
      ['/editor/artifact-a'],
    );

    expect(await screen.findByText('Compatibility editor is read-only for owned documents')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Open Blueprint/i }));
    expect(await screen.findByText('Blueprint Surface')).toBeInTheDocument();
  });

  it('routes chapter-text compatibility documents to Writing Studio using chapter identifiers', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockResolvedValue({
      project_id: 'PROJ-001',
      artifact: {
        metadata: { id: 'MANU-001', type: 'chapter_draft', status: 'ready', version: '1', created: '', updated: '' },
        chapter_id: 'CH-001',
        packet_id: 'CHPK-001',
        lock_status: 'unlocked',
      },
    } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(null as never);

    renderWithProviders(
      <Routes>
        <Route path="/editor/:artifactId" element={<EditorPage />} />
        <Route path="/workstation" element={<div>Writing Studio</div>} />
      </Routes>,
      ['/editor/MANU-001'],
    );

    expect(await screen.findByText(/This document is owned by Writing Studio/i)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Open Writing Studio/i }));
    expect(await screen.findByText('Writing Studio')).toBeInTheDocument();
  });
});
