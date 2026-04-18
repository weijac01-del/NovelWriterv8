import { describe, expect, it } from 'vitest';
import { buildPlanningDocumentItems } from '../config/planningDocuments';
import type { ChapterPacket, PlanningGridResponse } from '../types/api';

function buildPacket(overrides: Partial<ChapterPacket> = {}): ChapterPacket {
  return {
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
    planning_snapshot: {},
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
    ...overrides,
  };
}

function buildPlanning(overrides: Partial<PlanningGridResponse> = {}): PlanningGridResponse {
  return {
    project_id: 'PROJ-1',
    spec_id: 'SPEC-1',
    rows: [],
    canonical_order: [],
    reorder_enabled: true,
    ...overrides,
  };
}

describe('Planning document completion', () => {
  it('keeps Sequence Notes and Planning Notes in progress until they carry purposeful planning logic', () => {
    const partialItems = buildPlanningDocumentItems(
      buildPlanning({
        sequence_notes: 'Maybe move this later.',
        planning_notes: 'Need more prep.',
      }),
      [],
    );

    const completeItems = buildPlanningDocumentItems(
      buildPlanning({
        sequence_notes:
          'Move the council reveal after the breach chapter so the pacing escalates before the institutional conspiracy becomes explicit.',
        planning_notes:
          'Draft Chapter 4 only after the packet brief confirms the breach evidence, because that chapter must pay off the archive continuity rule cleanly.',
      }),
      [],
    );

    expect(partialItems.find((item) => item.kind === 'sequence_notes')?.completionState).toBe('in_progress');
    expect(partialItems.find((item) => item.kind === 'planning_notes')?.completionState).toBe('in_progress');
    expect(completeItems.find((item) => item.kind === 'sequence_notes')?.completionState).toBe('complete');
    expect(completeItems.find((item) => item.kind === 'planning_notes')?.completionState).toBe('complete');
  });

  it('treats Chapter Packets as complete only when they are genuinely draft-ready', () => {
    const items = buildPlanningDocumentItems(
      buildPlanning(),
      [
        buildPacket({
          packet_id: 'CHPK-IN-PROGRESS',
          artifact_id: 'CHPK-IN-PROGRESS',
          title: 'Opening Move',
          planning_snapshot: { planning_notes: 'Need notes.' },
        }),
        buildPacket({
          packet_id: 'CHPK-COMPLETE',
          artifact_id: 'CHPK-COMPLETE',
          title: 'Opening Move',
          queue_state: 'ready_to_draft',
          planning_snapshot: {
            summary: 'Maya discovers the archive breach and realizes the city is rewriting evidence in real time.',
            planning_notes:
              'Draft from Maya’s close POV, keep the breach evidence visible, and land the scene on the reveal that the council already knows.',
          },
        }),
      ],
    );

    expect(items.find((item) => item.id === 'chapter-packet:CHPK-IN-PROGRESS')?.completionState).toBe('in_progress');
    expect(items.find((item) => item.id === 'chapter-packet:CHPK-COMPLETE')?.completionState).toBe('complete');
  });

  it('does not mark Chapter Packets complete when queue state has not moved toward drafting', () => {
    const items = buildPlanningDocumentItems(
      buildPlanning(),
      [
        buildPacket({
          packet_id: 'CHPK-PLANNED',
          artifact_id: 'CHPK-PLANNED',
          queue_state: 'planned',
          planning_snapshot: {
            summary: 'Maya discovers the breach and aligns the chapter objective.',
            planning_notes:
              'Draft the chapter from Maya POV, preserve continuity dependencies, and hand off the reveal to the next packet.',
          },
        }),
      ],
    );

    expect(items.find((item) => item.id === 'chapter-packet:CHPK-PLANNED')?.completionState).toBe('in_progress');
  });

  it('requires scene purpose before a Scene Card is complete', () => {
    const items = buildPlanningDocumentItems(
      buildPlanning({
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
            notes: 'Intro scene.',
          },
          {
            id: 'ROW-2',
            order: 2,
            spec_id: 'SPEC-1',
            chapter_number: 2,
            title: 'Audit Pressure',
            structure_role: 'Act I escalation',
            pov: 'Maya',
            target_words: 2600,
            status: 'planned',
            notes:
              'Show Maya losing control of the audit trail, escalate the pacing, and pivot into the reveal that the archive is deliberately misfiling the dead.',
          },
        ],
        canonical_order: ['ROW-1', 'ROW-2'],
      }),
      [],
    );

    expect(items.find((item) => item.id === 'scene-card:ROW-1')?.completionState).toBe('in_progress');
    expect(items.find((item) => item.id === 'scene-card:ROW-2')?.completionState).toBe('complete');
  });

  it('evaluates stored rich-text drafting notes by their plain-text content', () => {
    const items = buildPlanningDocumentItems(
      buildPlanning({
        rows: [
          {
            id: 'ROW-HTML',
            order: 1,
            spec_id: 'SPEC-1',
            chapter_number: 1,
            title: 'Opening Move',
            structure_role: 'Act I',
            pov: 'Maya',
            target_words: 2500,
            status: 'planned',
            notes: '<p>Show Maya losing control of the audit trail and make the breach evidence impossible to ignore.</p>',
          },
        ],
        canonical_order: ['ROW-HTML'],
      }),
      [
        buildPacket({
          packet_id: 'CHPK-HTML',
          artifact_id: 'CHPK-HTML',
          title: 'Opening Move',
          queue_state: 'ready_to_draft',
          planning_snapshot: {
            summary: '<p>Maya discovers the breach and realizes the council already knows.</p>',
            planning_notes: '<p>Draft from Maya’s close POV and keep the breach evidence visible on the page.</p>',
          },
        }),
      ],
    );

    expect(items.find((item) => item.id === 'scene-card:ROW-HTML')?.completionState).toBe('complete');
    expect(items.find((item) => item.id === 'chapter-packet:CHPK-HTML')?.completionState).toBe('complete');
    expect(items.find((item) => item.id === 'scene-card:ROW-HTML')?.description).toBe(
      'Show Maya losing control of the audit trail and make the breach evidence impossible to ignore.',
    );
    expect(items.find((item) => item.id === 'chapter-packet:CHPK-HTML')?.description).toBe(
      'Draft from Maya’s close POV and keep the breach evidence visible on the page.',
    );
  });

  it('keeps singleton note documents bounded until they contain multi-step operational planning content', () => {
    const items = buildPlanningDocumentItems(
      buildPlanning({
        sequence_notes: 'Maybe adjust pacing.',
        planning_notes: 'Draft chapter 5.',
      }),
      [],
    );

    expect(items.find((item) => item.kind === 'sequence_notes')?.completionState).toBe('in_progress');
    expect(items.find((item) => item.kind === 'planning_notes')?.completionState).toBe('in_progress');
  });
});
