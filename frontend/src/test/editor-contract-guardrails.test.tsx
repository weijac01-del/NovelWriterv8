/**
 * editor-contract-guardrails.test.tsx
 *
 * Adversarial test suite for the EditorPage editor contract.
 *
 * These tests assert the CORRECT contract.  Some will fail on the current
 * implementation until the architecture fix is applied (e.g., schema-less
 * structured fallback still exists in the hardcoded Novel Spec path).
 * That is intentional — the tests exist to catch regressions and to signal
 * when the implementation diverges from the declared contract.
 *
 * Covered contract rules (B1–B7):
 *   B1  Editor profile loading / missing / malformed states
 *   B2  Supported-mode strictness
 *   B3  Store-mode strictness (profile must drive mode, not store default)
 *   B4  Manuscript contract strictness
 *   B5  Structured contract strictness (schema-less → block)
 *   B6  Editor-family mismatch
 *   B7  Raw/debug separation
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EditorPage } from '../pages/EditorPage';
import { renderWithRoute } from './utils';
import { useEditorStore } from '../store/editorStore';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  saveArtifact: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
}));

import {
  getArtifactDetail,
  getArtifactEditorProfile,
  saveArtifact,
  validateArtifact,
  validateAndLockArtifact,
} from '../api/client';

// ── Shared fixtures ───────────────────────────────────────────────────────────

const baseArtifact = {
  metadata: {
    id: 'artifact-a',
    type: 'novel_spec',
    status: 'ready',
    version: '1',
    created: '2026-01-01',
    updated: '2026-01-02',
    summary: 'Story summary text',
  },
  commercial_positioning: {
    genre: 'fantasy',
    subgenre: 'epic',
    audience_segment: 'adult',
    promise_statement: 'Epic tale.',
    trope_bundle: { must: ['quest'], prefer: [], avoid: [] },
    comps_shape: [],
    series_strategy: 'standalone',
  },
  story_architecture: {
    beat_model: 'three-act',
    act_summaries: [],
    midpoint_turn: '',
    climax_design: '',
    theme_statement: '',
    twist_budget: 1,
  },
  characters: [],
  setting_plan: { setting_overview: '', rules: [], locations: [] },
  chapter_plan: { chapter_count: 1, target_word_count: 10000, chapter_targets: [], pov_plan: '', cliffhanger_cadence: '' },
  style_controls: { palette_id: 'STYLE-001', tone: 0.5, diction: 0.5, rhythm: 0.5, narration_distance: 0.5, content_intensity: 0.3, banned_moves: [] },
  continuity_plan: { canonical_facts: [], setup_payoff_pairs: [], unresolved_threads: [] },
  lock_status: 'unlocked',
};

const manuscriptArtifact = {
  metadata: { id: 'MANU-001', type: 'manuscript', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02', summary: '' },
  manuscript_html: '<p>Chapter prose.</p>',
  lock_status: 'unlocked',
};

const realStructuredProfile = {
  artifact_id: 'artifact-a',
  artifact_type: 'novel_spec',
  canonical_mode: 'structured' as const,
  supported_modes: ['structured', 'raw'] as ['structured', 'raw'],
  guided_label: 'Novel Spec Guided Editor',
  json_schema: {
    type: 'object',
    properties: {
      metadata: { type: 'object', properties: { summary: { type: 'string' } } },
    },
  },
  ui_schema: {
    type: 'VerticalLayout',
    elements: [{ type: 'Control', scope: '#/properties/metadata/properties/summary', label: 'Summary' }],
  },
  manuscript_field: null,
};

const manuscriptProfile = {
  artifact_id: 'MANU-001',
  artifact_type: 'manuscript',
  canonical_mode: 'manuscript' as const,
  supported_modes: ['manuscript', 'raw'] as ['manuscript', 'raw'],
  guided_label: 'Manuscript Editor',
  json_schema: null,
  ui_schema: null,
  manuscript_field: 'manuscript_html',
};

// ── B1: Editor profile loading / missing / malformed ─────────────────────────

describe('B1 — editor profile loading states', () => {
  beforeEach(() => {
    useEditorStore.getState().resetForNewArtifact();
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: baseArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'artifact-a', artifact: baseArtifact } as never);
  });

  it('shows a loading indicator while the editor profile is still fetching, not a premature guided editor', async () => {
    // Simulate a slow profile load by never resolving
    let resolveProfile!: (value: unknown) => void;
    vi.mocked(getArtifactEditorProfile).mockReturnValue(
      new Promise((resolve) => { resolveProfile = resolve; })  as never,
    );

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    // Artifact loaded, but profile still pending → loading state must block guided editor
    await waitFor(() => expect(screen.getByText(/Loading editor contract/i)).toBeInTheDocument());

    // Guided editor fields must NOT render before profile is known
    expect(screen.queryByDisplayValue('Story summary text')).not.toBeInTheDocument();
    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();

    // Unblock the promise so the test can clean up
    resolveProfile(realStructuredProfile);
  });

  it('shows Editor contract invalid when profile request errors — guided editor must not render', async () => {
    vi.mocked(getArtifactEditorProfile).mockRejectedValue(new Error('422 Unsupported artifact type'));

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Editor contract invalid/i)).toBeInTheDocument());

    // No guided editing must be possible in this state
    expect(screen.queryByDisplayValue('Story summary text')).not.toBeInTheDocument();
    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
  });

  it('shows Editor contract invalid when profile resolves to null — no guessed editor', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(null as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Editor contract invalid/i)).toBeInTheDocument());
    expect(screen.queryByDisplayValue('Story summary text')).not.toBeInTheDocument();
  });

  it('shows Editor contract invalid when profile resolves to undefined — no guessed editor', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(undefined as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Editor contract invalid/i)).toBeInTheDocument());
    expect(screen.queryByDisplayValue('Story summary text')).not.toBeInTheDocument();
  });

  it('renders guided editor when profile is fully formed with real schema', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());
    // Profile is present and has a real schema — guided editor renders
    await waitFor(() => expect(screen.getByDisplayValue('Story summary text')).toBeInTheDocument());
    expect(screen.queryByText(/Editor contract invalid/i)).not.toBeInTheDocument();
  });
});

// ── B2: Supported-mode strictness ────────────────────────────────────────────

describe('B2 — supported mode strictness', () => {
  beforeEach(() => {
    useEditorStore.getState().resetForNewArtifact();
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: baseArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'artifact-a', artifact: baseArtifact } as never);
  });

  it('does not show Manuscript toggle when profile supported_modes excludes manuscript', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      ...realStructuredProfile,
      supported_modes: ['structured', 'raw'],
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    expect(screen.queryByRole('button', { name: /Manuscript/i })).not.toBeInTheDocument();
  });

  it('shows Manuscript toggle only when profile explicitly includes manuscript in supported_modes', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: manuscriptArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');
    await waitFor(() => expect(screen.getByRole('button', { name: 'Manuscript' })).toBeInTheDocument());

    // structured toggle must NOT appear unless profile includes 'structured'
    expect(screen.queryByRole('button', { name: /Novel Spec Guided Editor|Guided Editor/i })).not.toBeInTheDocument();
  });

  it('does not show Guided Editor toggle when supported_modes only includes manuscript and raw', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: manuscriptArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      ...manuscriptProfile,
      supported_modes: ['manuscript', 'raw'],
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    // No structured/guided toggle should appear
    expect(screen.queryByRole('button', { name: /Guided Editor|Novel Spec/i })).not.toBeInTheDocument();
  });

  it('shows both Guided Editor and Manuscript toggles when profile includes both', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      ...realStructuredProfile,
      supported_modes: ['structured', 'manuscript', 'raw'],
      manuscript_field: 'manuscript_html',
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    await waitFor(() => expect(screen.getByRole('button', { name: 'Novel Spec Guided Editor' })).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Manuscript' })).toBeInTheDocument();
  });
});

// ── B3: Store-mode strictness ─────────────────────────────────────────────────

describe('B3 — store mode defaults to structured before profile is known', () => {
  beforeEach(() => {
    useEditorStore.getState().resetForNewArtifact();
  });

  it('store defaults mode to structured before any profile is loaded', () => {
    // This documents the known pre-profile mode default.
    // The store has mode: 'structured' as INITIAL_STATE.  The EditorPage guards
    // against premature rendering via the editorProfileQuery.isLoading check,
    // but the underlying store state is 'structured' before profile truth is known.
    // The architecture fix should change INITIAL_STATE.mode to a sentinel value
    // that causes explicit blocking rather than relying solely on page-level guards.
    const storeMode = useEditorStore.getState().mode;
    expect(storeMode).toBe('structured');
  });

  it('store mode resets to structured on resetForNewArtifact — not to a neutral sentinel', () => {
    // After switching to manuscript then resetting, mode goes back to 'structured'.
    // This means the store still carries a default mode assumption rather than
    // a "no profile known yet" sentinel value.
    useEditorStore.getState().setMode('manuscript');
    useEditorStore.getState().resetForNewArtifact();
    expect(useEditorStore.getState().mode).toBe('structured');
  });

  it('profile canonical_mode drives the editor mode after profile loads', async () => {
    useEditorStore.getState().resetForNewArtifact();
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: manuscriptArtifact } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: manuscriptArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'MANU-001', artifact: manuscriptArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');

    // After profile loads with canonical_mode: 'manuscript', the editor mode must switch
    await waitFor(() => expect(screen.getByRole('button', { name: 'Manuscript' })).toBeInTheDocument());
    // The Manuscript button should be active (primary), confirming mode switched
    await waitFor(() =>
      expect(screen.getByRole('button', { name: 'Manuscript' })).toHaveClass('btn-primary'),
    );
  });

  it('store mode must not cause guided editor to render before profile is resolved', async () => {
    let resolveProfile!: (value: unknown) => void;
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: baseArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'artifact-a', artifact: baseArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockReturnValue(
      new Promise((resolve) => { resolveProfile = resolve; }) as never,
    );

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    // Even though store mode is 'structured', the page-level loading guard must prevent
    // guided editing from rendering before the profile arrives.
    await waitFor(() => expect(screen.getByText(/Loading editor contract/i)).toBeInTheDocument());
    expect(screen.queryByDisplayValue('Story summary text')).not.toBeInTheDocument();

    resolveProfile(realStructuredProfile);
  });
});

// ── B4: Manuscript contract strictness ───────────────────────────────────────

describe('B4 — manuscript contract strictness', () => {
  beforeEach(() => {
    useEditorStore.getState().resetForNewArtifact();
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: manuscriptArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'MANU-001', artifact: manuscriptArtifact } as never);
  });

  it('blocks manuscript rendering when manuscript_field is null in the profile', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: manuscriptArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      ...manuscriptProfile,
      manuscript_field: null,
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');

    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    // Mode toggle shows Manuscript because supported_modes includes it, but
    // clicking into manuscript mode must show an error, not a blank editor.
    // The profile has canonical_mode: 'manuscript' so the page sets mode to 'manuscript'.
    await waitFor(() => {
      // The manuscript render path must show the contract-invalid notice
      const modeError = screen.queryByText(/Editor contract invalid: manuscript field is not specified/i)
        ?? screen.queryByText(/manuscript field.*not specified/i);
      expect(modeError).not.toBeNull();
    });

    // Toolbar must NOT render — it would only appear for valid manuscript content
    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
  });

  it('blocks manuscript rendering when the manuscript_field points to a missing key in payload', async () => {
    const artifactWithoutManuscriptHtml = {
      ...manuscriptArtifact,
      // Remove the manuscript_html field entirely
      manuscript_html: undefined,
    };
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: artifactWithoutManuscriptHtml } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');

    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    await waitFor(() => {
      const errorMsg = screen.queryByText(/manuscript mode cannot render/i)
        ?? screen.queryByText(/manuscript.*missing or not a string/i);
      expect(errorMsg).not.toBeNull();
    });

    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
  });

  it('blocks manuscript rendering when manuscript content is an object, not a string', async () => {
    const artifactWithObjectContent = {
      ...manuscriptArtifact,
      manuscript_html: { nested: '<p>wrong shape</p>' },
    };
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: artifactWithObjectContent } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');

    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    await waitFor(() => {
      const errorMsg = screen.queryByText(/manuscript mode cannot render/i)
        ?? screen.queryByText(/not a string/i);
      expect(errorMsg).not.toBeNull();
    });

    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
  });

  it('blocks manuscript rendering when manuscript content is an array', async () => {
    const artifactWithArrayContent = {
      ...manuscriptArtifact,
      manuscript_html: ['<p>part one</p>', '<p>part two</p>'],
    };
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: artifactWithArrayContent } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');

    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    await waitFor(() => {
      const errorMsg = screen.queryByText(/manuscript mode cannot render/i)
        ?? screen.queryByText(/not a string/i);
      expect(errorMsg).not.toBeNull();
    });

    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
  });

  it('renders valid manuscript editor when content is an empty string — empty is valid', async () => {
    const artifactWithEmptyManuscript = { ...manuscriptArtifact, manuscript_html: '' };
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: artifactWithEmptyManuscript } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');

    // An empty string is a valid string — the manuscript editor should render
    await waitFor(() =>
      expect(screen.getByRole('toolbar', { name: /manuscript formatting controls/i })).toBeInTheDocument(),
    );

    // The error messages must NOT appear for valid empty content
    expect(screen.queryByText(/manuscript mode cannot render/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Editor contract invalid: manuscript field/i)).not.toBeInTheDocument();
  });

  it('renders valid manuscript editor for non-empty string content', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: manuscriptArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/MANU-001');

    await waitFor(() =>
      expect(screen.getByRole('toolbar', { name: /manuscript formatting controls/i })).toBeInTheDocument(),
    );
    expect(screen.queryByText(/manuscript mode cannot render/i)).not.toBeInTheDocument();
  });
});

// ── B5: Structured contract strictness ───────────────────────────────────────

describe('B5 — structured contract strictness', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useEditorStore.getState().resetForNewArtifact();
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: baseArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'artifact-a', artifact: baseArtifact } as never);
    // NOTE: getArtifactEditorProfile is NOT set here — each test sets it explicitly
  });

  it('renders JsonForms editor when structured profile has real json_schema and ui_schema', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(screen.getByDisplayValue('Story summary text')).toBeInTheDocument());
    expect(screen.queryByText(/Editor contract invalid/i)).not.toBeInTheDocument();
  });

  it('does not show fields from outside the ui_schema in guided mode', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    // 'fantasy' is in commercial_positioning.genre, which is NOT in the ui_schema →
    // it must NOT appear in the guided editor
    await waitFor(() => expect(screen.queryByDisplayValue('fantasy')).not.toBeInTheDocument());
    // 'STYLE-001' is in style_controls.palette_id — also not in ui_schema → must not appear
    expect(screen.queryByDisplayValue('STYLE-001')).not.toBeInTheDocument();
  });

  it('novel_spec artifact with structured profile but null schema must NOT render hardcoded guided sections — WILL FAIL pre-demolition', async () => {
    // BUG: current EditorPage falls back to hardcoded Novel Spec sections
    // (Market Positioning, Story Structure, Characters, etc.) when json_schema is null.
    // That path is a schema-less structured fallback that should not exist.
    // After demolition: null json_schema with canonical_mode=structured must block
    // guided editing entirely, even for novel_spec artifacts.
    // This test WILL FAIL on pre-demolition code (which renders the hardcoded sections).
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured' as const,
      supported_modes: ['structured', 'raw'] as ['structured', 'raw'],
      guided_label: 'Novel Spec Guided Editor',
      json_schema: null,
      ui_schema: null,
      manuscript_field: null,
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    // Wait for the editor title to render — confirms the artifact + profile loaded
    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    await waitFor(() => {
      // Hardcoded Novel Spec sections must NOT render when schema is null
      expect(screen.queryByText(/Market Positioning/)).not.toBeInTheDocument();
      expect(screen.queryByText(/Story Structure/)).not.toBeInTheDocument();
      expect(screen.queryByText(/Chapter Outline/)).not.toBeInTheDocument();
      // No field values from the hardcoded sections should be visible
      expect(screen.queryByDisplayValue('fantasy')).not.toBeInTheDocument();
      expect(screen.queryByDisplayValue('three-act')).not.toBeInTheDocument();
      expect(screen.queryByDisplayValue('STYLE-001')).not.toBeInTheDocument();

      // The editor must show a schema/contract unavailable notice
      const schemaNotice = screen.queryByText(/Guided editing is not available.*schema contract/i)
        ?? screen.queryByText(/schema contract/i)
        ?? screen.queryByText(/Editor contract invalid/i)
        ?? screen.queryByText(/not available.*artifact type/i);
      expect(schemaNotice).not.toBeNull();
    });
  });

  it('novel_spec artifact with null ui_schema (only json_schema present) must NOT render hardcoded sections — WILL FAIL pre-demolition', async () => {
    // Having json_schema but null ui_schema is also an incomplete contract.
    // After demolition: both must be present for the structured editor to render.
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      ...realStructuredProfile,
      ui_schema: null,
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    await waitFor(() => {
      // Even with json_schema present, if ui_schema is null, the structured editor
      // must NOT render the hardcoded fallback sections.
      expect(screen.queryByText(/Market Positioning/)).not.toBeInTheDocument();
      expect(screen.queryByText(/Story Structure/)).not.toBeInTheDocument();
    });
  });

  it('structured editor does not render raw JSON-stringified objects as normal text fields', async () => {
    const artifactWithObject = {
      ...baseArtifact,
      metadata: {
        ...baseArtifact.metadata,
        summary: { nested: 'should not be stringified' },
      },
    };
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: artifactWithObject } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    // The object value must NOT appear as a stringified JSON string in a text input
    await waitFor(() => {
      expect(screen.queryByDisplayValue(/nested.*should not/i)).not.toBeInTheDocument();
      // JSON.stringify would produce something like {"nested":"should not..."}
      expect(screen.queryByDisplayValue(/^\{/)).not.toBeInTheDocument();
    });
  });
});

// ── B6: Editor-family mismatch ────────────────────────────────────────────────

describe('B6 — editor-family mismatch', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useEditorStore.getState().resetForNewArtifact();
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: baseArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'artifact-a', artifact: baseArtifact } as never);
    // NOTE: getArtifactEditorProfile is NOT set here — each test sets it explicitly
  });

  it('does not render manuscript toolbar for a novel_spec artifact that happens to have prose-like content', async () => {
    const novelSpecWithProse = {
      ...baseArtifact,
      prose_notes: '<p>This looks like prose but is not manuscript.</p>',
    };
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: novelSpecWithProse } as never);
    // Profile says structured, not manuscript — must not infer manuscript from payload shape
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    await waitFor(() => {
      expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
    });
  });

  it('does not render manuscript toolbar when profile canonical_mode is structured even if payload has manuscript_html', async () => {
    const artifactWithManuscriptField = { ...baseArtifact, manuscript_html: '<p>Some prose</p>' };
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: artifactWithManuscriptField } as never);
    // Profile says structured — manuscript_html in payload must not change the editor family
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());
    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());

    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
    // Manuscript toggle must not appear when supported_modes lacks 'manuscript'
    expect(screen.queryByRole('button', { name: 'Manuscript' })).not.toBeInTheDocument();
  });

  it('cannot activate manuscript mode on a structured artifact via the Manuscript toggle when profile excludes it', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      ...realStructuredProfile,
      supported_modes: ['structured', 'raw'],
    } as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    // The Manuscript toggle must not be present at all — mode cannot be activated
    expect(screen.queryByRole('button', { name: 'Manuscript' })).not.toBeInTheDocument();
    expect(screen.queryByRole('toolbar', { name: /manuscript formatting controls/i })).not.toBeInTheDocument();
  });
});

// ── B7: Raw/debug separation ──────────────────────────────────────────────────

describe('B7 — raw/debug separation', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useEditorStore.getState().resetForNewArtifact();
    vi.mocked(getArtifactDetail).mockResolvedValue({ artifact: baseArtifact } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: baseArtifact, lock: { status: 'locked' } } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'artifact-a', artifact: baseArtifact } as never);
    // NOTE: getArtifactEditorProfile is NOT set here — each test sets it explicitly
  });

  it('raw editor is NOT visible by default — only via the ⋯ advanced toggle', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    // Wait for the full editor to load — the title and the summary field must be present
    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());
    await waitFor(() => expect(screen.getByDisplayValue('Story summary text')).toBeInTheDocument());

    // The raw textarea must not be visible initially
    expect(document.querySelector('.editor-raw')).toBeNull();

    // The ⋯ compact toggle button must be present instead of "Advanced (JSON)" directly
    expect(screen.getByRole('button', { name: /show advanced editor/i })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /advanced \(json\)/i })).not.toBeInTheDocument();
  });

  it('raw editor is accessible after activating via the ⋯ toggle — not blocked by contract state', async () => {
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');
    await waitFor(() => expect(getArtifactEditorProfile).toHaveBeenCalled());

    await userEvent.click(screen.getByRole('button', { name: /show advanced editor/i }));
    await userEvent.click(screen.getByRole('button', { name: /advanced \(json\)/i }));

    const rawEditor = document.querySelector('.editor-raw') as HTMLTextAreaElement | null;
    expect(rawEditor).not.toBeNull();
    // Raw editor shows the full artifact payload, not an empty textarea
    expect(rawEditor?.value).toContain('novel_spec');
  });

  it('raw editor remains accessible even when profile errors — contract error must not silently use raw as default', async () => {
    vi.mocked(getArtifactEditorProfile).mockRejectedValue(new Error('422 Unsupported'));

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Editor contract invalid/i)).toBeInTheDocument());

    // The ⋯ advanced toggle must still exist — raw is always accessible
    const advancedToggle = screen.getByRole('button', { name: /show advanced editor/i });
    expect(advancedToggle).toBeInTheDocument();

    await userEvent.click(advancedToggle);
    const advancedBtn = screen.getByRole('button', { name: /advanced \(json\)/i });
    await userEvent.click(advancedBtn);

    const rawEditor = document.querySelector('.editor-raw') as HTMLTextAreaElement | null;
    expect(rawEditor).not.toBeNull();
  });

  it('raw editor is not the silent default for profile-error states — guided editor is explicitly blocked', async () => {
    vi.mocked(getArtifactEditorProfile).mockRejectedValue(new Error('500 Server error'));

    renderWithRoute(<EditorPage />, '/editor/:artifactId', '/editor/artifact-a');

    await waitFor(() => expect(screen.getByText(/Editor contract invalid/i)).toBeInTheDocument());

    // Raw textarea must NOT be visible as a fallback default
    expect(document.querySelector('.editor-raw')).toBeNull();
    // The error message must be the primary visible state
    expect(screen.getByText(/Editor contract invalid/i)).toBeInTheDocument();
  });
});
