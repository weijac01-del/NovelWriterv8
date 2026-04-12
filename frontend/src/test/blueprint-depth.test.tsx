/**
 * blueprint-depth.test.tsx
 *
 * Proves the full Blueprint depth improvements pass:
 * - Book Design is grouped into semantic sections
 * - All 6 canonical child-doc editors are deeply structured
 * - Summaries render meaningful content
 * - scene_cards remains honest (workflow-only)
 * - No regressions to existing create/open/save flows
 */
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

// ---------------------------------------------------------------------------
// Standard mocks — same patterns as blueprint-planning-docs.test.tsx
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
    artifact: { title: 'My Novel', genre: 'Fantasy', premise: 'A hero rises.', target_word_count: 90000 },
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
      relationships: [],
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
// Helpers
// ---------------------------------------------------------------------------

/** Build a child doc response with the given type and payload. */
function makeChildDocResponse(docType: string, payload: Record<string, unknown>) {
  return {
    documents: [{
      metadata: {
        id: `${docType.toUpperCase()}-001`,
        type: docType,
        status: 'draft',
        version: '1',
        created: '2026-01-01T00:00:00Z',
        updated: '2026-01-01T00:00:00Z',
        depends_on: [], tags: [],
        provenance: { source: '', rights: '' },
        summary: '',
      },
      ...payload,
    }],
    total: 1,
  };
}

// ---------------------------------------------------------------------------
// Book Design grouping
// ---------------------------------------------------------------------------

describe('Book Design — grouped sections', () => {
  it('renders Identity section for title and genre fields', async () => {
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('blueprint-spec-card');
    // Group heading appears in view mode
    const identityGroup = await screen.findByTestId('book-design-group-identity');
    expect(identityGroup).toBeInTheDocument();
    // Values from mock: title="My Novel", genre="Fantasy"
    expect(screen.getByText('My Novel')).toBeInTheDocument();
    expect(screen.getByText('Fantasy')).toBeInTheDocument();
  });

  it('renders Structure section for target_word_count', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-spec-card');
    const structureGroup = await screen.findByTestId('book-design-group-structure');
    expect(structureGroup).toBeInTheDocument();
  });

  it('renders Concept section for premise field', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-spec-card');
    const conceptGroup = await screen.findByTestId('book-design-group-concept');
    expect(conceptGroup).toBeInTheDocument();
    // premise value from mock
    expect(screen.getByText('A hero rises.')).toBeInTheDocument();
  });

  it('edit mode shows grouped sections inside blueprint-edit-form', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    // Enter edit mode
    const editBtn = await screen.findByTestId('blueprint-edit-inline-btn');
    await user.click(editBtn);

    const form = screen.getByTestId('blueprint-edit-form');
    expect(form).toBeInTheDocument();
    // At least Identity group heading visible
    expect(form.querySelector('[data-testid="book-design-group-identity"]')).toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// Child-doc summary previews
// ---------------------------------------------------------------------------

describe('Child-doc summary previews', () => {
  it('character_document shows character and relationship counts', async () => {
    const { listChildDocuments } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('character_document', {
      characters: [
        { character_id: 'c1', name: 'Alice', role: 'Protagonist', wants: '', needs: '', wound: '', arc: '' },
        { character_id: 'c2', name: 'Bob', role: 'Mentor', wants: '', needs: '', wound: '', arc: '' },
      ],
      relationships: [
        { relationship_id: 'r1', character_ids: ['c1', 'c2'], label: 'Friendship', dynamic: '', public_face: '', hidden_tension: '', constraints: [] },
      ],
    }) as never);

    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('child-doc-summary-character_document');
    expect(screen.getByText(/2 characters/)).toBeInTheDocument();
    expect(screen.getByText(/1 relationship/)).toBeInTheDocument();
    // Lead names shown
    expect(screen.getByText(/Alice/)).toBeInTheDocument();
  });

  it('chapter_outline_document shows chapter count and word count', async () => {
    const { listChildDocuments } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('chapter_outline_document', {
      chapter_count: 24,
      target_word_count: 90000,
      chapter_targets: [],
      pov_plan: 'Third-person limited',
      cliffhanger_cadence: '',
    }) as never);

    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('child-doc-summary-chapter_outline_document');
    expect(screen.getByText(/24 chapters/)).toBeInTheDocument();
    expect(screen.getByText(/90,000 words/)).toBeInTheDocument();
    expect(screen.getByText(/Third-person limited/)).toBeInTheDocument();
  });

  it('market_positioning shows genre / subgenre / audience', async () => {
    const { listChildDocuments } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('market_positioning', {
      genre: 'Fantasy',
      subgenre: 'Epic',
      audience_segment: 'Adult',
      promise_statement: '',
      trope_bundle: { must: [], prefer: [], avoid: [] },
      comps_shape: [],
      series_strategy: '',
    }) as never);

    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('child-doc-summary-market_positioning');
    expect(screen.getByText(/Fantasy \/ Epic/)).toBeInTheDocument();
    expect(screen.getByText(/Adult/)).toBeInTheDocument();
  });

  it('story_structure shows beat model name', async () => {
    const { listChildDocuments } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('story_structure', {
      beat_model: 'Save the Cat',
      framework_id: 'STC',
      framework_notes: null,
      act_summaries: ['Act 1', 'Act 2A', 'Act 2B', 'Act 3'],
      midpoint_turn: '',
      climax_design: '',
      theme_statement: '',
      twist_budget: 2,
    }) as never);

    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('child-doc-summary-story_structure');
    expect(screen.getByText(/Save the Cat/)).toBeInTheDocument();
    expect(screen.getByText(/4 acts/)).toBeInTheDocument();
  });

  it('world_setting shows location and world-rule counts', async () => {
    const { listChildDocuments } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('world_setting', {
      setting_overview: 'A vast magical kingdom.',
      locations: ['Castle', 'Dark Forest', 'Harbor City'],
      world_rules: [
        { rule_id: 'r1', domain: 'Magic', rule: 'Magic costs life force.', cost: 'Life', exception: '', enforcement_notes: '' },
      ],
      rules: [],
    }) as never);

    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('child-doc-summary-world_setting');
    expect(screen.getByText(/3 locations/)).toBeInTheDocument();
    expect(screen.getByText(/1 world rule/)).toBeInTheDocument();
  });

  it('revision_plan shows priority and constraint counts', async () => {
    const { listChildDocuments } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('revision_plan', {
      priorities: [
        { priority: 'P1', goal: 'Fix pacing', guardrail: 'No new POV' },
        { priority: 'P2', goal: 'Deepen character', guardrail: '' },
      ],
      non_regression_constraints: ['Keep chapter count', 'Keep protagonist name'],
    }) as never);

    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('child-doc-summary-revision_plan');
    expect(screen.getByText(/2 priorities/)).toBeInTheDocument();
    expect(screen.getByText(/2 constraints/)).toBeInTheDocument();
  });
});

