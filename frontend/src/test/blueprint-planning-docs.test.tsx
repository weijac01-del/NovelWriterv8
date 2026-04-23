import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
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

describe('Blueprint surface contract', () => {
  beforeEach(() => vi.clearAllMocks());

  it('renders Blueprint Sections with the final section inventory labels', async () => {
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('blueprint-sections');
    expect(screen.getAllByText('Premise & Positioning').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Story Structure').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Cast').length).toBeGreaterThan(0);
    expect(screen.getAllByText('World & Continuity').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Chapter Spine').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Style & Editorial Intent').length).toBeGreaterThan(0);
    expect(screen.getAllByText('Revision Guardrails').length).toBeGreaterThan(0);
    expect(screen.queryByText(/Foundation Documents/i)).not.toBeInTheDocument();
  });

  it('does not expose normal Blueprint routes into Writing Studio or detail/admin flows', async () => {
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('blueprint-sections');
    expect(screen.queryByText(/Open in Writing Studio/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/View Full Details/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Advanced Source/i)).not.toBeInTheDocument();
  });

  it('opens the focused Blueprint Section editor for Premise & Positioning and saves both spec and positioning data', async () => {
    const { saveArtifact, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    expect(screen.getByTestId('blueprint-section-modal')).toBeInTheDocument();
    expect(screen.getByLabelText('Title')).toBeInTheDocument();
    expect(screen.getByLabelText('Promise statement')).toBeInTheDocument();

    await user.type(screen.getByLabelText('Promise statement'), 'Market promise');
    await user.click(screen.getByTestId('blueprint-section-modal-save-premise_positioning'));

    await waitFor(() => expect(vi.mocked(saveArtifact)).toHaveBeenCalled());
    await waitFor(() => expect(vi.mocked(saveChildDocument)).toHaveBeenCalled());
  });

  it('keeps style editing inside Blueprint and removes inline mini-editor behavior', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    expect(screen.queryByLabelText('Tone')).not.toBeInTheDocument();
    await user.click(await screen.findByTestId('blueprint-open-section-style_editorial_intent'));
    expect(screen.getByLabelText('Tone')).toBeInTheDocument();
    expect(screen.queryByLabelText('Title')).not.toBeInTheDocument();
  });

  it('preserves richer structured Blueprint fields across the section model', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-create-section-story_structure'));
    expect(screen.getByLabelText('Structure Model / Framework')).toBeInTheDocument();
    expect(screen.getByLabelText('Central Conflict')).toBeInTheDocument();
    expect(screen.getByLabelText('Themes')).toBeInTheDocument();
    await user.click(screen.getByTestId('blueprint-section-modal-cancel'));

    await user.click(await screen.findByTestId('blueprint-create-section-chapter_spine'));
    expect(screen.getByLabelText('Target Word Count')).toBeInTheDocument();
    expect(screen.getByLabelText('Target Chapter Count')).toBeInTheDocument();
    await user.click(screen.getByTestId('blueprint-section-modal-cancel'));

    await user.click(await screen.findByTestId('blueprint-create-section-cast'));
    expect(screen.getByLabelText('Protagonist')).toBeInTheDocument();
    await user.click(screen.getByTestId('blueprint-section-modal-cancel'));

    await user.click(await screen.findByTestId('blueprint-create-section-world_setting'));
    expect(screen.getByLabelText('Setting')).toBeInTheDocument();
  });

  it('opens Create Section in a true full-screen modal and closes cleanly', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));

    const overlay = await screen.findByTestId('blueprint-section-modal-overlay');
    const modal = await screen.findByTestId('blueprint-section-modal');
    expect(modal).toBeInTheDocument();
    expect(overlay).toHaveStyle({ inset: '0px', background: 'rgba(0,0,0,0.65)' });
    expect(modal).toHaveStyle({ width: '100%', height: '100%', borderRadius: '0' });
    // Scroll lock is now handled by Radix Dialog's react-remove-scroll primitive
    expect(modal).toHaveAttribute('role', 'dialog');

    await user.click(screen.getByTestId('blueprint-section-modal-cancel'));
    expect(screen.queryByTestId('blueprint-section-modal')).not.toBeInTheDocument();
  });

  it('supports Escape to close the Blueprint Section modal without leaving Blueprint', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    expect(screen.getByTestId('blueprint-section-modal')).toBeInTheDocument();

    await user.keyboard('{Escape}');
    expect(screen.queryByTestId('blueprint-section-modal')).not.toBeInTheDocument();
    expect(screen.getByTestId('blueprint-sections')).toBeInTheDocument();
  });
});
