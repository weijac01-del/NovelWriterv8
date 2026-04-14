import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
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
  it('shows locked messaging and suppresses create/edit actions', async () => {
    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText('Blueprint Sections')).toBeInTheDocument();
    expect(screen.getByText(/Blueprint is locked\. Sections are visible for reference/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Create Section/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Edit Section/i })).not.toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: 'Locked for edits' }).length).toBeGreaterThan(0);
  });
});