// ---------------------------------------------------------------------------
// Character document editor — no JSON textarea
// ---------------------------------------------------------------------------

describe('CharacterDocumentEditor — structured editor', () => {
  it('does NOT render a JSON textarea for character_document', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('character_document', {
      characters: [],
      relationships: [],
    }) as never);

    renderWithProviders(<BlueprintPage />);

    // Open editor
    await user.click(await screen.findByTestId('blueprint-edit-child-doc-character_summary'));

    // Must NOT have the old JSON textarea
    expect(screen.queryByLabelText('Characters (JSON)')).not.toBeInTheDocument();
    // Must have the Add character button instead
    expect(screen.getByTestId('character-editor-add-character')).toBeInTheDocument();
  });

  it('can add a character, edit name, and save with correct payload', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('character_document', {
      characters: [],
      relationships: [],
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      document_type: 'character_document',
      document: { metadata: { id: 'CD-001', type: 'character_document', status: 'draft', version: '2', created: '', updated: '', depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '' }, characters: [{ character_id: 'c1', name: 'Alice', role: '', wants: '', needs: '', wound: '', arc: '' }], relationships: [] },
    } as never);

    renderWithProviders(<BlueprintPage />);

    // Open editor
    await user.click(await screen.findByTestId('blueprint-edit-child-doc-character_summary'));

    // Add a character
    await user.click(screen.getByTestId('character-editor-add-character'));

    // Name input appears
    const nameInput = screen.getByTestId('character-editor-name-0');
    expect(nameInput).toBeInTheDocument();

    // Type name
    await user.clear(nameInput);
    await user.type(nameInput, 'Alice');

    // Save
    await user.click(screen.getByTestId('blueprint-save-child-doc-character_summary'));

    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledWith(
        'PROJ-001',
        'character_document',
        expect.objectContaining({
          characters: expect.arrayContaining([
            expect.objectContaining({ name: 'Alice' }),
          ]),
        }),
      );
    });
  });

  it('can remove a character and save with reduced array', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('character_document', {
      characters: [
        { character_id: 'c1', name: 'Alice', role: 'Protagonist', wants: '', needs: '', wound: '', arc: '' },
        { character_id: 'c2', name: 'Bob', role: 'Mentor', wants: '', needs: '', wound: '', arc: '' },
      ],
      relationships: [],
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      document_type: 'character_document',
      document: { metadata: { id: 'CD-001', type: 'character_document', status: 'draft', version: '2', created: '', updated: '', depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '' }, characters: [{ character_id: 'c2', name: 'Bob', role: 'Mentor', wants: '', needs: '', wound: '', arc: '' }], relationships: [] },
    } as never);

    renderWithProviders(<BlueprintPage />);

    // Open editor
    await user.click(await screen.findByTestId('blueprint-edit-child-doc-character_summary'));

    // Remove first character
    await user.click(screen.getByTestId('character-editor-remove-0'));

    // Save
    await user.click(screen.getByTestId('blueprint-save-child-doc-character_summary'));

    await waitFor(() => {
      const lastCall = vi.mocked(saveChildDocument).mock.lastCall;
      expect(lastCall).not.toBeNull();
      const body = lastCall![2] as { characters: Array<{ name: string }> };
      expect(body.characters).toHaveLength(1);
      expect(body.characters[0].name).toBe('Bob');
    });
  });
});

