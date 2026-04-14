import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: { title: 'Archive Siege', genre: 'Thriller', premise: 'A city archive becomes a weapon.' },
  }),
  saveArtifact: vi.fn().mockResolvedValue({ artifact_id: 'SPEC-001', artifact: {} }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [], total: 0 }),
  saveChildDocument: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', document_type: 'market_positioning', document: {} }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: { draft_ready: true, draft_blockers: [] },
    isExportReady: false,
    isSpecLocked: true,
    blueprintPersistence: undefined,
  }),
}));

describe('Blueprint locked-state behavior', () => {
  it('opens sections as read-only when locked', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText('Blueprint Sections')).toBeInTheDocument();
    expect(screen.getByText(/Blueprint is locked for editing\. Open sections to review design decisions/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Create Section/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Edit Section/i })).not.toBeInTheDocument();
    await user.click(screen.getAllByRole('button', { name: 'Open read-only' })[0]);
    expect(screen.getByText(/open in read-only mode/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Save Section' })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Close' })).toBeInTheDocument();
  });
});
