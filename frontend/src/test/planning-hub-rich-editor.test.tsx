import { beforeAll, describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';

const EMPTY_DOM_RECT = {
  x: 0,
  y: 0,
  top: 0,
  left: 0,
  bottom: 0,
  right: 0,
  width: 0,
  height: 0,
  toJSON: () => ({}),
} satisfies DOMRect;

beforeAll(() => {
  if (!Range.prototype.getBoundingClientRect) {
    Object.defineProperty(Range.prototype, 'getBoundingClientRect', {
      configurable: true,
      value: () => EMPTY_DOM_RECT,
    });
  }

  if (!Range.prototype.getClientRects) {
    Object.defineProperty(Range.prototype, 'getClientRects', {
      configurable: true,
      value: () => [],
    });
  }

  if (!HTMLElement.prototype.scrollIntoView) {
    Object.defineProperty(HTMLElement.prototype, 'scrollIntoView', {
      configurable: true,
      value: () => {},
    });
  }
});

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-1', type: 'novel_spec', lock_status: 'locked', revision_count: 1 }],
  }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    sequence_notes: '',
    planning_notes: '',
    rows: [
      {
        id: 'ROW-1',
        order: 1,
        spec_id: 'SPEC-1',
        chapter_number: 1,
        title: 'Opening Move',
        structure_role: 'Act I',
        pov: 'Maya',
        target_words: 2500,
        status: 'planned',
        notes: 'Legacy scene drafting note.',
      },
      {
        id: 'ROW-2',
        order: 2,
        spec_id: 'SPEC-1',
        chapter_number: 2,
        title: 'Audit Pressure',
        structure_role: 'Act I escalation',
        pov: 'Jonah',
        target_words: 2700,
        status: 'planned',
        notes: 'Second scene planning note.',
      },
    ],
  }),
  getChapterPackets: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    packets: [
      {
        artifact_id: 'CHPK-1',
        packet_id: 'CHPK-1',
        chapter_id: 'CH-1',
        chapter_number: 1,
        title: 'Opening Move',
        queue_state: 'planned',
        approval_status: 'pending',
        spec_id: 'SPEC-1',
        spec_revision_id: 'SPEC-1',
        planning_row_id: 'ROW-1',
        planning_snapshot: {
          planning_notes: 'Legacy chapter drafting note.',
          summary: '<p>Summary <strong>markup</strong>.</p>',
          continuity_focus: '<p>Protect <em>Maya</em> during the breach.</p>',
          risk_watch: '<p>Escalate the <strong>public hearing</strong> risk.</p>',
        },
        trace_metadata: {},
        manuscript_html: '<p>Draft</p>',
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
      {
        artifact_id: 'CHPK-2',
        packet_id: 'CHPK-2',
        chapter_id: 'CH-2',
        chapter_number: 2,
        title: 'Audit Pressure',
        queue_state: 'planned',
        approval_status: 'pending',
        spec_id: 'SPEC-1',
        spec_revision_id: 'SPEC-1',
        planning_row_id: 'ROW-2',
        planning_snapshot: {
          planning_notes: 'Second chapter note.',
          summary: '<p>Follow-up <strong>packet</strong> context.</p>',
        },
        trace_metadata: {},
        manuscript_html: '<p>Draft</p>',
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
    release_state: { ready: false, approved_count: 0, total_count: 2, blockers: [] },
  }),
  getPlanningStaleQueue: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', count: 0, chapters: [] }),
  getRefreshPreflight: vi.fn().mockResolvedValue({ requires_manual_edit_loss_warning: false, reason: 'n/a', project_id: 'PROJ-001', chapter_id: 'CH-1', packet_id: 'CHPK-1', manual_word_count: 0 }),
  composeChapter: vi.fn(),
  refreshChapter: vi.fn(),
  getChapterComposeRun: vi.fn(),
  getChapterRefreshRun: vi.fn(),
  updatePlanningRow: vi.fn().mockResolvedValue({ ok: true }),
  updateChapterPacketPlanning: vi.fn().mockResolvedValue({ ok: true }),
  updatePlanningDocumentNotes: vi.fn().mockResolvedValue({ ok: true }),
  bootstrapChapterPackets: vi.fn().mockResolvedValue({ ok: true }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({ isSpecLocked: true }),
}));

function getEditorSurface(label: 'Scene Drafting Notes' | 'Chapter Drafting Notes') {
  return screen.getByLabelText(label);
}

describe('Planning Studio rich editor integration', () => {
  it('hydrates legacy plaintext scene notes into the live editor and resets unsaved state across scene switches', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-scene-card:ROW-1'));
    const sceneEditor = getEditorSurface('Scene Drafting Notes');
    expect(sceneEditor).toHaveTextContent('Legacy scene drafting note.');

    await user.click(sceneEditor);
    await user.keyboard(' Unsaved change');
    expect(sceneEditor).toHaveTextContent('Legacy scene drafting note.');
    expect(sceneEditor).toHaveTextContent('Unsaved change');

    await user.click(screen.getByTestId('planning-document-item-scene-card:ROW-2'));
    const secondSceneEditor = getEditorSurface('Scene Drafting Notes');
    expect(secondSceneEditor).toHaveTextContent('Second scene planning note.');
    expect(secondSceneEditor).not.toHaveTextContent('Unsaved change');

    await user.click(screen.getByTestId('planning-document-item-scene-card:ROW-1'));
    const firstSceneEditorReloaded = getEditorSurface('Scene Drafting Notes');
    expect(firstSceneEditorReloaded).toHaveTextContent('Legacy scene drafting note.');
    expect(firstSceneEditorReloaded).not.toHaveTextContent('Unsaved change');
  });

  it('hydrates legacy plaintext chapter notes into the live editor, resets packet state on switch, and strips HTML from sidebar context', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);

    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-1'));
    const chapterEditor = getEditorSurface('Chapter Drafting Notes');
    expect(chapterEditor).toHaveTextContent('Legacy chapter drafting note.');

    const sidebar = screen.getByLabelText('Chapter Packet context');
    expect(sidebar).toHaveTextContent('Chapter brief: Summary markup.');
    expect(sidebar).toHaveTextContent('Continuity watch: Protect Maya during the breach.');
    expect(sidebar).toHaveTextContent('Revision watch: Escalate the public hearing risk.');
    expect(sidebar).not.toHaveTextContent('<p>');
    expect(sidebar).not.toHaveTextContent('<strong>');
    expect(sidebar).not.toHaveTextContent('<em>');

    await user.click(chapterEditor);
    await user.keyboard(' Unsaved packet');
    expect(chapterEditor).toHaveTextContent('Legacy chapter drafting note.');
    expect(chapterEditor).toHaveTextContent('Unsaved packet');

    await user.click(screen.getByTestId('planning-document-item-chapter-packet:CHPK-2'));
    const secondChapterEditor = getEditorSurface('Chapter Drafting Notes');
    expect(secondChapterEditor).toHaveTextContent('Second chapter note.');
    expect(secondChapterEditor).not.toHaveTextContent('Unsaved packet');

    await user.click(screen.getByTestId('planning-document-item-chapter-packet:CHPK-1'));
    const firstChapterEditorReloaded = getEditorSurface('Chapter Drafting Notes');
    expect(firstChapterEditorReloaded).toHaveTextContent('Legacy chapter drafting note.');
    expect(firstChapterEditorReloaded).not.toHaveTextContent('Unsaved packet');
  });
});