// ---------------------------------------------------------------------------
// World setting editor
// ---------------------------------------------------------------------------

describe('WorldSettingEditor — structured editor', () => {
  it('shows setting_overview, locations, and world_rules sections', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('world_setting', {
      setting_overview: 'A vast magical kingdom.',
      locations: ['Castle'],
      world_rules: [],
      rules: [],
    }) as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-world_notes'));

    expect(screen.getByLabelText('Setting overview')).toBeInTheDocument();
    expect(screen.getByLabelText('Locations')).toBeInTheDocument();
    expect(screen.getByTestId('world-setting-add-rule')).toBeInTheDocument();
  });

  it('can add a world rule and save with world_rules array', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('world_setting', {
      setting_overview: 'A kingdom.',
      locations: [],
      world_rules: [],
      rules: [],
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      document_type: 'world_setting',
      document: {},
    } as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-world_notes'));

    // Add a rule
    await user.click(screen.getByTestId('world-setting-add-rule'));

    // Domain field appears
    const domainInput = screen.getByTestId('world-setting-rule-domain-0');
    expect(domainInput).toBeInTheDocument();

    // Type domain
    await user.clear(domainInput);
    await user.type(domainInput, 'Magic');

    // Save
    await user.click(screen.getByTestId('blueprint-save-child-doc-world_notes'));

    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledWith(
        'PROJ-001',
        'world_setting',
        expect.objectContaining({
          world_rules: expect.arrayContaining([
            expect.objectContaining({ domain: 'Magic' }),
          ]),
        }),
      );
    });
  });

  it('can remove a world rule', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('world_setting', {
      setting_overview: '',
      locations: [],
      world_rules: [
        { rule_id: 'r1', domain: 'Magic', rule: 'Costs life.', cost: 'Life', exception: '', enforcement_notes: '' },
      ],
      rules: [],
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001', document_type: 'world_setting', document: {},
    } as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-world_notes'));

    // Wait for remove button to appear after editor opens
    const removeBtn = await screen.findByTestId('world-setting-remove-rule-0');
    await user.click(removeBtn);

    // Wait for save button (findByTestId tolerates async re-renders)
    const saveBtn = await screen.findByTestId('blueprint-save-child-doc-world_notes');
    await user.click(saveBtn);

    await waitFor(() => {
      // Use lastCall to get the most recent saveChildDocument invocation
      const lastCall = vi.mocked(saveChildDocument).mock.lastCall;
      expect(lastCall).not.toBeNull();
      const body = lastCall![2] as { world_rules: unknown[] };
      expect(body.world_rules).toHaveLength(0);
    });
  });
});

// ---------------------------------------------------------------------------
// Revision plan editor
// ---------------------------------------------------------------------------

