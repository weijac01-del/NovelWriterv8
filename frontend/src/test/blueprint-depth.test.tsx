/**
 * blueprint-depth.test.tsx
 *
 * Proves the full Blueprint depth improvements:
 * – Blueprint Sections are presented in a full-screen modal (not inline widgets)
 * – Premise & Positioning editor shows grouped spec fields (Identity, Concept, etc.)
 * – All 6 canonical child-doc editors are deeply structured
 * – Summaries render meaningful content on section cards
 * – scene_cards is gone (it was not a real Blueprint section)
 * – No regression to old document/artifact model
 */

import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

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

function makeChildDocResponse(docType: string, payload: Record<string, unknown>) {
  return {
    documents: [{
      metadata: {
        id: `${docType.toUpperCase().slice(0, 6)}-001`,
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
// Premise & Positioning — grouped fields in modal
// ---------------------------------------------------------------------------

describe('Premise & Positioning section — grouped fields', () => {
  it('section card shows spec data (title and genre) in the card summary', async () => {
    renderWithProviders(<BlueprintPage />);
    // Wait for spec detail to load (title appears once specDetailQuery resolves)
    await screen.findByText('My Novel');
    const card = screen.getByTestId('blueprint-section-card-premise_positioning');
    expect(card).toHaveTextContent('My Novel');
    expect(card).toHaveTextContent('Fantasy');
  });

  it('opening the section shows the modal with Blueprint Section label', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    expect(screen.getByTestId('blueprint-section-modal')).toBeInTheDocument();
    expect(screen.getByText('Blueprint Section')).toBeInTheDocument();
  });

  it('modal body renders blueprint-edit-form with grouped sections', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));

    const form = screen.getByTestId('blueprint-edit-form');
    expect(form).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-identity"]')).toBeInTheDocument();
  });

  it('modal renders Identity group with Title and Genre fields', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));

    const identityGroup = screen.getByTestId('book-design-group-identity');
    expect(identityGroup).toBeInTheDocument();
    expect(screen.getByLabelText('Title')).toBeInTheDocument();
    expect(screen.getByLabelText('Genre')).toBeInTheDocument();
  });

  it('modal renders all five canonical groups', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));

    const form = screen.getByTestId('blueprint-edit-form');
    expect(form.querySelector('[data-testid="book-design-group-identity"]')).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-concept"]')).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-structure"]')).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-style---voice"]')).toBeInTheDocument();
    expect(form.querySelector('[data-testid="book-design-group-core-elements"]')).toBeInTheDocument();
  });

  it('modal hydrates existing spec values (title, genre, premise)', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));

    expect((screen.getByLabelText('Title') as HTMLInputElement).value).toBe('My Novel');
    expect((screen.getByLabelText('Genre') as HTMLInputElement).value).toBe('Fantasy');
    expect((screen.getByLabelText('Premise') as HTMLTextAreaElement).value).toBe('A hero rises.');
  });
});

// ---------------------------------------------------------------------------
// Premise & Positioning — sparse spec regression
// ---------------------------------------------------------------------------

describe('Premise & Positioning — sparse spec regression', () => {
  beforeEach(async () => {
    const { getArtifactDetail } = await import('../api/client');
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: { title: 'My Novel' },
    } as never);
  });

  it('modal renders Subgenre field even when absent from spec', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    expect(screen.getByLabelText('Subgenre')).toBeInTheDocument();
  });

  it('modal renders Logline, Tone, and Central Conflict even when absent from spec', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    expect(screen.getByLabelText('Logline')).toBeInTheDocument();
    expect(screen.getByLabelText('Tone')).toBeInTheDocument();
    expect(screen.getByLabelText('Central Conflict')).toBeInTheDocument();
  });

  it('absent field can be edited and is saved into the outgoing spec payload', async () => {
    const { saveArtifact } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));
    const subgenreInput = screen.getByLabelText('Subgenre');
    await user.clear(subgenreInput);
    await user.type(subgenreInput, 'Epic Fantasy');

    await user.click(screen.getByTestId('blueprint-section-modal-save-premise_positioning'));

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

    await user.click(await screen.findByTestId('blueprint-open-section-premise_positioning'));

    await user.clear(screen.getByLabelText('Subgenre'));
    await user.type(screen.getByLabelText('Subgenre'), 'Epic Fantasy');
    await user.clear(screen.getByLabelText('Tone'));
    await user.type(screen.getByLabelText('Tone'), 'Dark and gritty');

    await user.click(screen.getByTestId('blueprint-section-modal-save-premise_positioning'));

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

