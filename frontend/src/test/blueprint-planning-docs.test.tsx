/**
 * blueprint-planning-docs.test.tsx
 *
 * Proves the Blueprint Sections UX contract:
 *
 * 1. "Blueprint Sections" is the user-facing concept — not "Foundation Documents".
 * 2. Section cards show truthful state (Not started / In progress).
 * 3. Clicking Create Section / Edit Section opens the full-screen modal.
 * 4. Saving from the modal calls the appropriate API (saveArtifact or saveChildDocument).
 * 5. No "Edit in Writing Studio", "View Details", "Continue in Guided Workflow",
 *    or "Create Document" language appears in Blueprint.
 * 6. Blueprint does not route users to Writing Studio for section editing.
 */

import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';
import { useModeStore } from '../store/modeStore';

// ---------------------------------------------------------------------------
// Standard mocks
// ---------------------------------------------------------------------------

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [
      {
        artifact_id: 'SPEC-001',
        type: 'novel_spec',
        producer_step: 'spec',
        checkpoint_id: 'CP-1',
        lock_status: 'unlocked',
        revision_count: 2,
        updated_at: '2026-01-10T00:00:00Z',
      },
    ],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: { title: 'My Novel', genre: 'Fantasy' },
  }),
  saveArtifact: vi.fn().mockResolvedValue({
    artifact_id: 'SPEC-001',
    artifact: { title: 'My Novel', genre: 'Fantasy' },
  }),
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
    currentProjectTitle: 'Test Novel',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
    setCurrentProject: vi.fn(),
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: { spec_locked: false, draft_ready: false, draft_blockers: [] },
    isExportReady: false,
    actions: {},
    isSpecLocked: false,
    blueprintPersistence: undefined,
  }),
}));

// ---------------------------------------------------------------------------
// Terminology tests
// ---------------------------------------------------------------------------

