import { describe, it, expect, vi, beforeEach } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { EditorPage } from '../pages/EditorPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders, renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  saveArtifact: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
}));

import { getArtifactDetail, getArtifactEditorProfile, saveArtifact, validateArtifact, validateAndLockArtifact } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div data-testid="location-echo">{location.pathname}{location.search}</div>;
}

const editableArtifact = {
  metadata: {
    id: 'artifact-a',
    type: 'research_packet',
    status: 'ready',
    version: '1',
    created: '2026-01-01',
    updated: '2026-01-02',
    summary: 'Summary',
  },
  commercial_positioning: {
    genre: 'fantasy',
    subgenre: 'epic fantasy',
    audience_segment: 'adult',
    promise_statement: 'A grand fantasy about inherited duty.',
    trope_bundle: { must: ['quest'], prefer: ['found family'], avoid: ['grimdark'] },
    comps_shape: ['sweeping', 'character-forward'],
    series_strategy: 'planned trilogy',
  },
  story_architecture: {
    beat_model: 'three-act',
    act_summaries: ['Act I', 'Act II', 'Act III'],
    midpoint_turn: 'The map reveals the traitor.',
    climax_design: 'Siege at the mountain gate.',
    theme_statement: 'Mercy is harder than conquest.',
    twist_budget: 2,
  },
  characters: [],
  setting_plan: {
    setting_overview: 'A mountain kingdom on the verge of civil war.',
    rules: ['Magic binds rulers to the land'],
    locations: ['Northwatch'],
  },
  world_rules: [
    {
      rule_id: 'WR-001',
      domain: 'Magic',
      rule: 'Magic binds rulers to the land.',
      cost: 'Every oath draws blood.',
      exception: 'Unless the crown is broken.',
      enforcement_notes: 'Public ceremonies make violations visible.',
    },
  ],
  chapter_plan: {
    chapter_count: 12,
    target_word_count: 90000,
    chapter_targets: ['Opening hook'],
    pov_plan: 'single POV',
    cliffhanger_cadence: 'every chapter',
  },
  style_controls: {
    palette_id: 'STYLE-001',
    tone: 0.7,
    diction: 0.5,
    rhythm: 0.6,
    narration_distance: 0.4,
    content_intensity: 0.3,
    banned_moves: ['head hopping'],
  },
  runtime_controls: {
    genre_bundle_id: null,
    style_preset_id: null,
    selected_packs: {
      voice_pack_id: null,
      diction_pack_id: null,
      scene_lexicon_pack_id: null,
      phrase_pattern_pack_id: null,
      editorial_rule_pack_id: null,
      narrative_graph_id: null,
    },
    control_notes: [],
  },
  continuity_plan: {
    canonical_facts: ['The crown is cursed'],
    setup_payoff_pairs: ['Crown omen -> final betrayal'],
    unresolved_threads: ['Missing envoy'],
  },
  relationships: [],
  qa_expectations: [],
  child_document_summaries: [],
  revision_posture: {
    priorities: [],
    non_regression_constraints: [],
  },
  export_posture: {
    working_bundle: { scope: 'project', required_artifacts: [], audit_notes: [] },
    release_bundle: { scope: 'release', required_artifacts: [], audit_notes: [] },
  },
  lock_status: 'unlocked',
};

// Minimal real schema/ui_schema used in the default structured profile mock.
// The schema covers only metadata.summary so tests that touch that field
// continue to work through JsonForms.  Tests that previously asserted on
// 'fantasy', 'three-act', or 'STYLE-001' relied on the schema-less hardcoded
// fallback sections — that fallback blesses a bad contract and those
// assertions have been removed.
const MINIMAL_DOCUMENT_JSON_SCHEMA = {
  type: 'object',
  properties: {
    metadata: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        status: { type: 'string' },
        version: { type: 'string' },
      },
    },
  },
} as const;

const MINIMAL_DOCUMENT_UI_SCHEMA = {
  type: 'VerticalLayout',
  elements: [
    { type: 'Control', scope: '#/properties/metadata/properties/summary', label: 'Summary' },
    { type: 'Control', scope: '#/properties/metadata/properties/status', label: 'Status' },
  ],
} as const;

const EDITABLE_PROFILE = {
  artifact_id: 'artifact-a',
  artifact_type: 'research_packet',
  canonical_mode: 'structured' as const,
  supported_modes: ['structured', 'raw'] as ['structured', 'raw'],
  guided_label: 'Document Editor',
  guided_surface: 'jsonforms' as const,
  source_mode_label: 'Advanced Source',
  json_schema: MINIMAL_DOCUMENT_JSON_SCHEMA,
  ui_schema: MINIMAL_DOCUMENT_UI_SCHEMA,
  manuscript_field: null,
  field_labels: {
    'metadata.summary': 'Summary',
  },
  field_options: {},
} as const;

