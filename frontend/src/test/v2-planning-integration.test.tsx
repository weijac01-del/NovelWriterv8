/**
 * V2 Planning Studio integration tests — Wave 1 Chapter Packets.
 *
 * Tests that backend V2 helpers remain available while writer-facing
 * V2 import controls stay intentionally hidden in Planning Studio UI.
 */

import { describe, it, expect, vi } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';
import { plainTextToRichTextHtml, richTextToPlainText } from '../utils/richText';

function plainTextFromHtml(value: string): string {
  return richTextToPlainText(value);
}

function plainTextToHtml(value: string): string {
  return plainTextToRichTextHtml(value);
}

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: ({
    content,
    onChange,
    ariaLabel,
  }: {
    content: string;
    onChange: (value: string) => void;
    ariaLabel?: string;
  }) => (
    <textarea
      aria-label={ariaLabel ?? 'Rich text editor'}
      value={plainTextFromHtml(content)}
      onChange={(event) => onChange(plainTextToHtml(event.target.value))}
    />
  ),
}));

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
        title: 'The Opening',
        structure_role: 'Act I',
        pov: 'Maya',
        target_words: 2500,
        status: 'planned',
        notes: '',
      },
    ],
  }),
  getChapterPackets: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    packets: [
      {
        artifact_id: 'CHPK-001',
        packet_id: 'CHPK-001',
        chapter_id: 'CH-1',
        chapter_number: 1,
        title: 'The Opening',
        queue_state: 'planned',
        approval_status: 'pending',
        spec_id: 'SPEC-1',
        spec_revision_id: 'SPEC-1',
        planning_row_id: 'ROW-1',
        planning_snapshot: { planning_notes: 'Existing notes' },
        trace_metadata: {},
        manuscript_html: '',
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
  getPlanningStaleQueue: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', count: 0, chapters: [] }),
  getRefreshPreflight: vi.fn().mockResolvedValue({ requires_manual_edit_loss_warning: false, reason: 'n/a', project_id: 'PROJ-001', chapter_id: 'CH-1', packet_id: 'CHPK-001', manual_word_count: 0 }),
  composeChapter: vi.fn(),
  refreshChapter: vi.fn(),
  getChapterComposeRun: vi.fn(),
  getChapterRefreshRun: vi.fn(),
  updatePlanningRow: vi.fn().mockResolvedValue({ ok: true }),
  updateChapterPacketPlanning: vi.fn().mockResolvedValue({ ok: true }),
  updatePlanningDocumentNotes: vi.fn().mockResolvedValue({ ok: true }),
  bootstrapChapterPackets: vi.fn().mockResolvedValue({ ok: true }),
  v2ImportFile: vi.fn(),
  v2CommitImport: vi.fn(),
  v2GeneratePrompt: vi.fn(),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Test Project',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({ isSpecLocked: true }),
}));

describe('V2 Planning Studio integration — Wave 1 Chapter Packets', () => {
  it('does not show the Import from AI button in the chapter packet editor', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);
    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-001'));
    expect(screen.queryByTestId('v2-import-chapter-packet')).not.toBeInTheDocument();
  });

  it('does not show the Create Import Prompt button in the chapter packet editor', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);
    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-001'));
    expect(screen.queryByTestId('v2-generate-prompt')).not.toBeInTheDocument();
  });

  it('does not render the V2 import modal affordance in the chapter packet editor', async () => {
    const user = userEvent.setup();
    renderWithProviders(<PlanningHubPage />);
    await user.click(await screen.findByTestId('planning-document-item-chapter-packet:CHPK-001'));
    expect(screen.queryByText(/Import Planning Data/i)).not.toBeInTheDocument();
  });

  it('commit button is disabled for non-acceptable review artifacts', async () => {
    const { isCommitAllowed } = await import('../features/imports/v2/types');
    expect(isCommitAllowed('acceptable')).toBe(true);
    expect(isCommitAllowed('incomplete')).toBe(false);
    expect(isCommitAllowed('ambiguous')).toBe(false);
    expect(isCommitAllowed('malformed')).toBe(false);
  });

  it('post-commit planning_notes are coerced to rich-text before entering editor state', async () => {
    // synthesize_planning_notes produces plain text with newlines, not HTML.
    // coerceStoredRichText must convert it so the editor receives valid rich text.
    const { coerceStoredRichText } = await import('../utils/richText');

    // Typical plain-text output from synthesize_planning_notes
    const committedNotes = 'Chapter Job\nIntroduce the protagonist\n\nOpening State\nElena arrives';

    const coerced = coerceStoredRichText(committedNotes);

    // Must be wrapped in HTML — not left as raw plain text
    expect(coerced).toContain('<p>');
    expect(coerced).not.toBe(committedNotes);
  });
});
