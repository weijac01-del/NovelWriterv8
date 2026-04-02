import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { ComparePage } from '../pages/ComparePage';
import { DEFAULT_TEST_PROJECT, renderWithProviders, renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  getArtifactDiff: vi.fn(),
  getArtifactHistory: vi.fn(),
}));

import { getArtifactDetail, getArtifactDiff, getArtifactHistory } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div data-testid="location-echo">{location.pathname}{location.search}</div>;
}

function CompareWithLocation() {
  return (
    <>
      <ComparePage />
      <LocationEcho />
    </>
  );
}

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

  it('shows Change Summary card with additions, removals, and changed sections', async () => {
    // diff: 2 added lines, 1 removed line, 1 chunk header
    vi.mocked(getArtifactDiff).mockResolvedValue({ diff: '@@\n+ line1\n+ line2\n- removed' } as never);

    renderWithRoute(<ComparePage />, '/compare/:artifactId/:otherRevision', '/compare/artifact-a/rev-1');

    await waitFor(() => expect(screen.getByText('Change Summary')).toBeInTheDocument());
    expect(screen.getByText(/\+ 2 additions/)).toBeInTheDocument();
    expect(screen.getByText(/- 1 removals/)).toBeInTheDocument();
    expect(screen.getByText(/1 changed section/)).toBeInTheDocument();
  });

  it('shows Revision Timeline when history is available', async () => {
    vi.mocked(getArtifactHistory).mockResolvedValue({
      artifact_id: 'artifact-a',
      revisions: [
        { revision_id: 'rev-1', updated_at: '2026-01-10T08:00:00Z', updated_by: 'alice', lock_status: 'locked' },
        { revision_id: 'rev-2', updated_at: '2026-01-12T09:00:00Z', updated_by: 'bob', lock_status: 'unlocked' },
      ],
    } as never);

    renderWithRoute(<ComparePage />, '/compare/:artifactId/:otherRevision', '/compare/artifact-a/rev-1');

    await waitFor(() => expect(screen.getByText('Revision Timeline')).toBeInTheDocument());
    // Both revision IDs should appear in the timeline (may also appear in the dropdown)
    expect(screen.getAllByText('rev-1').length).toBeGreaterThan(0);
    expect(screen.getAllByText('rev-2').length).toBeGreaterThan(0);
    expect(screen.getAllByText(/alice/).length).toBeGreaterThan(0);
  });

  it('shows Revision Timeline from artifact.revision_history when historyQuery fails', async () => {
    // historyQuery fails so data is undefined; revisionRows should fall back to artifact.revision_history
    vi.mocked(getArtifactHistory).mockRejectedValue(new Error('history unavailable'));

    renderWithRoute(<ComparePage />, '/compare/:artifactId/:otherRevision', '/compare/artifact-a/rev-1');

    await waitFor(() => expect(screen.getByText('Revision Timeline')).toBeInTheDocument());
    // artifact.revision_history has ['rev-1', 'rev-2'], so both should appear in the timeline
    expect(screen.getAllByText('rev-1').length).toBeGreaterThan(0);
    expect(screen.getAllByText('rev-2').length).toBeGreaterThan(0);
  });

  it('keeps projectless compare navigation project-agnostic', async () => {
    const user = userEvent.setup();
    renderWithProviders(
      <Routes>
        <Route path="/compare/:artifactId/:otherRevision" element={<CompareWithLocation />} />
      </Routes>,
      ['/compare/artifact-a/rev-1'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByText('Compare Versions')).toBeInTheDocument());

    expect(screen.getByRole('link', { name: /back to document/i })).toHaveAttribute(
      'href',
      '/artifacts/artifact-a',
    );

    await user.selectOptions(screen.getByDisplayValue('rev-1'), 'rev-2');

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/compare/artifact-a/rev-2'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });
});