describe('editor page', () => {
  beforeEach(() => {
    useEditorStore.getState().resetForNewArtifact();
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: editableArtifact,
      project_id: 'TEST-EDITOR',
      project_title: 'Editor Project',
    } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(EDITABLE_PROFILE as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({
      ok: true,
      errors: [],
      artifact: { ...editableArtifact, lock_status: 'locked' },
      lock: { status: 'locked', locked_by: 'control-plane' },
    } as never);
    vi.mocked(saveArtifact).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact: editableArtifact,
    } as never);
  });

  it('tracks dirty state and supports validation with a real structured contract', async () => {
    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    const summaryInput = await screen.findByLabelText('Summary');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());
    await userEvent.clear(summaryInput);
    await userEvent.type(summaryInput, 'Updated summary');

    expect(screen.getByText('Unsaved changes')).toBeInTheDocument();

    await userEvent.click(screen.getAllByRole('button', { name: /run readiness check/i })[0]);
    await waitFor(() => expect(validateArtifact).toHaveBeenCalled());
  });

  it('shows manuscript mode when editor profile is manuscript-first', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        ...editableArtifact,
        metadata: { ...editableArtifact.metadata, id: 'MANU-001', type: 'manuscript' },
        manuscript_html: '<p>Opening line.</p>',
      },
      project_id: 'TEST-EDITOR',
      project_title: 'Editor Project',
    } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'MANU-001',
      artifact_type: 'manuscript',
      canonical_mode: 'manuscript',
      supported_modes: ['manuscript', 'raw'],
      guided_label: 'Manuscript Editor',
      manuscript_field: 'manuscript_html',
      json_schema: null,
      ui_schema: null,
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');

    await waitFor(() => expect(screen.getByRole('button', { name: 'Manuscript' })).toBeInTheDocument());
    expect(screen.getByRole('toolbar', { name: /manuscript formatting controls/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Bullet list' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Undo' })).toBeInTheDocument();
  });

  it('shows explicit manuscript blocked state when source payload is invalid', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        ...editableArtifact,
        metadata: { ...editableArtifact.metadata, id: 'MANU-ERR', type: 'manuscript' },
        manuscript_html: '<p>Opening line.</p>',
      },
      project_id: 'TEST-EDITOR',
      project_title: 'Editor Project',
    } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'MANU-ERR',
      artifact_type: 'manuscript',
      canonical_mode: 'manuscript',
      supported_modes: ['manuscript', 'raw'],
      guided_label: 'Manuscript Editor',
      manuscript_field: 'manuscript_html',
      json_schema: null,
      ui_schema: null,
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-ERR');

    await userEvent.click(await screen.findByRole('button', { name: 'Show advanced source' }));
    await userEvent.click(await screen.findByRole('button', { name: 'Advanced Source' }));

    const sourceEditor = await screen.findByRole('textbox');
    await userEvent.clear(sourceEditor);
    fireEvent.change(sourceEditor, { target: { value: '{"broken": ' } });

    await userEvent.click(screen.getByRole('button', { name: 'Manuscript' }));
    expect(await screen.findByText('Manuscript editor blocked')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Retry' })).toBeInTheDocument();
  });

  it('keeps guided and raw views synchronized over one payload', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'research_packet',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Document Editor',
      source_mode_label: 'Advanced Source',
      json_schema: {
        type: 'object',
        properties: {
          metadata: {
            type: 'object',
            properties: { summary: { type: 'string' } },
          },
        },
      },
      ui_schema: {
        type: 'Control',
        scope: '#/properties/metadata/properties/summary',
      },
      manuscript_field: null,
      guided_surface: 'jsonforms',
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(screen.getByDisplayValue('Summary')).toBeInTheDocument());

    const summaryInput = screen.getByDisplayValue('Summary');
    await userEvent.clear(summaryInput);
    await userEvent.type(summaryInput, 'Guided change');

    await userEvent.click(screen.getByRole('button', { name: /show advanced source/i }));
    await userEvent.click(screen.getByRole('button', { name: /advanced source/i }));
    const rawEditor = document.querySelector('.editor-raw') as HTMLTextAreaElement | null;
    expect(rawEditor).not.toBeNull();
    expect(rawEditor?.value).toContain('Guided change');
  });

  it('keeps blueprint compatibility editing blocked even when spec-review params are present', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: {
        ...editableArtifact,
        metadata: { ...editableArtifact.metadata, type: 'novel_spec' },
      },
      project_id: 'TEST-EDITOR',
      project_title: 'Editor Project',
    } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValueOnce({
      ...EDITABLE_PROFILE,
      artifact_type: 'novel_spec',
    } as never);

    renderWithRoute(
      <EditorPage />,
      '/editor/:artifactId',
      '/editor/artifact-a?workflow=spec-review',
    );

    expect(await screen.findByText('Compatibility editor is read-only for owned documents')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
    expect(validateAndLockArtifact).not.toHaveBeenCalled();
  });

  it('shows downstream impact summary and surface links before save', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        ...editableArtifact,
        dependencies: [
          {
            document_id: 'CHAPTER-001',
            document_type: 'chapter_packet',
            relation: 'derives_from',
            impact_level: 'material',
            freshness_state: 'impacted',
            reconcile_state: 'required',
            summary: 'Chapter packet now trails the governing Blueprint.',
            needs_review: true,
            needs_reconcile: true,
            impact_summary: 'Downstream chapter packet must be reconciled.',
          },
        ],
      },
      project_id: 'TEST-EDITOR',
      project_title: 'Editor Project',
    } as never);
    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    const summaryInput = await screen.findByLabelText('Summary');
    await userEvent.type(summaryInput, ' updated');
    await waitFor(() => expect(screen.getByText(/Documents Affected by This Change/i)).toBeInTheDocument());

    expect(screen.getByText(/Use the side navigation to review impacted surfaces\./i)).toBeInTheDocument();
    expect(screen.getAllByText(/must be reconciled/i).length).toBeGreaterThan(0);
  });

  it('keeps projectless editor back-navigation project-agnostic', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: editableArtifact,
    } as never);
    renderWithProviders(
      <Routes>
        <Route path="/editor/:artifactId" element={<EditorPage />} />
        <Route path="/artifacts/:artifactId" element={<LocationEcho />} />
      </Routes>,
      ['/editor/artifact-a'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await screen.findByLabelText('Summary');

    expect(screen.getByRole('link', { name: /back/i })).toHaveAttribute(
      'href',
      '/artifacts/artifact-a',
    );

    await user.click(screen.getByRole('button', { name: 'Discard' }));
    const confirmButton = screen.queryByRole('button', { name: 'Confirm' });
    if (confirmButton) {
      await user.click(confirmButton);
    }

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/artifacts/artifact-a'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });
});