describe('RevisionPlanEditor — structured editor', () => {
  it('shows Add priority button', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('revision_plan', {
      priorities: [],
      non_regression_constraints: [],
    }) as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-revision_plan'));

    expect(screen.getByTestId('revision-plan-add-priority')).toBeInTheDocument();
  });

  it('can add a priority and save with priorities array', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('revision_plan', {
      priorities: [],
      non_regression_constraints: [],
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001', document_type: 'revision_plan', document: {},
    } as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-revision_plan'));

    // Add a priority
    await user.click(screen.getByTestId('revision-plan-add-priority'));

    // Priority label input appears
    const labelInput = screen.getByTestId('revision-plan-priority-label-0');
    await user.clear(labelInput);
    await user.type(labelInput, 'Fix pacing');

    // Save
    await user.click(screen.getByTestId('blueprint-save-child-doc-revision_plan'));

    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledWith(
        'PROJ-001',
        'revision_plan',
        expect.objectContaining({
          priorities: expect.arrayContaining([
            expect.objectContaining({ priority: 'Fix pacing' }),
          ]),
        }),
      );
    });
  });

  it('preserves Non-regression constraints aria-label', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('revision_plan', {
      priorities: [],
      non_regression_constraints: ['Keep protagonist name'],
    }) as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-revision_plan'));

    const textarea = screen.getByLabelText('Non-regression constraints');
    expect(textarea).toBeInTheDocument();
    expect((textarea as HTMLTextAreaElement).value).toContain('Keep protagonist name');
  });

  it('can remove a priority', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('revision_plan', {
      priorities: [
        { priority: 'P1', goal: 'Fix pacing', guardrail: '' },
        { priority: 'P2', goal: 'Deepen character', guardrail: '' },
      ],
      non_regression_constraints: [],
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001', document_type: 'revision_plan', document: {},
    } as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-revision_plan'));

    // Wait for remove button to appear after editor opens
    const removeBtn = await screen.findByTestId('revision-plan-remove-priority-0');
    await user.click(removeBtn);

    // Wait for save button (findByTestId tolerates async re-renders)
    const saveBtn = await screen.findByTestId('blueprint-save-child-doc-revision_plan');
    await user.click(saveBtn);

    await waitFor(() => {
      // Use lastCall to avoid cross-test mock pollution
      const lastCall = vi.mocked(saveChildDocument).mock.lastCall;
      expect(lastCall).not.toBeNull();
      const body = lastCall![2] as { priorities: Array<{ priority: string }> };
      expect(body.priorities).toHaveLength(1);
      expect(body.priorities[0].priority).toBe('P2');
    });
  });
});

// ---------------------------------------------------------------------------
// Market positioning trope bundle
// ---------------------------------------------------------------------------

describe('MarketPositioningEditor — trope bundle', () => {
  it('shows must/prefer/avoid textareas', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('market_positioning', {
      genre: 'Fantasy',
      subgenre: 'Epic',
      audience_segment: 'Adult',
      promise_statement: '',
      trope_bundle: { must: ['Chosen One'], prefer: [], avoid: [] },
      comps_shape: [],
      series_strategy: '',
    }) as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-theme_statement'));

    expect(screen.getByLabelText('Must-have tropes')).toBeInTheDocument();
    expect(screen.getByLabelText('Preferred tropes')).toBeInTheDocument();
    expect(screen.getByLabelText('Tropes to avoid')).toBeInTheDocument();

    const mustTextarea = screen.getByLabelText('Must-have tropes') as HTMLTextAreaElement;
    expect(mustTextarea.value).toContain('Chosen One');
  });

  it('saves trope_bundle correctly as nested object with arrays', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('market_positioning', {
      genre: 'Fantasy',
      subgenre: '',
      audience_segment: '',
      promise_statement: '',
      trope_bundle: { must: [], prefer: [], avoid: [] },
      comps_shape: [],
      series_strategy: '',
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001', document_type: 'market_positioning', document: {},
    } as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-theme_statement'));

    // Use fireEvent.change to set multi-line textarea values directly.
    // userEvent.type with '\n' gets eaten in React-controlled textareas that
    // re-parse the value to an array on every keystroke.
    const mustTextarea = screen.getByLabelText('Must-have tropes');
    fireEvent.change(mustTextarea, { target: { value: 'Chosen One\nMagic Academy' } });

    // Save
    const saveBtn = await screen.findByTestId('blueprint-save-child-doc-theme_statement');
    await user.click(saveBtn);

    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledWith(
        'PROJ-001',
        'market_positioning',
        expect.objectContaining({
          trope_bundle: expect.objectContaining({
            must: expect.arrayContaining(['Chosen One', 'Magic Academy']),
          }),
        }),
      );
    });
  });
});

