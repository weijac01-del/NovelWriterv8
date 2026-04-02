import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { ArtifactBrowserPage } from '../pages/ArtifactBrowserPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders, renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getArtifactDetail: vi.fn(),
}));

import { getArtifacts, getArtifactDetail } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div data-testid="location-echo">{location.pathname}{location.search}</div>;
}

describe('artifact browser truth', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('hydrates metadata for all artifacts, not just first 30', async () => {
    // Create 35 artifacts to exceed the old slice(0,30) limit
    const artifacts = Array.from({ length: 35 }, (_, i) => ({
      artifact_id: `ART-${String(i + 1).padStart(3, '0')}`,
      type: 'novel_spec',
      producer_step: 'spec',
      checkpoint_id: 'run-1',
      project_id: 'proj-1',
    }));

    vi.mocked(getArtifacts).mockResolvedValue({ artifacts });
    vi.mocked(getArtifactDetail).mockImplementation(async (id: string) => ({
      artifact: {
        metadata: { id, type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        revision_id: 'rev-1',
        lock_status: 'unlocked',
      },
    } as never));

    renderWithRoute(<ArtifactBrowserPage />, '/artifacts', '/artifacts', { project: DEFAULT_TEST_PROJECT });

    // Wait for the table to render
    await waitFor(() => {
      expect(screen.getByText('ART-001')).toBeInTheDocument();
    });

    // getArtifactDetail should be called for ALL 35 artifacts, not just 30
    expect(vi.mocked(getArtifactDetail)).toHaveBeenCalledTimes(35);
  });

  it('uses artifact_id as detail map key, not metadata.id', async () => {
    // Scenario: metadata.id differs from artifact_id (internal vs surface)
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        { artifact_id: 'SPEC-000001', type: 'novel_spec', producer_step: 'spec', checkpoint_id: 'run-1', project_id: 'proj-1' },
      ],
    });
    vi.mocked(getArtifactDetail).mockImplementation(async () => ({
      artifact: {
        metadata: { id: 'internal-id-123', type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        revision_id: 'rev-1',
        lock_status: 'locked',
      },
    } as never));

    renderWithRoute(<ArtifactBrowserPage />, '/artifacts', '/artifacts', { project: DEFAULT_TEST_PROJECT });

    await waitFor(() => {
      expect(screen.getByText('SPEC-000001')).toBeInTheDocument();
    });

    // The revision column should show the resolved value, not "Loading…"
    // because we key by artifact_id (SPEC-000001), not metadata.id (internal-id-123)
    await waitFor(() => {
      expect(screen.getByText('rev-1')).toBeInTheDocument();
    });
    expect(screen.queryByText('Loading…')).not.toBeInTheDocument();
  });

  it('shows dash for lock status when detail query returns unknown', async () => {
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        { artifact_id: 'ART-001', type: 'novel_spec', producer_step: 'spec', checkpoint_id: 'run-1', project_id: 'proj-1' },
      ],
    });
    vi.mocked(getArtifactDetail).mockImplementation(async () => ({
      artifact: {
        metadata: { id: 'ART-001', type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        lock_status: 'unknown',
      },
    } as never));

    renderWithRoute(<ArtifactBrowserPage />, '/artifacts', '/artifacts', { project: DEFAULT_TEST_PROJECT });

    await waitFor(() => {
      expect(screen.getByText('ART-001')).toBeInTheDocument();
    });

    // Should show dashes for unknown lock status and missing revision
    await waitFor(() => {
      const dashes = screen.getAllByText('—');
      expect(dashes.length).toBeGreaterThanOrEqual(2); // revision dash + lock dash
    });
    // Should NOT show "Loading…" or "Unknown"
    expect(screen.queryByText('Loading…')).not.toBeInTheDocument();
    expect(screen.queryByText('Unknown')).not.toBeInTheDocument();
  });

  it('keeps projectless artifacts on project-agnostic editor routes', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'ART-001',
          type: 'novel_spec',
          producer_step: 'spec',
          checkpoint_id: 'run-1',
          project_id: null,
        },
      ],
    } as never);
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'ART-001', type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        revision_id: 'rev-1',
        lock_status: 'unlocked',
      },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/artifacts" element={<ArtifactBrowserPage />} />
        <Route path="/editor/:artifactId" element={<LocationEcho />} />
      </Routes>,
      ['/artifacts?scope=global'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => {
      expect(screen.getByText('ART-001')).toBeInTheDocument();
    });

    await user.click(screen.getByRole('button', { name: /edit/i }));

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/editor/ART-001'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });
});
