import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';
import { getArtifactDetail, getArtifacts, provisionProjectBlueprint, saveArtifact } from '../api/client';

// Fresh project: no spec artifact exists, empty artifacts list
vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [] }),
  getArtifactDetail: vi.fn().mockResolvedValue({ artifact: {} }),
  provisionProjectBlueprint: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'NEW-SPEC',
    created: true,
    artifact: { metadata: { id: 'NEW-SPEC', type: 'novel_spec' } },
  }),
  saveArtifact: vi.fn().mockResolvedValue({ artifact_id: 'NEW-SPEC', artifact: {} }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [], total: 0 }),
  saveChildDocument: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    document_type: 'character_document',
    document: {
      metadata: {
        id: 'CD-001', type: 'character_document', status: 'draft', version: '1',
        created: '', updated: '', depends_on: [], tags: [],
        provenance: { source: '', rights: '' }, summary: '',
      },
      characters: [],
    },
  }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'My Fresh Novel',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
    setCurrentProject: vi.fn(),
    currentProjectRecord: {
      project_id: 'PROJ-001',
      title: 'My Fresh Novel',
      status: 'draft',
      workflow_mode: 'hybrid',
      created_at: '2026-01-01T00:00:00Z',
      updated_at: '2026-01-01T00:00:00Z',
    },
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: null,
    isExportReady: false,
    actions: {},
    isSpecLocked: false,
    blueprintPersistence: undefined,
  }),
}));

describe('BlueprintPage fresh project (no spec artifact)', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(getArtifacts).mockResolvedValue({ artifacts: [] } as never);
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: {} } as never);
  });

  it('creates a Blueprint shell on the Blueprint surface', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');

    await user.click(screen.getByRole('button', { name: /Create Blueprint/i }));
    expect(vi.mocked(provisionProjectBlueprint)).toHaveBeenCalledWith('PROJ-001');
  });

  it('shows the fresh project state card', async () => {
    renderWithProviders(<BlueprintPage />);
    const freshState = await screen.findByTestId('blueprint-fresh-state');
    expect(freshState).toBeInTheDocument();
  });

  it('shows project name in the fresh project state', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');
    const matches = screen.getAllByText('My Fresh Novel');
    expect(matches.length).toBeGreaterThan(0);
  });

  it('provides a Blueprint creation path directly on Blueprint page', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');

    expect(screen.getByRole('button', { name: /Create Blueprint/i })).toBeInTheDocument();
  });

  it('still shows Blueprint Sections grid for fresh project', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');
    expect(screen.getByTestId('blueprint-sections')).toBeInTheDocument();
  });

  it('shows explicit create-blueprint gating for child-doc sections when no spec exists', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    expect(screen.getAllByText(/Blueprint required before section editing/i).length).toBeGreaterThan(0);

    // "Create Section" buttons must NOT appear without a Blueprint
    expect(screen.queryByRole('button', { name: /Create Section/i })).not.toBeInTheDocument();
  });

  it('uses "Blueprint Sections" language (not "Foundation Documents")', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    expect(screen.getByText('Blueprint Sections')).toBeInTheDocument();
    expect(screen.queryByText(/Foundation Documents/i)).not.toBeInTheDocument();
  });

  it('does not close modal on unsaved Escape dismissal when user declines discard', async () => {
    const user = userEvent.setup();
    vi.spyOn(window, 'confirm').mockReturnValueOnce(false);

    vi.mocked(getArtifacts).mockResolvedValueOnce({
      artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'unlocked', revision_count: 1 }],
    } as never);
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: { title: '', premise: '' },
    } as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-create-section-style_editorial_intent'));
    await user.type(screen.getByLabelText('Tone'), 'Tense');

    await user.keyboard('{Escape}');
    expect(screen.getByTestId('blueprint-section-modal')).toBeInTheDocument();
  });

  it('keeps modal open and shows error when composite child-doc save fails after spec save succeeds', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifacts).mockResolvedValueOnce({
      artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'unlocked', revision_count: 1 }],
    } as never);
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({ artifact: { title: 'Archive Siege' } } as never);
    vi.mocked(saveArtifact).mockResolvedValueOnce({ artifact_id: 'SPEC-001', artifact: {} } as never);
    const { saveChildDocument } = await import('../api/client');
    vi.mocked(saveChildDocument).mockRejectedValueOnce(new Error('child-doc down') as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    await user.type(screen.getByLabelText('Premise'), 'A governed premise');
    await user.click(screen.getByTestId('blueprint-section-modal-save-premise_positioning'));

    await waitFor(() => expect(vi.mocked(saveArtifact)).toHaveBeenCalled());
    await waitFor(() => expect(vi.mocked(saveChildDocument)).toHaveBeenCalled());
    expect(screen.getByTestId('blueprint-section-modal')).toBeInTheDocument();
  });
});

describe('BlueprintPage default auto-provisioned project path', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'SPEC-001',
          type: 'novel_spec',
          lock_status: 'unlocked',
          project_id: 'PROJ-001',
          checkpoint_id: null,
          producer_step: 'project_bootstrap',
          project_ids: ['PROJ-001'],
          run_ids: [],
          revision_id: 'SPEC-001',
          revision_count: 1,
          updated_at: '2026-01-01T00:00:00Z',
          updated_by: 'project-bootstrap',
        },
      ],
    } as never);
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: {},
        lock_status: 'unlocked',
        commercial_positioning: {
          genre: '',
          subgenre: '',
          audience_segment: '',
          promise_statement: '',
          trope_bundle: { must: [], prefer: [], avoid: [] },
          comps_shape: [],
          series_strategy: '',
        },
        story_architecture: {
          beat_model: '',
          framework_id: null,
          framework_notes: '',
          act_summaries: [],
          midpoint_turn: '',
          climax_design: '',
          theme_statement: '',
          twist_budget: 0,
        },
        chapter_plan: {
          chapter_count: 0,
          target_word_count: 0,
          chapter_targets: [],
          pov_plan: '',
          cliffhanger_cadence: '',
        },
      },
    } as never);
  });

  it('opens the default Blueprint surface directly instead of showing the legacy create card', async () => {
    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByTestId('blueprint-sections')).toBeInTheDocument();
    expect(screen.queryByTestId('blueprint-fresh-state')).not.toBeInTheDocument();
    expect(screen.getByTestId('blueprint-empty-shell-state')).toBeInTheDocument();
    expect(screen.getByText(/Next best section:/i)).toBeInTheDocument();
  });
});