// ---------------------------------------------------------------------------
// Child-doc summary previews (on section cards)
// ---------------------------------------------------------------------------

describe('Child-doc summary previews', () => {
  it('character_document shows character and relationship counts on the section card', async () => {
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
    expect(screen.getByText(/Alice/)).toBeInTheDocument();
  });

  it('chapter_outline_document shows chapter count and word count on the section card', async () => {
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

  it('market_positioning shows genre / subgenre / audience on the section card', async () => {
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

  it('story_structure shows beat model name on the section card', async () => {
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

  it('world_setting shows location and world-rule counts on the section card', async () => {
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

  it('revision_plan shows priority and constraint counts on the section card', async () => {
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
// CharacterDocumentEditor — no JSON textarea
// ---------------------------------------------------------------------------

describe('CharacterDocumentEditor — structured editor in modal', () => {
  it('modal does NOT render a JSON textarea for character_document', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('character_document', {
      characters: [],
      relationships: [],
    }) as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-cast'));

    expect(screen.queryByLabelText('Characters (JSON)')).not.toBeInTheDocument();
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
      document: {
        metadata: { id: 'CD-001', type: 'character_document', status: 'draft', version: '2', created: '', updated: '', depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '' },
        characters: [{ character_id: 'c1', name: 'Alice', role: '', wants: '', needs: '', wound: '', arc: '' }],
        relationships: [],
      },
    } as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-cast'));

    await user.click(screen.getByTestId('character-editor-add-character'));
    const nameInput = screen.getByTestId('character-editor-name-0');
    await user.clear(nameInput);
    await user.type(nameInput, 'Alice');

    await user.click(screen.getByTestId('blueprint-section-modal-save-cast'));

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
      document: {
        metadata: { id: 'CD-001', type: 'character_document', status: 'draft', version: '2', created: '', updated: '', depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '' },
        characters: [{ character_id: 'c2', name: 'Bob', role: 'Mentor', wants: '', needs: '', wound: '', arc: '' }],
        relationships: [],
      },
    } as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-cast'));
    await user.click(screen.getByTestId('character-editor-remove-0'));
    await user.click(screen.getByTestId('blueprint-section-modal-save-cast'));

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
// WorldSettingEditor — structured editor in modal
// ---------------------------------------------------------------------------

describe('WorldSettingEditor — structured editor in modal', () => {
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
    await user.click(await screen.findByTestId('blueprint-open-section-world_setting'));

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
      project_id: 'PROJ-001', document_type: 'world_setting', document: {},
    } as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-world_setting'));
    await user.click(screen.getByTestId('world-setting-add-rule'));

    const domainInput = screen.getByTestId('world-setting-rule-domain-0');
    await user.clear(domainInput);
    await user.type(domainInput, 'Magic');

    await user.click(screen.getByTestId('blueprint-section-modal-save-world_setting'));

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
    await user.click(await screen.findByTestId('blueprint-open-section-world_setting'));

    const removeBtn = await screen.findByTestId('world-setting-remove-rule-0');
    await user.click(removeBtn);
    const saveBtn = await screen.findByTestId('blueprint-section-modal-save-world_setting');
    await user.click(saveBtn);

    await waitFor(() => {
      const lastCall = vi.mocked(saveChildDocument).mock.lastCall;
      expect(lastCall).not.toBeNull();
      const body = lastCall![2] as { world_rules: unknown[] };
      expect(body.world_rules).toHaveLength(0);
    });
  });
});

// ---------------------------------------------------------------------------
// RevisionPlanEditor — structured editor in modal
// ---------------------------------------------------------------------------

describe('RevisionPlanEditor — structured editor in modal', () => {
  it('shows Add priority button', async () => {
    const { listChildDocuments } = await import('../api/client');
    const user = userEvent.setup();

    vi.mocked(listChildDocuments).mockResolvedValueOnce(makeChildDocResponse('revision_plan', {
      priorities: [],
      non_regression_constraints: [],
    }) as never);

    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-open-section-revision_plan'));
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
    await user.click(await screen.findByTestId('blueprint-open-section-revision_plan'));
    await user.click(screen.getByTestId('revision-plan-add-priority'));

    const labelInput = screen.getByTestId('revision-plan-priority-label-0');
    await user.clear(labelInput);
    await user.type(labelInput, 'Fix pacing');

    await user.click(screen.getByTestId('blueprint-section-modal-save-revision_plan'));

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
    await user.click(await screen.findByTestId('blueprint-open-section-revision_plan'));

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
    await user.click(await screen.findByTestId('blueprint-open-section-revision_plan'));

    const removeBtn = await screen.findByTestId('revision-plan-remove-priority-0');
    await user.click(removeBtn);
    const saveBtn = await screen.findByTestId('blueprint-section-modal-save-revision_plan');
    await user.click(saveBtn);

    await waitFor(() => {
      const lastCall = vi.mocked(saveChildDocument).mock.lastCall;
      expect(lastCall).not.toBeNull();
      const body = lastCall![2] as { priorities: Array<{ priority: string }> };
      expect(body.priorities).toHaveLength(1);
      expect(body.priorities[0].priority).toBe('P2');
    });
  });
});

// ---------------------------------------------------------------------------
// MarketPositioningEditor — trope bundle in modal
// ---------------------------------------------------------------------------

describe('MarketPositioningEditor — trope bundle in modal', () => {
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
    await user.click(await screen.findByTestId('blueprint-open-section-market_positioning'));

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
    await user.click(await screen.findByTestId('blueprint-open-section-market_positioning'));

    const mustTextarea = screen.getByLabelText('Must-have tropes');
    fireEvent.change(mustTextarea, { target: { value: 'Chosen One\nMagic Academy' } });

    const saveBtn = await screen.findByTestId('blueprint-section-modal-save-market_positioning');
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
// StoryStructureEditor — act summaries in modal
// ---------------------------------------------------------------------------

describe('StoryStructureEditor — act summaries in modal', () => {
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
    await user.click(await screen.findByTestId('blueprint-open-section-story_structure'));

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
    await user.click(await screen.findByTestId('blueprint-open-section-story_structure'));

    const actTextarea = screen.getByLabelText('Act summaries');
    fireEvent.change(actTextarea, { target: { value: 'Act 1: Setup\nAct 2: Conflict\nAct 3: Resolution' } });

    const saveBtn = await screen.findByTestId('blueprint-section-modal-save-story_structure');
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
// ChapterOutlineEditor — full fields in modal
// ---------------------------------------------------------------------------

describe('ChapterOutlineEditor — full fields in modal', () => {
  it('shows chapter_targets and cliffhanger_cadence in addition to count fields', async () => {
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
    await user.click(await screen.findByTestId('blueprint-open-section-chapter_outline'));

    expect(screen.getByLabelText('Chapter count')).toBeInTheDocument();
    expect(screen.getByLabelText('POV plan')).toBeInTheDocument();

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
    await user.click(await screen.findByTestId('blueprint-open-section-chapter_outline'));

    const targetsTextarea = screen.getByLabelText('Chapter targets');
    fireEvent.change(targetsTextarea, { target: { value: 'Ch1: Begin\nCh2: Middle' } });

    const cadenceInput = screen.getByLabelText('Cliffhanger cadence');
    await user.clear(cadenceInput);
    await user.type(cadenceInput, 'Every 4 chapters');

    const saveBtn = await screen.findByTestId('blueprint-section-modal-save-chapter_outline');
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
// No Writing Studio or artifact leakage
// ---------------------------------------------------------------------------

describe('Blueprint — no Writing Studio or artifact leakage', () => {
  it('Blueprint sections do NOT route to Writing Studio', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    // No links to Writing Studio
    const writingStudioLinks = screen.queryAllByRole('link', { name: /Writing Studio/i });
    expect(writingStudioLinks).toHaveLength(0);
  });

  it('Blueprint sections do NOT show artifact detail links', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    // No /artifacts/ links in the sections grid
    const artifactLinks = screen.queryAllByRole('link').filter(
      (l) => (l.getAttribute('href') ?? '').includes('/artifacts/'),
    );
    expect(artifactLinks).toHaveLength(0);
  });
});