// ---------------------------------------------------------------------------
// Story structure — act summaries
// ---------------------------------------------------------------------------

describe('StoryStructureEditor — act summaries', () => {
  it('shows act summaries textarea and framework fields', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('story_structure', {
      beat_model: 'Save the Cat',
      framework_id: 'STC',
      framework_notes: null,
      act_summaries: ['Setup', 'Confrontation', 'Resolution'],
      midpoint_turn: '',
      climax_design: '',
      theme_statement: '',
      twist_budget: 2,
    }) as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-beat_sheet'));

    expect(screen.getByLabelText('Beat model')).toBeInTheDocument();
    expect(screen.getByLabelText('Framework ID')).toBeInTheDocument();
    const actTextarea = screen.getByLabelText('Act summaries') as HTMLTextAreaElement;
    expect(actTextarea).toBeInTheDocument();
    expect(actTextarea.value).toContain('Setup');
    expect(actTextarea.value).toContain('Confrontation');
  });

  it('saves act_summaries as an array', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('story_structure', {
      beat_model: '',
      framework_id: null,
      framework_notes: null,
      act_summaries: [],
      midpoint_turn: '',
      climax_design: '',
      theme_statement: '',
      twist_budget: 0,
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001', document_type: 'story_structure', document: {},
    } as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-beat_sheet'));

    const actTextarea = screen.getByLabelText('Act summaries');
    // Use fireEvent.change to set multi-line value directly (userEvent.type eats '\n'
    // in React-controlled textareas that re-parse on every keystroke).
    fireEvent.change(actTextarea, { target: { value: 'Act 1: Setup\nAct 2: Conflict\nAct 3: Resolution' } });

    const saveBtn = await screen.findByTestId('blueprint-save-child-doc-beat_sheet');
    await user.click(saveBtn);

    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledWith(
        'PROJ-001',
        'story_structure',
        expect.objectContaining({
          act_summaries: expect.arrayContaining(['Act 1: Setup', 'Act 2: Conflict', 'Act 3: Resolution']),
        }),
      );
    });
  });
});

// ---------------------------------------------------------------------------
// Chapter outline — additional fields
// ---------------------------------------------------------------------------

describe('ChapterOutlineEditor — full fields', () => {
  it('shows chapter_targets and cliffhanger_cadence in addition to existing fields', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('chapter_outline_document', {
      chapter_count: 24,
      target_word_count: 90000,
      chapter_targets: ['Ch1: Ordinary world', 'Ch2: Call to action'],
      pov_plan: 'Third-person limited',
      cliffhanger_cadence: 'Every 3 chapters',
    }) as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-chapter_outline'));

    // Existing fields preserved
    expect(screen.getByLabelText('Chapter count')).toBeInTheDocument();
    expect(screen.getByLabelText('POV plan')).toBeInTheDocument();

    // New fields
    const targetsTextarea = screen.getByLabelText('Chapter targets') as HTMLTextAreaElement;
    expect(targetsTextarea).toBeInTheDocument();
    expect(targetsTextarea.value).toContain('Ch1: Ordinary world');

    const cadenceInput = screen.getByLabelText('Cliffhanger cadence') as HTMLInputElement;
    expect(cadenceInput).toBeInTheDocument();
    expect(cadenceInput.value).toBe('Every 3 chapters');
  });

  it('saves chapter_targets and cliffhanger_cadence', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('chapter_outline_document', {
      chapter_count: 10,
      target_word_count: 60000,
      chapter_targets: [],
      pov_plan: '',
      cliffhanger_cadence: '',
    }) as never);

    vi.mocked(saveChildDocument).mockResolvedValueOnce({
      project_id: 'PROJ-001', document_type: 'chapter_outline_document', document: {},
    } as never);

    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-edit-child-doc-chapter_outline'));

    const targetsTextarea = screen.getByLabelText('Chapter targets');
    // Use fireEvent.change for multi-line textarea to avoid newline-eating issue.
    fireEvent.change(targetsTextarea, { target: { value: 'Ch1: Begin\nCh2: Middle' } });

    const cadenceInput = screen.getByLabelText('Cliffhanger cadence');
    await user.clear(cadenceInput);
    await user.type(cadenceInput, 'Every 4 chapters');

    const saveBtn = await screen.findByTestId('blueprint-save-child-doc-chapter_outline');
    await user.click(saveBtn);

    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledWith(
        'PROJ-001',
        'chapter_outline_document',
        expect.objectContaining({
          chapter_targets: expect.arrayContaining(['Ch1: Begin', 'Ch2: Middle']),
          cliffhanger_cadence: 'Every 4 chapters',
        }),
      );
    });
  });
});