describe('Blueprint Sections — terminology', () => {
  it('uses "Blueprint Sections" as the user-facing section group label', async () => {
    renderWithProviders(<BlueprintPage />);
    expect(await screen.findByText('Blueprint Sections')).toBeInTheDocument();
  });

  it('does NOT use "Foundation Documents" anywhere in the Blueprint UI', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    expect(screen.queryByText(/Foundation Documents/i)).not.toBeInTheDocument();
  });

  it('does NOT show "Create Document" anywhere in the Blueprint UI', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    expect(screen.queryByRole('button', { name: /Create Document/i })).not.toBeInTheDocument();
  });

  it('does NOT show "Edit in Writing Studio" anywhere in the Blueprint UI', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    expect(screen.queryByRole('link', { name: /Edit in Writing Studio/i })).not.toBeInTheDocument();
  });

  it('does NOT show "View Details" anywhere in the Blueprint UI', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    expect(screen.queryByRole('link', { name: /View Details/i })).not.toBeInTheDocument();
  });

  it('does NOT show "Continue in Guided Workflow" as a Blueprint section action', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    // This phrase must not appear as a primary section action
    const btns = screen.queryAllByRole('button', { name: /Continue in Guided Workflow/i });
    expect(btns).toHaveLength(0);
  });

  it('does NOT show "View legacy artifact" in the Blueprint sections UI', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    expect(screen.queryByText(/View legacy artifact/i)).not.toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// Blueprint Sections grid
// ---------------------------------------------------------------------------

describe('Blueprint Sections grid', () => {
  it('renders the blueprint-sections container', async () => {
    renderWithProviders(<BlueprintPage />);
    expect(await screen.findByTestId('blueprint-sections')).toBeInTheDocument();
  });

  it('renders all seven canonical Blueprint sections', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    expect(screen.getByTestId('blueprint-section-card-premise_positioning')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-section-card-story_structure')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-section-card-cast')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-section-card-world_setting')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-section-card-chapter_outline')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-section-card-market_positioning')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-section-card-revision_plan')).toBeInTheDocument();
  });

  it('does NOT render scene_cards as a Blueprint section (it has no child-doc type)', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    expect(screen.queryByTestId('blueprint-section-card-scene_cards')).not.toBeInTheDocument();
  });

  it('shows "Not started" badge for sections with no data', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    // At minimum, all child-doc sections with no child doc should say "Not started"
    const notStartedBadges = screen.getAllByText('Not started');
    expect(notStartedBadges.length).toBeGreaterThan(0);
  });

  it('shows "In progress" badge for Premise & Positioning when spec has data', async () => {
    // Default mock returns title + genre — so Premise & Positioning = In progress
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    expect(await screen.findByText('In progress')).toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// Section actions — Create Section and Edit Section
// ---------------------------------------------------------------------------

describe('Blueprint Sections — action labels', () => {
  it('shows "Create Section" for sections with no data', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    const createBtns = screen.getAllByRole('button', { name: 'Create Section' });
    expect(createBtns.length).toBeGreaterThan(0);
  });

  it('shows "Edit Section" for Premise & Positioning (which already has spec data)', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    // Premise & Positioning has data (mock returns title+genre) → "Edit Section"
    expect(await screen.findByTestId('blueprint-open-section-premise_positioning')).toBeInTheDocument();
  });

  it('Premise & Positioning section shows spec field data (title and genre)', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-section-card-premise_positioning');
    expect(await screen.findByText('My Novel')).toBeInTheDocument();
    expect(screen.getByText('Fantasy')).toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// Modal opens on section action
// ---------------------------------------------------------------------------

describe('Blueprint Sections — modal opens on action', () => {
  it('clicking "Edit Section" on Premise & Positioning opens the full-screen modal', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    const modal = screen.getByTestId('blueprint-section-modal');
    expect(modal).toBeInTheDocument();
    // Modal labels itself as a Blueprint Section
    expect(screen.getByText('Blueprint Section')).toBeInTheDocument();
    // Modal aria-label identifies the section
    expect(modal).toHaveAttribute('aria-label', expect.stringContaining('Premise & Positioning'));
  });

  it('clicking "Create Section" on a child-doc section opens the full-screen modal', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-create-section-cast'));
    const modal = screen.getByTestId('blueprint-section-modal');
    expect(modal).toBeInTheDocument();
    // Modal header identifies the section
    expect(modal).toHaveAttribute('aria-label', expect.stringContaining('Cast'));
  });

  it('modal is NOT visible before any section action is clicked', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');
    expect(screen.queryByTestId('blueprint-section-modal')).not.toBeInTheDocument();
  });

  it('clicking Cancel in the modal closes it', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-create-section-cast'));
    expect(screen.getByTestId('blueprint-section-modal')).toBeInTheDocument();

    await user.click(screen.getByTestId('blueprint-section-modal-cancel'));
    expect(screen.queryByTestId('blueprint-section-modal')).not.toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// Modal saves through the correct API
// ---------------------------------------------------------------------------

describe('Blueprint Sections — modal saves', () => {
  beforeEach(() => { vi.clearAllMocks(); });

  it('saving a child-doc section calls saveChildDocument (not navigate)', async () => {
    const { saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-create-section-cast'));
    await user.click(screen.getByTestId('blueprint-section-modal-save-cast'));

    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledTimes(1);
    });
    // No workflow navigation
    expect(screen.queryByRole('button', { name: /Start Guided Workflow/i })).not.toBeInTheDocument();
  });

  it('saving the spec-fields section calls saveArtifact (not saveChildDocument)', async () => {
    const { saveArtifact, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    await user.click(screen.getByTestId('blueprint-section-modal-save-premise_positioning'));

    await waitFor(() => {
      expect(vi.mocked(saveArtifact)).toHaveBeenCalledTimes(1);
    });
    expect(vi.mocked(saveChildDocument)).not.toHaveBeenCalled();
  });

  it('supports create via modal for all six canonical child-doc sections', async () => {
    const { saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    useModeStore.getState().setMode('hybrid');

    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    const sectionKeys = [
      'cast',
      'story_structure',
      'chapter_outline',
      'world_setting',
      'market_positioning',
      'revision_plan',
    ];

    let savedCount = 0;
    for (const key of sectionKeys) {
      await user.click(await screen.findByTestId(`blueprint-create-section-${key}`));
      await user.click(screen.getByTestId(`blueprint-section-modal-save-${key}`));
      savedCount++;
      await waitFor(() =>
        expect(vi.mocked(saveChildDocument).mock.calls.length).toBeGreaterThanOrEqual(savedCount),
      );
    }

    const createdTypes = vi.mocked(saveChildDocument).mock.calls.map((call) => call[1]);
    expect(createdTypes).toContain('character_document');
    expect(createdTypes).toContain('story_structure');
    expect(createdTypes).toContain('chapter_outline_document');
    expect(createdTypes).toContain('world_setting');
    expect(createdTypes).toContain('market_positioning');
    expect(createdTypes).toContain('revision_plan');
  });
});

// ---------------------------------------------------------------------------
// Section state when child doc exists
// ---------------------------------------------------------------------------

describe('Blueprint Sections — In progress state when child doc exists', () => {
  it('shows "Edit Section" (not "Create Section") when chapter_outline child doc exists', async () => {
    const { listChildDocuments } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce({
      documents: [{
        metadata: {
          id: 'CO-001', type: 'chapter_outline_document', status: 'draft', version: '1',
          created: '2026-01-01T00:00:00Z', updated: '2026-01-01T00:00:00Z',
          depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '',
        },
        chapter_count: 24,
        target_word_count: 90000,
        chapter_targets: [],
        pov_plan: 'Third-person limited',
        cliffhanger_cadence: '',
      }],
      total: 1,
    } as never);

    renderWithProviders(<BlueprintPage />);

    // Should show "Edit Section" (not "Create Section") when child doc exists
    const editBtn = await screen.findByTestId('blueprint-open-section-chapter_outline');
    expect(editBtn).toHaveTextContent('Edit Section');
    expect(screen.queryByTestId('blueprint-create-section-chapter_outline')).not.toBeInTheDocument();
  });

  it('clicking "Edit Section" on existing child doc section opens modal with editor', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce({
      documents: [{
        metadata: {
          id: 'CO-001', type: 'chapter_outline_document', status: 'draft', version: '1',
          created: '2026-01-01T00:00:00Z', updated: '2026-01-01T00:00:00Z',
          depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '',
        },
        chapter_count: 24,
        target_word_count: 90000,
        chapter_targets: [],
        pov_plan: 'Third-person limited',
        cliffhanger_cadence: '',
      }],
      total: 1,
    } as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-chapter_outline'));

    // Modal is open
    expect(screen.getByTestId('blueprint-section-modal')).toBeInTheDocument();
    // Editor shows the chapter count field (NOT an inline card expansion)
    expect(screen.getByLabelText('Chapter count')).toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// "Generate Blueprint first" when no spec artifact
// ---------------------------------------------------------------------------

describe('Blueprint Sections — Generate Blueprint first gate', () => {
  it('shows "Generate Blueprint first" link for child-doc sections when no spec artifact exists', async () => {
    const { getArtifacts } = await import('../api/client');
    vi.mocked(getArtifacts).mockResolvedValueOnce({ artifacts: [] } as never);

    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    const links = screen.getAllByRole('link', { name: /Generate Blueprint first/i });
    expect(links.length).toBeGreaterThan(0);
    expect(screen.queryByRole('button', { name: /Create Section/i })).not.toBeInTheDocument();
  });
});
