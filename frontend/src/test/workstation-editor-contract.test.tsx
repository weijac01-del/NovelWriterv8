/**
 * workstation-editor-contract.test.tsx — Cross-surface boundary contract for Writing Studio.
 *
 * Invariant: Writing Studio edits chapter prose only.
 *
 * These tests prove that the Writing Studio surface enforces the product law:
 *  – Only chapter packets appear in the chapter list (not Blueprint or planning docs)
 *  – Clicking a chapter opens only the prose editor (TiptapManuscriptEditor)
 *  – No JSON forms editor, Monaco editor, or binder tree exists in Writing Studio
 *  – Blueprint Section content is NOT actionable from Writing Studio
 *  – chapter packet planning fields are NOT editable from Writing Studio
 *  – The reference pane is read-only for all item types (Blueprint and Planning)
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [
      { artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 },
    ],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: {
      title: 'Contract Test',
      genre: 'Thriller',
      premise: 'Test premise.',
      tone: 'Dark',
    },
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
        planning_snapshot: { planning_notes: 'Packet notes only for planning.', summary: 'Packet summary.' },
        trace_metadata: {},
        manuscript_html: '<p>Chapter prose here.</p>',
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
      prose: '<p>Chapter prose here.</p>',
      active_version_id: 'VER-1',
      versions: [{ version_id: 'VER-1', source: 'manual_authoring', freshness_state: 'fresh', created_at: '2026-04-21T00:00:00Z', manuscript_html: '<p>Chapter prose here.</p>' }],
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
      notes: 'Scene planning notes.',
    }],
  }),
  listChildDocuments: vi.fn().mockResolvedValue({
    documents: [{ document_type: 'story_structure', act_summaries: ['Act I'] }],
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
    currentProjectTitle: 'Contract Test',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: ({ content, onChange }: { content: string; onChange: (v: string) => void }) => {
    return (
      <div>
        <div data-testid="manuscript-editor-surface">{content}</div>
        <button onClick={() => onChange('<p>Edited prose.</p>')}>update-manuscript</button>
      </div>
    );
  },
}));

describe('Writing Studio editor contract', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('chapter list shows only chapter packets — no Blueprint artifact entries', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await screen.findByTestId('writing-studio-chapter-list');
    // Chapter 1 entry must appear
    expect(screen.getByTestId('writing-studio-open-CH-1')).toBeInTheDocument();
    // Blueprint artifact types must NOT appear as actionable items in the chapter list
    expect(screen.queryByText(/Novel Blueprint/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/story_structure/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/novel_spec/i)).not.toBeInTheDocument();
  });

  it('opening a chapter renders the TiptapManuscriptEditor for prose — not JSON forms or Monaco', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    // Prose editor must be present
    expect(screen.getByTestId('manuscript-editor-surface')).toBeInTheDocument();
    // JSON forms or Monaco must NOT appear
    expect(screen.queryByTestId('json-forms-editor')).not.toBeInTheDocument();
    expect(screen.queryByRole('textbox', { name: /monaco/i })).not.toBeInTheDocument();
  });

  it('prose editor shows manuscript_html — not planning_notes', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    // Manuscript content is passed to the prose editor
    const editorSurface = screen.getByTestId('manuscript-editor-surface');
    expect(editorSurface.textContent).toContain('Chapter prose here.');
    // Planning notes from planning_snapshot must NOT be rendered in the editor
    expect(within(editorSurface).queryByText('Packet notes only for planning.')).not.toBeInTheDocument();
  });

  it('saves prose through Writing Studio chapter save endpoint — not planning fields', async () => {
    const { saveWritingStudioChapter } = await import('../api/client');
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await user.click(await screen.findByTestId('writing-studio-open-CH-1'));
    await user.click(screen.getByText('update-manuscript'));
    await user.click(screen.getByRole('button', { name: 'Save' }));
    await waitFor(() => expect(vi.mocked(saveWritingStudioChapter)).toHaveBeenCalled());
    const [, payload] = vi.mocked(saveWritingStudioChapter).mock.calls[0];
    expect(payload).toHaveProperty('prose');
    expect(payload).not.toHaveProperty('planningNotes');
    expect(payload).not.toHaveProperty('title');
  });

  it('Blueprint references in the right pane show read-only preview — no edit action', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    const blueprintRef = await screen.findByTestId('reference-item-blueprint:premise_positioning');
    await user.click(blueprintRef);
    // Preview panel updates
    expect(screen.getByTestId('writing-studio-reference-preview')).toBeInTheDocument();
    // Blueprint section modal must NOT be triggered from Writing Studio
    expect(screen.queryByTestId('blueprint-section-modal')).not.toBeInTheDocument();
    // No save action
    expect(screen.queryByRole('button', { name: /Save/i })).not.toBeInTheDocument();
  });

  it('Planning references in the right pane show read-only preview — no planning edit form', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    const planningRef = await screen.findByTestId('reference-item-chapter-packet:CHPK-1');
    await user.click(planningRef);
    expect(screen.getByTestId('writing-studio-reference-preview')).toBeInTheDocument();
    // Planning edit fields must NOT appear
    expect(screen.queryByLabelText('Planning Notes')).not.toBeInTheDocument();
    expect(screen.queryByLabelText('POV')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Planning Document/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Planning Material/i })).not.toBeInTheDocument();
  });

  it('chapter packet reference in right pane shows read-only — not the Planning Studio edit form', async () => {
    const user = userEvent.setup();
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    const packetRef = await screen.findByTestId('reference-item-chapter-packet:CHPK-1');
    await user.click(packetRef);
    expect(screen.getByTestId('writing-studio-reference-preview')).toBeInTheDocument();
    // Planning Studio's packet editor fields must NOT appear here
    expect(screen.queryByLabelText('Packet Title')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Chapter Packet/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Save Planning Material/i })).not.toBeInTheDocument();
  });
});