// ---------------------------------------------------------------------------
// Sparse spec regression — BOOK_DESIGN_FIELDS registry
// ---------------------------------------------------------------------------

describe('Book Design — sparse spec regression', () => {
  /**
   * Re-mock getArtifactDetail with a minimal payload (only `title`) before each test.
   * This proves that fields absent from the artifact still render in edit mode
   * and can be authored and saved, because the edit form is built from the
   * canonical BOOK_DESIGN_FIELDS registry rather than from extracted artifact fields.
   */
  beforeEach(async () => {
    const { getArtifactDetail } = await import('../api/client');
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: { title: 'My Novel' },
    } as never);
  });

  it('shows Edit Design button even when spec payload is sparse', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-spec-card');
    // Button must appear regardless of how many design fields are populated
    const editBtn = await screen.findByTestId('blueprint-edit-inline-btn');
    expect(editBtn).toBeInTheDocument();
  });

  it('edit mode renders Subgenre field from registry even though absent in spec', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    const editBtn = await screen.findByTestId('blueprint-edit-inline-btn');
    await user.click(editBtn);
    // Subgenre is a registry field not present in the sparse mock artifact
    expect(screen.getByLabelText('Subgenre')).toBeInTheDocument();
  });

  it('edit mode renders Logline, Tone, and Central Conflict even though absent in spec', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    const editBtn = await screen.findByTestId('blueprint-edit-inline-btn');
    await user.click(editBtn);
    expect(screen.getByLabelText('Logline')).toBeInTheDocument();
    expect(screen.getByLabelText('Tone')).toBeInTheDocument();
    expect(screen.getByLabelText('Central Conflict')).toBeInTheDocument();
  });

  it('edit mode renders all five canonical groups from registry', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    const editBtn = await screen.findByTestId('blueprint-edit-inline-btn');
    await user.click(editBtn);
    const form = screen.getByTestId('blueprint-edit-form');
    // All canonical groups must appear in the edit form even for a sparse spec
    expect(form.querySelector('[data-testid="book-design-group-identity"]')).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-concept"]')).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-structure"]')).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-style---voice"]')).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-core-elements"]')).toBeInTheDocument();
  });

  it('absent field can be edited and is saved into outgoing spec payload', async () => {
    const { saveArtifact } = await import('../api/client');
    const user = userEvent.setup();

    renderWithProviders(<BlueprintPage />);
    const editBtn = await screen.findByTestId('blueprint-edit-inline-btn');
    await user.click(editBtn);

    // Subgenre was absent from the artifact but appears as an empty input
    const subgenreInput = screen.getByLabelText('Subgenre');
    await user.clear(subgenreInput);
    await user.type(subgenreInput, 'Epic Fantasy');

    await user.click(screen.getByRole('button', { name: 'Save Changes' }));

    await waitFor(() => {
      expect(vi.mocked(saveArtifact)).toHaveBeenCalledWith(
        'SPEC-001',
        expect.objectContaining({
          payload: expect.objectContaining({ subgenre: 'Epic Fantasy' }),
        }),
      );
    });
  });

  it('multiple absent fields can be filled and are all saved', async () => {
    const { saveArtifact } = await import('../api/client');
    const user = userEvent.setup();

    renderWithProviders(<BlueprintPage />);
    const editBtn = await screen.findByTestId('blueprint-edit-inline-btn');
    await user.click(editBtn);

    await user.clear(screen.getByLabelText('Subgenre'));
    await user.type(screen.getByLabelText('Subgenre'), 'Epic Fantasy');

    await user.clear(screen.getByLabelText('Tone'));
    await user.type(screen.getByLabelText('Tone'), 'Dark and gritty');

    await user.click(screen.getByRole('button', { name: 'Save Changes' }));

    await waitFor(() => {
      expect(vi.mocked(saveArtifact)).toHaveBeenCalledWith(
        'SPEC-001',
        expect.objectContaining({
          payload: expect.objectContaining({
            subgenre: 'Epic Fantasy',
            tone: 'Dark and gritty',
          }),
        }),
      );
    });
  });
});

