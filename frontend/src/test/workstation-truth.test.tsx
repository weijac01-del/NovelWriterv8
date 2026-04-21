/**
 * workstation-truth.test.tsx — Boundary guardrails for the Writing Studio two-panel model.
 *
 * Surface law under test:
 *  – Writing Studio edits chapter prose only.
 *  – Blueprint Sections appear as read-only reference, never editable here.
 *  – Planning Documents (grid rows, chapter packets planning data) appear as
 *    read-only reference, never editable from Writing Studio.
 *  – No Advanced Source / governance / raw JSON surfaces in normal writer flow.
 *  – No binder tree, tab panels, or generic artifact-editor navigation.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';

// ---------------------------------------------------------------------------
// Mocks
// ---------------------------------------------------------------------------

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: { title: 'Archive Siege', genre: 'Thriller', premise: 'A city archive becomes a weapon.', tone: 'Pressured' },
  }),
  getChapterPackets: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-001',
    packets: [
      {
        artifact_id: 'CHPK-1',
        packet_id: 'CHPK-1',
        chapter_id: 'CH-1',
        chapter_number: 1,
        title: 'Opening Move',
        queue_state: 'planned',
        approval_status: 'pending',
        spec_id: 'SPEC-001',
        spec_revision_id: 'SPEC-001',
        planning_row_id: 'ROW-1',
        planning_snapshot: { summary: 'Scene packet summary', planning_notes: 'Packet notes' },
        trace_metadata: {},
        manuscript_html: '<p>Chapter one prose.</p>',
        manuscript_revision_ids: [],
        continuity_proposals: [],
        qa_gate_results: [],
        revision_tasks: [],
        revision_lane_summary: [],
        blocking_reasons: [],
        regeneration_budget: 1,
        regeneration_used: 0,
        state_history: [],
        checkpoint_id: 'draft',
        release_ready: false,
        release_blockers: [],
      },
    ],
    release_state: { ready: false, approved_count: 0, total_count: 1, blockers: [] },
  }),
  getWritingStudioChapters: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapters: [{
      chapter_id: 'CH-1',
      packet_id: 'CHPK-1',
      chapter_number: 1,
      title: 'Opening Move',
      prose: '<p>Chapter one prose.</p>',
      active_version_id: 'VER-1',
      versions: [{ version_id: 'VER-1', source: 'manual_authoring', freshness_state: 'fresh', created_at: '2026-04-21T00:00:00Z', manuscript_html: '<p>Chapter one prose.</p>' }],
      chapter_state: 'fresh',
    }],
  }),
  getPlanningStudioChapterStaleState: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    state: 'fresh',
    active_version: { version_id: 'VER-1', source: 'manual_authoring', freshness_state: 'fresh' },
    changes: [],
  }),
  getWritingStudioProvenanceSummary: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    active_version_id: 'VER-1',
    selected_version_id: 'VER-1',
    version_source: 'manual_authoring',
    provenance_granularity: 'chapter',
    authorship_mix: { ai_generated: 0, human_authored: 1, unknown: 0 },
    operation_family: null,
    composition_run_id: null,
    composition_snapshot_id: null,
    operation_receipt_id: null,
    provenance_block_id: null,
  }),
  getWritingStudioProvenanceRecords: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', chapter_id: 'CH-1', selected_version_id: 'VER-1', provenance_records: [] }),
  getWritingStudioOperationReceipt: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', chapter_id: 'CH-1', selected_version_id: 'VER-1', operation_receipt: null }),
  getPlanningStudioRefreshPreflight: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    requires_manual_edit_loss_warning: false,
    manual_word_count: 0,
    reason: 'No meaningful manual-on-AI layer detected for active draft.',
  }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-001',
    rows: [{
      id: 'ROW-1',
      order: 1,
      spec_id: 'SPEC-001',
      chapter_number: 1,
      title: 'Opening Move',
      structure_role: 'Act I',
      pov: 'Maya',
      target_words: 2500,
      status: 'planned',
      notes: 'Introduce the breach.',
    }],
  }),
  listChildDocuments: vi.fn().mockResolvedValue({
    documents: [{ document_type: 'story_structure', act_summaries: ['Act I'], midpoint_turn: 'Reveal' }],
    total: 1,
  }),
  saveWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
  revertWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
  getProjectHandoffState: vi.fn().mockResolvedValue({
    spec_locked: true,
    planning_ready: true,
    project_lifecycle: 'drafting',
    draft_ready: true,
    actions: { draft: { allowed: true, reasons: [] } },
  }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: vi.fn().mockReturnValue({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    currentProjectRecord: null,
    requestedProjectId: 'PROJ-001',
    routeProjectId: 'PROJ-001',
    resolution: 'resolved',
    isResolving: false,
    hasProject: true,
    setCurrentProject: vi.fn(),
    clearCurrentProject: vi.fn(),
  }),
}));

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: ({ content }: { content: string }) => (
    <div data-testid="tiptap-editor">{content}</div>
  ),
}));

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

describe('Writing Studio boundary enforcement', () => {
  beforeEach(() => vi.clearAllMocks());

  it('shows the project context gate when no project is open', async () => {
    const { useResolvedProject } = await import('../hooks/useResolvedProject');
    vi.mocked(useResolvedProject).mockReturnValueOnce({
      currentProjectId: null,
      currentProjectTitle: null,
      currentProjectRecord: null,
      requestedProjectId: null,
      routeProjectId: null,
      resolution: 'missing',
      isResolving: false,
      hasProject: false,
      setCurrentProject: vi.fn(),
      clearCurrentProject: vi.fn(),
    });
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(screen.getByText('Choose a project to continue in Writing Studio.')).toBeInTheDocument();
  });

  it('starts in the chapter list state with no chapter editor open', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('writing-studio-chapter-list')).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-chapter-editor')).not.toBeInTheDocument();
  });

  it('shows chapter prose editor when a chapter is selected — not planning fields', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    expect(screen.getByTestId('writing-studio-chapter-editor')).toBeInTheDocument();
    expect(screen.getByTestId('tiptap-editor')).toBeInTheDocument();
    // Planning fields must NOT appear in Writing Studio
    expect(screen.queryByLabelText('Planning Notes')).not.toBeInTheDocument();
    expect(screen.queryByLabelText('Packet Title')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Chapter Packet/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Planning Document/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Planning Material/i })).not.toBeInTheDocument();
  });

  it('returns to chapter list on close without saving', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByRole('button', { name: 'Back to chapter list' }));
    expect(screen.getByTestId('writing-studio-chapter-list')).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-chapter-editor')).not.toBeInTheDocument();
  });

  it('shows Blueprint Sections and Planning Documents as reference-only with explicit owning-surface cues', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('reference-item-blueprint:premise_positioning')).toBeInTheDocument();
    expect(screen.getByTestId('reference-item-chapter-packet:CHPK-1')).toBeInTheDocument();
    expect(screen.queryByText('Edit in Blueprint')).not.toBeInTheDocument();
    expect(screen.queryByText('Edit in Planning Studio')).not.toBeInTheDocument();
  });

  it('clicking a planning reference shows reference-only preview and does not mutate chapter state', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    const planningRef = await screen.findByTestId('reference-item-chapter-packet:CHPK-1');
    await user.click(planningRef);
    expect(screen.getByTestId('writing-studio-reference-preview')).toBeInTheDocument();
    expect(screen.getByTestId('writing-studio-reference-ownership')).toHaveTextContent('From Planning Studio. Update it there when needed.');
    // Must not offer any mutation action
    expect(screen.queryByRole('button', { name: /^Save/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Edit/i })).not.toBeInTheDocument();
    expect(vi.mocked(saveWritingStudioChapter)).not.toHaveBeenCalled();
  });

  it('does not render any save/edit control for Blueprint or planning references', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await screen.findByTestId('writing-studio-reference-pane');
    expect(screen.queryByRole('button', { name: /Save Section/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Edit Blueprint/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Chapter Packet/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Planning Document/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Planning Material/i })).not.toBeInTheDocument();
  });

  it('hides all forbidden surfaces and terminology in normal writer flow', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await screen.findByTestId('writing-studio-chapter-list');
    expect(screen.queryByText(/Advanced Source/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Raw JSON/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Governance/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Writer Actions/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/document_type/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/artifact_id/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Foundation Documents/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Planning Board/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Open in Writing Studio/i)).not.toBeInTheDocument();
  });

  it('shows empty state when no chapters exist and directs to Planning Studio — not inline planning edit', async () => {
    const { getWritingStudioChapters } = await import('../api/client');
    vi.mocked(getWritingStudioChapters).mockResolvedValueOnce({ project_id: 'PROJ-001', chapters: [] } as never);
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await waitFor(() => expect(screen.getByText('No chapters ready yet')).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Open Planning Studio' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Chapter Packet/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Planning Material/i })).not.toBeInTheDocument();
  });

  it('reference pane can be toggled off so the chapter editor takes full width', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    expect(await screen.findByTestId('writing-studio-reference-pane')).toBeInTheDocument();
    await user.click(screen.getByTestId('writing-studio-reference-toggle'));
    expect(screen.queryByTestId('writing-studio-reference-pane')).not.toBeInTheDocument();
  });
});
