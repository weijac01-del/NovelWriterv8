import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { EditorPage } from '../pages/EditorPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders, renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  getRuntimeControlCatalog: vi.fn(),
  saveArtifact: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
}));

import { getArtifactDetail, getArtifactEditorProfile, getRuntimeControlCatalog, saveArtifact, validateArtifact, validateAndLockArtifact } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div data-testid="location-echo">{location.pathname}{location.search}</div>;
}

const novelSpecArtifact = {
  metadata: {
    id: 'artifact-a',
    type: 'novel_spec',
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
  continuity_plan: {
    canonical_facts: ['The crown is cursed'],
    setup_payoff_pairs: ['Crown omen -> final betrayal'],
    unresolved_threads: ['Missing envoy'],
  },
  lock_status: 'unlocked',
};

// Minimal real schema/ui_schema used in the default structured profile mock.
// The schema covers only metadata.summary so tests that touch that field
// continue to work through JsonForms.  Tests that previously asserted on
// 'fantasy', 'three-act', or 'STYLE-001' relied on the schema-less hardcoded
// fallback sections — that fallback blesses a bad contract and those
// assertions have been removed.
const MINIMAL_NOVEL_SPEC_JSON_SCHEMA = {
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

const MINIMAL_NOVEL_SPEC_UI_SCHEMA = {
  type: 'VerticalLayout',
  elements: [
    { type: 'Control', scope: '#/properties/metadata/properties/summary', label: 'Summary' },
    { type: 'Control', scope: '#/properties/metadata/properties/status', label: 'Status' },
  ],
} as const;

describe('editor page', () => {
  beforeEach(() => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: novelSpecArtifact,
    } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(getRuntimeControlCatalog).mockResolvedValue({
      controls: [{ control_path: 'runtime_controls.style_preset_id', label: 'Suspense Clipped', selected_id: 'STYLE-001', group: 'Style', summary: 'Taut and sharp' }],
      framework_registry: [{ id: 'save-the-cat', label: 'Save the Cat', summary: 'Commercial beats' }],
    } as never);
    // Use a real structured contract so tests do not bless schema-less fallback.
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Novel Spec Guided Editor',
      json_schema: MINIMAL_NOVEL_SPEC_JSON_SCHEMA,
      ui_schema: MINIMAL_NOVEL_SPEC_UI_SCHEMA,
      manuscript_field: null,
    } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({
      ok: true,
      errors: [],
      artifact: { ...novelSpecArtifact, lock_status: 'locked' },
      lock: { status: 'locked', locked_by: 'control-plane' },
    } as never);
    vi.mocked(saveArtifact).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact: novelSpecArtifact,
    } as never);
  });

  it('tracks dirty state and supports validation with a real structured contract', async () => {
    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());
    // With a real json_schema + ui_schema the editor renders through the JsonForms
    // contract path, not the schema-less hardcoded fallback.  Only fields declared
    // in the ui_schema are visible — field values from undeclared sections such as
    // commercial_positioning.genre must NOT appear via the guided editor.
    expect(screen.queryByDisplayValue('fantasy')).not.toBeInTheDocument();
    expect(screen.queryByDisplayValue('three-act')).not.toBeInTheDocument();
    expect(screen.queryByDisplayValue('STYLE-001')).not.toBeInTheDocument();

    // The Summary field is declared in ui_schema and should be rendered and editable.
    const summaryInput = screen.getByDisplayValue('Summary');
    await userEvent.clear(summaryInput);
    await userEvent.type(summaryInput, 'Updated summary');

    expect(screen.getByText('Unsaved changes')).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: /run readiness check/i }));
    await waitFor(() => expect(validateArtifact).toHaveBeenCalled());
  });

  it('shows manuscript mode when editor profile is manuscript-first', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        ...novelSpecArtifact,
        metadata: { ...novelSpecArtifact.metadata, id: 'MANU-001', type: 'manuscript' },
        manuscript_html: '<p>Opening line.</p>',
      },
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
    expect(screen.getByRole('button', { name: 'Ordered list' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Undo' })).toBeInTheDocument();
  });

  it('keeps guided and raw views synchronized over one payload', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Novel Spec Guided Editor',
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
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(screen.getByDisplayValue('Summary')).toBeInTheDocument());

    const summaryInput = screen.getByDisplayValue('Summary');
    await userEvent.clear(summaryInput);
    await userEvent.type(summaryInput, 'Guided change');

    // Raw mode is hidden behind the compact "⋯" advanced toggle button
    await userEvent.click(screen.getByRole('button', { name: /show advanced source editor/i }));
    await userEvent.click(screen.getByRole('button', { name: /source \(advanced\)/i }));
    const rawEditor = document.querySelector('.editor-raw') as HTMLTextAreaElement | null;
    expect(rawEditor).not.toBeNull();
    expect(rawEditor?.value).toContain('Guided change');
  });

  it('exposes a spec review validate-and-lock gate', async () => {
    renderWithRoute(
      <EditorPage />,
      '/editor/:artifactId',
      '/editor/artifact-a?workflow=spec-review',
    );

    await waitFor(() => expect(screen.getByText('Blueprint checkpoint')).toBeInTheDocument());

    await userEvent.click(screen.getByRole('button', { name: /lock blueprint/i }));
    await userEvent.click(screen.getByRole('button', { name: /^confirm$/i }));
    await waitFor(() => expect(validateAndLockArtifact).toHaveBeenCalledWith('artifact-a'));
  });

  it('shows downstream impact summary and surface links before save', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        ...novelSpecArtifact,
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
    } as never);
    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(screen.getByDisplayValue('Summary')).toBeInTheDocument());
    await userEvent.type(screen.getByDisplayValue('Summary'), ' updated');
    await waitFor(() => expect(screen.getByText(/Downstream impact to review before saving or locking/i)).toBeInTheDocument());

    expect(screen.getByRole('link', { name: 'Workflow History' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Writing Studio' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Progress & Quality' })).toBeInTheDocument();
    expect(screen.getAllByText(/must be reconciled/i).length).toBeGreaterThan(0);
  });

  it('renders the writer-facing Blueprint editor when the profile declares blueprint guided surface', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Blueprint Editor',
      guided_surface: 'blueprint',
      writer_sections: ['premise_positioning', 'story_structure', 'cast', 'world_continuity', 'chapter_outline', 'story_controls', 'readiness'],
      json_schema: MINIMAL_NOVEL_SPEC_JSON_SCHEMA,
      ui_schema: MINIMAL_NOVEL_SPEC_UI_SCHEMA,
      manuscript_field: null,
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByTestId('blueprint-guided-editor')).toBeInTheDocument());
    expect(screen.getByRole('heading', { name: 'Premise & Positioning' })).toBeInTheDocument();
    expect(screen.getByDisplayValue('fantasy')).toBeInTheDocument();
    expect(screen.getByText(/Current style direction/i)).toBeInTheDocument();
    expect(screen.getByText(/Current next action/i)).toBeInTheDocument();
    expect(screen.queryByText(/Schema Authority/i)).not.toBeInTheDocument();
  });

  it('turns readiness issues into jump links for the Blueprint editor', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Blueprint Editor',
      guided_surface: 'blueprint',
      writer_sections: ['premise_positioning', 'story_structure', 'cast', 'world_continuity', 'chapter_outline', 'story_controls', 'readiness'],
      json_schema: MINIMAL_NOVEL_SPEC_JSON_SCHEMA,
      ui_schema: MINIMAL_NOVEL_SPEC_UI_SCHEMA,
      manuscript_field: null,
    } as never);
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        ...novelSpecArtifact,
        commercial_positioning: {
          ...novelSpecArtifact.commercial_positioning,
          genre: '',
        },
      },
    } as never);
    vi.mocked(validateArtifact).mockResolvedValue({
      ok: false,
      errors: [{ field: 'commercial_positioning.genre', type: 'required', message: 'Genre is required.' }],
    } as never);
    Element.prototype.scrollIntoView = vi.fn();

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByTestId('blueprint-guided-editor')).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: /run readiness check/i }));
    const issueLink = await waitFor(() => {
      const link = document.querySelector('.blueprint-guided-issue-link') as HTMLButtonElement | null;
      expect(link).not.toBeNull();
      return link!;
    });
    await userEvent.click(issueLink);

    const genreField = document.getElementById('blueprint-field-commercial-positioning-genre');
    expect(genreField).toHaveClass('blueprint-guided-focus-target');
  });

  it('keeps projectless editor back-navigation project-agnostic', async () => {
    const user = userEvent.setup();
    renderWithProviders(
      <Routes>
        <Route path="/editor/:artifactId" element={<EditorPage />} />
        <Route path="/artifacts/:artifactId" element={<LocationEcho />} />
      </Routes>,
      ['/editor/artifact-a'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());

    expect(screen.getByRole('link', { name: /back/i })).toHaveAttribute(
      'href',
      '/artifacts/artifact-a',
    );

    await user.click(screen.getByRole('button', { name: 'Discard' }));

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
      artifact: novelSpecArtifact,
    } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({
      ok: true,
      errors: [],
      artifact: { ...novelSpecArtifact, lock_status: 'locked' },
      lock: { status: 'locked', locked_by: 'control-plane' },
    } as never);
    vi.mocked(saveArtifact).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact: novelSpecArtifact,
    } as never);
  });

  // BLOCKER 1 — invalid profile path must not lie about Advanced mode
  it('blocks guided editing when editor profile errors but still renders raw mode after user activates it', async () => {
    vi.mocked(getArtifactEditorProfile).mockRejectedValue(new Error('422 Unsupported artifact type'));

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    // Artifact detail loaded, but profile failed → show invalid-contract state
    await waitFor(() =>
      expect(screen.getByText(/Editor contract invalid/i)).toBeInTheDocument(),
    );
    // Guided and manuscript editing are blocked
    expect(screen.queryByDisplayValue('fantasy')).not.toBeInTheDocument();
    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();

    // The toolbar ⋯ button is still present so the user can activate Advanced mode
    const advancedToggle = screen.getByRole('button', { name: /show advanced source editor/i });
    expect(advancedToggle).toBeInTheDocument();

    // Clicking Source… and then Source (advanced) must actually render the raw editor
    await userEvent.click(advancedToggle);
    const advancedBtn = screen.getByRole('button', { name: /source \(advanced\)/i });
    await userEvent.click(advancedBtn);

    // Raw editor is now visible — the contract-invalid path did not lie
    const rawEditor = document.querySelector('.editor-raw') as HTMLTextAreaElement | null;
    expect(rawEditor).not.toBeNull();

    // The "Editor contract invalid" message is gone once raw mode is active
    expect(screen.queryByText(/Editor contract invalid/i)).not.toBeInTheDocument();
  });

  it('does not render structured or manuscript editor when profile returns no data', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(null as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() =>
      expect(screen.getByText(/Editor contract invalid/i)).toBeInTheDocument(),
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
  // Schema-less structured profiles must block guided editing entirely rather
  // than silently falling back to the hardcoded sections.
  // Those behaviors are now covered by the dedicated guardrail test files:
  //   • frontend/src/test/editor-contract-guardrails.test.tsx (B5)
});