describe('Book Design — alias compatibility', () => {
  it('hydrates alias-backed top-level spec fields into canonical Book Design inputs', async () => {
    const { getArtifactDetail } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: {
        title: 'Alias Novel',
        target_audience: 'Adult suspense readers',
        pov: 'Third person limited',
        chapter_count: '18',
        word_count: '85000',
        theme: 'Trust under pressure',
        conflict: 'A whistleblower must expose the state archive conspiracy.',
      },
    } as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-edit-inline-btn'));

    expect(screen.getByLabelText('Audience')).toHaveValue('Adult suspense readers');
    expect(screen.getByLabelText('Point of View')).toHaveValue('Third person limited');
    expect(screen.getByLabelText('Target Chapters')).toHaveValue(18);
    expect(screen.getByLabelText('Target Word Count')).toHaveValue(85000);
    expect(screen.getByLabelText('Themes')).toHaveValue('Trust under pressure');
    expect(screen.getByLabelText('Central Conflict')).toHaveValue('A whistleblower must expose the state archive conspiracy.');
  });

  it('hydrates alias-backed nested spec fields into canonical Book Design inputs', async () => {
    const { getArtifactDetail } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: {
        title: 'Nested Alias Novel',
        blueprint: {
          target_audience: 'Epic fantasy readers',
          pov: 'First person',
          num_chapters: '22',
          word_count_target: '110000',
          theme: 'Mercy versus justice',
          conflict: 'A fallen heir must reclaim the throne without becoming a tyrant.',
        },
      },
    } as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-edit-inline-btn'));

    expect(screen.getByLabelText('Audience')).toHaveValue('Epic fantasy readers');
    expect(screen.getByLabelText('Point of View')).toHaveValue('First person');
    expect(screen.getByLabelText('Target Chapters')).toHaveValue(22);
    expect(screen.getByLabelText('Target Word Count')).toHaveValue(110000);
    expect(screen.getByLabelText('Themes')).toHaveValue('Mercy versus justice');
    expect(screen.getByLabelText('Central Conflict')).toHaveValue('A fallen heir must reclaim the throne without becoming a tyrant.');
  });

  it('updates an alias-backed field in place instead of creating a canonical duplicate', async () => {
    const { getArtifactDetail, saveArtifact } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: {
        title: 'Alias Novel',
        target_audience: 'Adult suspense readers',
      },
    } as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-edit-inline-btn'));

    const audienceInput = screen.getByLabelText('Audience');
    await user.clear(audienceInput);
    await user.type(audienceInput, 'Young adult thriller readers');
    await user.click(screen.getByRole('button', { name: 'Save Changes' }));

    await waitFor(() => expect(vi.mocked(saveArtifact)).toHaveBeenCalled());

    const savePayload = vi.mocked(saveArtifact).mock.calls.at(-1)?.[1].payload as Record<string, unknown>;
    expect(savePayload.target_audience).toBe('Young adult thriller readers');
    expect(savePayload).not.toHaveProperty('audience');
  });

  it('saves newly authored fields under canonical keys when no prior representation exists', async () => {
    const { getArtifactDetail, saveArtifact } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: {
        title: 'Canonical Novel',
      },
    } as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-edit-inline-btn'));

    const themesInput = screen.getByLabelText('Themes');
    await user.clear(themesInput);
    await user.type(themesInput, 'Chosen family');
    await user.click(screen.getByRole('button', { name: 'Save Changes' }));

    await waitFor(() => expect(vi.mocked(saveArtifact)).toHaveBeenCalled());

    const savePayload = vi.mocked(saveArtifact).mock.calls.at(-1)?.[1].payload as Record<string, unknown>;
    expect(savePayload.themes).toBe('Chosen family');
    expect(savePayload).not.toHaveProperty('theme');
  });
});

// ---------------------------------------------------------------------------
// scene_cards honesty regression
// ---------------------------------------------------------------------------

describe('scene_cards — remains honest (workflow-only)', () => {
  it('scene_cards does NOT show Create Document — only workflow path', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('planning-docs-section');

    // scene_cards must NOT have a Create Document button
    expect(screen.queryByTestId('blueprint-create-scene_cards')).not.toBeInTheDocument();
    // Workflow path is shown instead
    expect(screen.getByRole('button', { name: 'Create via Workflow' })).toBeInTheDocument();
  });
});
