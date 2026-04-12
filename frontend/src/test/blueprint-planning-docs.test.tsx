import { describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';
import { useModeStore } from '../store/modeStore';
import type { ChildDocumentType } from '../types/api';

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
      // Two character_summary artifacts — both must be displayed
      {
        artifact_id: 'CHAR-001',
        type: 'character_summary',
        producer_step: 'planning',
        checkpoint_id: 'CP-2',
        lock_status: 'unlocked',
        revision_count: 1,
        updated_at: '2026-01-08T00:00:00Z',
      },
      {
        artifact_id: 'CHAR-002',
        type: 'character_summary',
        producer_step: 'planning',
        checkpoint_id: 'CP-3',
        lock_status: 'locked',
        revision_count: 3,
        updated_at: '2026-01-12T00:00:00Z',
      },
      {
        artifact_id: 'BEAT-001',
        type: 'beat_sheet',
        producer_step: 'planning',
        checkpoint_id: 'CP-4',
        lock_status: 'unlocked',
        revision_count: 1,
        updated_at: '2026-01-05T00:00:00Z',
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
    document: { metadata: { id: 'CD-001', type: 'character_document', status: 'draft', version: '1', created: '', updated: '', depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '' }, characters: [] },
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

describe('BlueprintPage planning documents', () => {
  it('displays all same-type artifacts without collapsing duplicates', async () => {
    renderWithProviders(<BlueprintPage />);

    // Wait for planning docs section
    const section = await screen.findByTestId('planning-docs-section');
    expect(section).toBeInTheDocument();

    // Both character_summary artifacts should have links with their artifact IDs
    const editLinks = await screen.findAllByRole('link', { name: /Edit in Writing Studio/ });
    const hrefs = editLinks.map((l) => l.getAttribute('href'));

    // Should include both CHAR-001 and CHAR-002
    expect(hrefs.some((h) => h?.includes('CHAR-001'))).toBe(true);
    expect(hrefs.some((h) => h?.includes('CHAR-002'))).toBe(true);
    // Also should include BEAT-001
    expect(hrefs.some((h) => h?.includes('BEAT-001'))).toBe(true);
  });

  it('shows short artifact ID when multiple docs of same type exist', async () => {
    renderWithProviders(<BlueprintPage />);

    // When multiple character_summary docs exist, we show abbreviated ID for disambiguation
    expect(await screen.findByText(/CHAR-001/)).toBeInTheDocument();
    expect(screen.getByText(/CHAR-002/)).toBeInTheDocument();
  });

  it('surfaces target_chapters from project seed context as Target Chapters', async () => {
    const { getArtifactDetail } = await import('../api/client');
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: { title: 'My Novel', genre: 'Fantasy', target_chapters: 24 },
    } as never);

    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText('Target Chapters')).toBeInTheDocument();
    expect(screen.getByText('24')).toBeInTheDocument();
  });

  it('shows Edit Design button when the Blueprint is editable', async () => {
    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText('Fantasy')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-edit-inline-btn')).toBeInTheDocument();
  });

  it('shows Create Document for missing planning doc types', async () => {
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('planning-docs-section');
    // "Create Document" buttons appear for all missing template types
    const createBtns = screen.getAllByRole('button', { name: 'Create Document' });
    expect(createBtns.length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Not started is expected/i).length).toBeGreaterThan(0);
  });

  it('keeps Blueprint governance and Foundation Document actions non-contradictory', async () => {
    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText(/Blueprint governs the novel design/i)).toBeInTheDocument();
    expect(
      screen.getByText(/Create Blueprint-linked working documents\. Blueprint remains authoritative/i),
    ).toBeInTheDocument();
  });

  it('directly calls saveChildDocument API when Create Document is clicked — no workflow navigation', async () => {
    const { saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('planning-docs-section');

    // Click the first "Create Document" button
    const createBtns = screen.getAllByRole('button', { name: 'Create Document' });
    await user.click(createBtns[0]);

    // Must call the API directly — NOT navigate to /new-run or show workflow UI
    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledTimes(1);
    });

    // The guided workflow fallback text must NOT appear
    expect(screen.queryByRole('button', { name: 'Start Guided Workflow' })).not.toBeInTheDocument();
  });

  it('does NOT show a workflow-expansion sub-menu when Create Document is clicked', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('planning-docs-section');

    const createBtns = screen.getAllByRole('button', { name: 'Create Document' });
    await user.click(createBtns[0]);

    // The old "Start Guided Workflow" expansion must not be present for any template
    // that has a direct child-doc API mapping
    expect(screen.queryByRole('button', { name: 'Start Guided Workflow' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Cancel' })).not.toBeInTheDocument();
  });

  it('shows Open/Edit button when child doc is returned by list API', async () => {
    // Use chapter_outline_document — the chapter_outline template has no legacy artifact
    // in this test's mock, so the child-doc card is rendered (not the artifact card).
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

    // chapter_outline template owns chapter_outline_document child docs
    const editBtn = await screen.findByTestId('blueprint-edit-child-doc-chapter_outline');
    expect(editBtn).toBeInTheDocument();
    expect(editBtn).toHaveTextContent('Open / Edit');
    expect(screen.getByTestId('blueprint-child-doc-card-chapter_outline')).toBeInTheDocument();
  });

  it('user can open, change a field, and save a child doc via saveChildDocument', async () => {
    // Use chapter_outline_document — no legacy artifact exists for chapter_outline in the mock.
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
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

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      document_type: 'chapter_outline_document',
      document: { metadata: { id: 'CO-001', type: 'chapter_outline_document', status: 'draft', version: '2', created: '', updated: '', depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '' }, chapter_count: 30, target_word_count: 90000, chapter_targets: [], pov_plan: 'Third-person limited', cliffhanger_cadence: '' },
    } as never);

    renderWithProviders(<BlueprintPage />);

    // Open the editor
    await user.click(await screen.findByTestId('blueprint-edit-child-doc-chapter_outline'));

    // Chapter count input should be pre-populated
    const chapterCountInput = screen.getByLabelText('Chapter count');
    expect(chapterCountInput).toBeInTheDocument();
    expect((chapterCountInput as HTMLInputElement).value).toBe('24');

    // POV plan input should also be pre-populated
    expect((screen.getByLabelText('POV plan') as HTMLInputElement).value).toBe('Third-person limited');

    // Edit the chapter count
    await user.clear(chapterCountInput);
    await user.type(chapterCountInput, '30');

    // Save
    await user.click(screen.getByTestId('blueprint-save-child-doc-chapter_outline'));

    // saveChildDocument must be called with the project, doc type, and updated chapter_count
    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledWith(
        'PROJ-001',
        'chapter_outline_document',
        expect.objectContaining({ chapter_count: 30, pov_plan: 'Third-person limited' }),
      );
    });
  });



  it('supports direct UI create path for all six canonical child-document types', async () => {
    const { saveChildDocument, getArtifacts } = await import('../api/client');
    const user = userEvent.setup();
    useModeStore.getState().setMode('hybrid');

    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'SPEC-001',
          type: 'novel_spec',
          producer_step: 'spec',
          checkpoint_id: 'CP-1',
          lock_status: 'unlocked',
          revision_count: 1,
          updated_at: '2026-01-10T00:00:00Z',
        },
      ],
    } as never);

    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('planning-docs-section');

    const createButtons = screen.getAllByRole('button', { name: 'Create Document' });
    expect(createButtons.length).toBeGreaterThanOrEqual(6);

    const callsBefore = vi.mocked(saveChildDocument).mock.calls.length;
    for (const button of createButtons.slice(0, 6)) {
      await user.click(button);
    }

    await waitFor(() => expect(vi.mocked(saveChildDocument).mock.calls.length).toBeGreaterThanOrEqual(callsBefore + 6));

    const createdTypes = vi.mocked(saveChildDocument).mock.calls.slice(callsBefore).map((call) => call[1]);
    expect(createdTypes).toEqual([
      'character_document',
      'story_structure',
      'chapter_outline_document',
      'world_setting',
      'market_positioning',
      'revision_plan',
    ]);
  });

  it('keeps a canonical child document primary and demotes matching legacy artifacts to secondary links', async () => {
    const { getArtifacts, listChildDocuments } = await import('../api/client');

    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'SPEC-001',
          type: 'novel_spec',
          producer_step: 'spec',
          checkpoint_id: 'CP-1',
          lock_status: 'unlocked',
          revision_count: 1,
          updated_at: '2026-01-10T00:00:00Z',
        },
        {
          artifact_id: 'CHAR-LEGACY-001',
          type: 'character_summary',
          producer_step: 'planning',
          checkpoint_id: 'CP-2',
          lock_status: 'locked',
          revision_count: 2,
          updated_at: '2026-01-09T00:00:00Z',
        },
      ],
    } as never);
    vi.mocked(listChildDocuments).mockResolvedValueOnce({
      documents: [{
        document_type: 'character_document',
        metadata: {
          id: 'CHARDOC-001',
          type: 'character_document',
          status: 'active',
          version: 'v1.0',
          created: '2026-01-10T00:00:00Z',
          updated: '2026-01-10T00:00:00Z',
          depends_on: ['SPEC-001'],
          tags: ['character-document'],
          provenance: { source: 'generated', rights: 'owned' },
          summary: 'Primary character document.',
        },
        characters: [{ character_id: 'CHAR-1', name: 'Mara', role: 'Lead', wants: '', needs: '', wound: '', arc: '' }],
        relationships: [],
      }],
      total: 1,
    } as never);

    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByTestId('blueprint-child-doc-card-character_summary')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-view-legacy-character_summary-0')).toHaveAttribute(
      'href',
      expect.stringContaining('artifact_id=CHAR-LEGACY-001'),
    );
    expect(
      screen
        .queryAllByRole('link', { name: 'Edit in Writing Studio' })
        .some((link) => (link.getAttribute('href') ?? '').includes('CHAR-LEGACY-001')),
    ).toBe(false);
  });

  it.each<{
    templateType: string;
    docType: ChildDocumentType;
    changeField: (user: ReturnType<typeof userEvent.setup>) => Promise<void>;
    reopenAssertion: () => void;
  }>([
    {
      templateType: 'character_summary',
      docType: 'character_document',
      changeField: async (user) => {
        await user.click(screen.getByTestId('character-editor-add-character'));
        await user.type(screen.getByLabelText('Character name'), 'Mara');
      },
      reopenAssertion: () => {
        expect(screen.getByLabelText('Character name')).toHaveValue('Mara');
      },
    },
    {
      templateType: 'beat_sheet',
      docType: 'story_structure',
      changeField: async (user) => {
        await user.clear(screen.getByLabelText('Theme statement'));
        await user.type(screen.getByLabelText('Theme statement'), 'Truth demands sacrifice.');
      },
      reopenAssertion: () => {
        expect(screen.getByLabelText('Theme statement')).toHaveValue('Truth demands sacrifice.');
      },
    },
    {
      templateType: 'chapter_outline',
      docType: 'chapter_outline_document',
      changeField: async (user) => {
        await user.clear(screen.getByLabelText('POV plan'));
        await user.type(screen.getByLabelText('POV plan'), 'Dual POV');
      },
      reopenAssertion: () => {
        expect(screen.getByLabelText('POV plan')).toHaveValue('Dual POV');
      },
    },
    {
      templateType: 'world_notes',
      docType: 'world_setting',
      changeField: async (user) => {
        await user.clear(screen.getByLabelText('Setting overview'));
        await user.type(screen.getByLabelText('Setting overview'), 'A floating city above a drowned coast.');
      },
      reopenAssertion: () => {
        expect(screen.getByLabelText('Setting overview')).toHaveValue('A floating city above a drowned coast.');
      },
    },
    {
      templateType: 'theme_statement',
      docType: 'market_positioning',
      changeField: async (user) => {
        await user.clear(screen.getByLabelText('Audience segment'));
        await user.type(screen.getByLabelText('Audience segment'), 'Adult crossover fantasy readers');
      },
      reopenAssertion: () => {
        expect(screen.getByLabelText('Audience segment')).toHaveValue('Adult crossover fantasy readers');
      },
    },
    {
      templateType: 'revision_plan',
      docType: 'revision_plan',
      changeField: async (user) => {
        await user.click(screen.getByTestId('revision-plan-add-priority'));
        await user.type(screen.getByLabelText('Priority 1 label'), 'Clarify midpoint reveal');
      },
      reopenAssertion: () => {
        expect(screen.getByLabelText('Priority 1 label')).toHaveValue('Clarify midpoint reveal');
      },
    },
  ])('supports create → edit → save → reopen for $docType', async ({ templateType, docType, changeField, reopenAssertion }) => {
    const { getArtifacts, listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    const childDocs = new Map<ChildDocumentType, Record<string, unknown>>();

    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'SPEC-001',
          type: 'novel_spec',
          producer_step: 'spec',
          checkpoint_id: 'CP-1',
          lock_status: 'unlocked',
          revision_count: 1,
          updated_at: '2026-01-10T00:00:00Z',
        },
      ],
    } as never);
    vi.mocked(listChildDocuments).mockImplementation(async () => ({
      documents: [...childDocs.entries()].map(([type, document]) => ({ ...document, document_type: type })),
      total: childDocs.size,
    }) as never);
    vi.mocked(saveChildDocument).mockImplementation(async (_projectId, type, body) => {
      childDocs.set(type, JSON.parse(JSON.stringify(body)) as Record<string, unknown>);
      return {
        project_id: 'PROJ-001',
        document_type: type,
        document: childDocs.get(type),
      } as never;
    });

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId(`blueprint-create-${templateType}`));
    await waitFor(() => expect(vi.mocked(saveChildDocument)).toHaveBeenCalledWith(
      'PROJ-001',
      docType,
      expect.objectContaining({ metadata: expect.objectContaining({ type: docType }) }),
    ));

    await user.click(await screen.findByTestId(`blueprint-edit-child-doc-${templateType}`));
    await changeField(user);
    await user.click(screen.getByTestId(`blueprint-save-child-doc-${templateType}`));

    await waitFor(() => {
      const saved = childDocs.get(docType);
      expect(saved).toBeTruthy();
    });
    await waitFor(() => expect(screen.getByTestId(`blueprint-edit-child-doc-${templateType}`)).toBeInTheDocument());

    await user.click(screen.getByTestId(`blueprint-edit-child-doc-${templateType}`));
    reopenAssertion();
  });

  it('scene_cards has no canonical child-doc type: shows workflow path, not Create Document', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('planning-docs-section');

    // scene_cards must NOT have a "Create Document" button (it has no canonical child-doc type)
    expect(screen.queryByTestId('blueprint-create-scene_cards')).not.toBeInTheDocument();
    // It must show the workflow path instead
    expect(screen.getByRole('button', { name: 'Create via Workflow' })).toBeInTheDocument();
  });
});
