import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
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

describe('editor page', () => {
  beforeEach(() => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: novelSpecArtifact,
    } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Novel Spec Guided Editor',
      json_schema: null,
      ui_schema: null,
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

  it('tracks dirty state and supports validation', async () => {
    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());
    expect(screen.getByDisplayValue('fantasy')).toBeInTheDocument();
    expect(screen.getByDisplayValue('three-act')).toBeInTheDocument();
    expect(screen.getByDisplayValue('STYLE-001')).toBeInTheDocument();

    const summaryInput = screen.getByDisplayValue('Summary');
    await userEvent.clear(summaryInput);
    await userEvent.type(summaryInput, 'Updated summary');

    expect(screen.getByText('Unsaved changes')).toBeInTheDocument();

    await userEvent.click(screen.getAllByRole('button', { name: /check for issues/i })[0]);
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
    await userEvent.click(screen.getByRole('button', { name: /show advanced editor/i }));
    await userEvent.click(screen.getByRole('button', { name: /advanced \(json\)/i }));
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

    await waitFor(() => expect(screen.getByText('Pre-Draft Review')).toBeInTheDocument());

    await userEvent.click(screen.getByRole('button', { name: /check and lock blueprint/i }));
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
    await waitFor(() => expect(screen.getByText(/Dependency Impact Before Save \/ Lock/i)).toBeInTheDocument());

    expect(screen.getByRole('link', { name: 'Workflow History' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Writing Studio' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Progress & Quality' })).toBeInTheDocument();
    expect(screen.getAllByText(/must be reconciled/i).length).toBeGreaterThan(0);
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
    const advancedToggle = screen.getByRole('button', { name: /show advanced editor/i });
    expect(advancedToggle).toBeInTheDocument();

    // Clicking ⋯ and then Advanced (JSON) must actually render the raw editor
    await userEvent.click(advancedToggle);
    const advancedBtn = screen.getByRole('button', { name: /advanced \(json\)/i });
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

  // BLOCKER 2 — non-string arrays must not degrade into lossy string rendering
  it('blocks non-string complex arrays in guided mode instead of rendering them as lossy strings', async () => {
    const artifactWithComplexArray = {
      ...novelSpecArtifact,
      characters: [
        { name: 'Mara', role: 'protagonist' },
        { name: 'Jonah', role: 'ally' },
      ],
    };
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: artifactWithComplexArray,
    } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Novel Spec Guided Editor',
      json_schema: null,
      ui_schema: null,
      manuscript_field: null,
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());

    // The Characters section should show the blocked notice, not [object Object]
    expect(screen.queryByText(/\[object Object\]/)).not.toBeInTheDocument();
    // The blocked notice for complex arrays must appear
    expect(screen.getByText(/Complex array — use Advanced \(JSON\) mode/i)).toBeInTheDocument();
  });

  // BLOCKER 2 — simple string arrays must remain editable (token-list behavior preserved)
  it('preserves token-list editing for simple string arrays', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Novel Spec Guided Editor',
      json_schema: null,
      ui_schema: null,
      manuscript_field: null,
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());

    // banned_moves is ['head hopping'] — a simple string array → rendered as token list
    expect(screen.getByText('head hopping')).toBeInTheDocument();
    // The remove button for the token must be present
    expect(screen.getByRole('button', { name: /Remove head hopping/i })).toBeInTheDocument();
  });
});
