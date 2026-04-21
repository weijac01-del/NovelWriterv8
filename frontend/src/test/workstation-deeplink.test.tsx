import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({ artifact: { title: 'Archive Siege' } }),
  getChapterPackets: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-001',
    packets: [
      {
        artifact_id: 'CHD-ART-1',
        packet_id: 'CHPK-1',
        chapter_id: 'CH-1',
        chapter_number: 1,
        title: 'Opening Move',
        queue_state: 'planned',
        approval_status: 'pending',
        spec_id: 'SPEC-001',
        spec_revision_id: 'SPEC-001',
        planning_row_id: 'ROW-1',
        planning_snapshot: { summary: '', planning_notes: '' },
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
    chapters: [
      {
        chapter_id: 'CH-1',
        packet_id: 'CHPK-1',
        chapter_number: 1,
        title: 'Opening Move',
        prose: '<p>Chapter one prose.</p>',
        active_version_id: null,
        versions: [],
        chapter_state: 'fresh',
      },
    ],
  }),
  getPlanningStudioChapterStaleState: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    state: 'fresh',
    active_version: { version_id: null, source: 'manual_authoring', freshness_state: 'fresh' },
    changes: [],
  }),
  getWritingStudioProvenanceSummary: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    chapter_id: 'CH-1',
    packet_id: 'CHPK-1',
    active_version_id: null,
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
  getPlanningGrid: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', spec_id: 'SPEC-001', rows: [] }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [{ document_type: 'story_structure', act_summaries: ['Act I'] }], total: 1 }),
  revertWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
  saveWritingStudioChapter: vi.fn().mockResolvedValue({ ok: true }),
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
  TiptapManuscriptEditor: ({ content }: { content: string }) => <div data-testid="tiptap-editor">{content}</div>,
}));

describe('Writing Studio deep-link behavior', () => {
  beforeEach(() => vi.clearAllMocks());

  it('opens the intended chapter editor from chapter_id deep-link', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?chapter_id=CH-1');

    expect(await screen.findByTestId('writing-studio-chapter-editor')).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-deeplink-error')).not.toBeInTheDocument();
  });

  it('opens the intended chapter editor from packet_id deep-link', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?packet_id=CHPK-1');

    expect(await screen.findByTestId('writing-studio-chapter-editor')).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-deeplink-error')).not.toBeInTheDocument();
  });

  it('opens the intended chapter editor from artifact_id deep-link', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?artifact_id=CHD-ART-1');

    expect(await screen.findByTestId('writing-studio-chapter-editor')).toBeInTheDocument();
    expect(screen.queryByTestId('writing-studio-deeplink-error')).not.toBeInTheDocument();
  });

  it('shows visible failure when deep-link id cannot be resolved', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?chapter_id=CH-DOES-NOT-EXIST');

    await waitFor(() => expect(screen.getByTestId('writing-studio-deeplink-error')).toBeInTheDocument());
    expect(screen.getByText(/could not resolve chapter_id/i)).toBeInTheDocument();
    expect(screen.getByTestId('writing-studio-chapter-list')).toBeInTheDocument();
  });
});
