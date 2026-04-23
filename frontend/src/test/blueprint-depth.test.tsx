import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'unlocked', revision_count: 1 }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: { title: 'Archive Siege', genre: 'Thriller', premise: 'A city archive becomes a weapon.', tone: 'Pressured' },
  }),
  saveArtifact: vi.fn().mockResolvedValue({ artifact_id: 'SPEC-001', artifact: {} }),
  listChildDocuments: vi.fn().mockResolvedValue({
    documents: [{ document_type: 'story_structure', act_summaries: ['Act I'], midpoint_turn: 'Reveal' }],
    total: 1,
  }),
  saveChildDocument: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', document_type: 'story_structure', document: {} }),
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

describe('Blueprint section depth', () => {
  it('shows meaningful card summaries without exposing internal document/admin language', async () => {
    renderWithProviders(<BlueprintPage />);

    expect((await screen.findAllByText('Archive Siege')).length).toBeGreaterThan(0);
    expect(screen.getByText('Story Structure')).toBeInTheDocument();
    expect(screen.queryByText(/document_type/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/artifact_id/i)).not.toBeInTheDocument();
  });

  it('opens the Story Structure editor as a full-screen Blueprint Section editor', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-story_structure'));
    expect(screen.getByTestId('blueprint-section-modal')).toBeInTheDocument();
    expect(screen.getByText('Blueprint Section')).toBeInTheDocument();
    expect(screen.getByLabelText(/Beat model/i)).toBeInTheDocument();
    expect(screen.queryByText('story_structure')).not.toBeInTheDocument();
  });
});
