import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'unlocked', revision_count: 1 }],
  }),
  getArtifactDetail: vi.fn().mockRejectedValue(new Error('spec unavailable')),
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
    handoff: { draft_ready: false, draft_blockers: [] },
    isExportReady: false,
    isSpecLocked: false,
    blueprintPersistence: undefined,
  }),
}));

describe('Blueprint section-status failure granularity', () => {
  it('shows source-specific failure labels in fail-closed status state', async () => {
    renderWithProviders(<BlueprintPage />);

    const errorCard = await screen.findByTestId('blueprint-section-status-error');
    expect(errorCard).toHaveTextContent('Blueprint fields source failed.');
    expect(errorCard).not.toHaveTextContent('Section document source failed.');
  });
});