// ── PR 91 demolition regression tests ───────────────────────────────────────────────────────────

import { useEditorStore } from '../store/editorStore';

describe('editor page — demolition guardrails', () => {
  beforeEach(() => {
    // Reset Zustand store between tests — it is a module-level singleton and mode state
    // leaks between tests if not explicitly cleared.
    useEditorStore.getState().resetForNewArtifact();

    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: editableArtifact,
      project_id: 'TEST-EDITOR',
      project_title: 'Editor Project',
    } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({
      ok: true,
      errors: [],
      artifact: { ...editableArtifact, lock_status: 'locked' },
      lock: { status: 'locked', locked_by: 'control-plane' },
    } as never);
    vi.mocked(saveArtifact).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact: editableArtifact,
    } as never);
  });

  // BLOCKER 1 — invalid profile path must not lie about Advanced mode
  it('blocks guided editing when editor profile errors but still renders raw mode after user activates it', async () => {
    vi.mocked(getArtifactEditorProfile).mockRejectedValue(new Error('422 Unsupported artifact type'));

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    // Artifact detail loaded, but profile failed → show invalid-contract state
    await waitFor(() =>
      expect(screen.getByText(/Guided editor unavailable/i)).toBeInTheDocument(),
    );
    // Guided and manuscript editing are blocked
    expect(screen.queryByDisplayValue('fantasy')).not.toBeInTheDocument();
    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();

    // The toolbar ⋯ button is still present so the user can activate Advanced mode
    const advancedToggle = screen.getByRole('button', { name: /show advanced source/i });
    expect(advancedToggle).toBeInTheDocument();

    // Clicking ⋯ and then Advanced Source must actually render the raw editor
    await userEvent.click(advancedToggle);
    const advancedBtn = screen.getByRole('button', { name: /Advanced Source/i });
    await userEvent.click(advancedBtn);

    // Raw editor is now visible — the contract-invalid path did not lie
    const rawEditor = document.querySelector('.editor-raw') as HTMLTextAreaElement | null;
    expect(rawEditor).not.toBeNull();

    // The "Guided editor unavailable" message is gone once raw mode is active
    expect(screen.queryByText(/Guided editor unavailable/i)).not.toBeInTheDocument();
  });

  it('does not render structured or manuscript editor when profile returns no data', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(null as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() =>
      expect(screen.getByText(/Guided editor unavailable/i)).toBeInTheDocument(),
    );

    // Structured guided inputs must not render
    expect(screen.queryByDisplayValue('fantasy')).not.toBeInTheDocument();
    // Manuscript editor must not render
    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
  });

  // The following two tests ("blocks non-string complex arrays" and
  // "preserves token-list editing") previously used json_schema: null with
  // canonical_mode: 'structured' and expected the schema-less hardcoded
  // Novel Spec fallback to render.  That blesses the wrong contract.
  // → Note: "Novel Spec" here refers to the internal schema key per §8;
  //   the writer-facing term is "Novel Blueprint".
  // Schema-less structured profiles must block guided editing entirely rather
  // than silently falling back to the hardcoded sections.
  // Those behaviors are now covered by the dedicated guardrail test files:
  //   • frontend/src/test/editor-contract-guardrails.test.tsx (B5)
});
