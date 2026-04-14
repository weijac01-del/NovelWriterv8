import { describe, expect, it } from 'vitest';
import {
  buildBlueprintSectionReferences,
  buildPlanningDocumentReferences,
} from '../utils/workstationReferences';
import type { ChapterPacket, PlanningGridResponse, PlanningRow } from '../types/api';

const planningRows: PlanningRow[] = [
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
    notes: 'Introduce the breach.',
  },
];

const chapterPackets: ChapterPacket[] = [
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
    planning_snapshot: { summary: 'Packet summary', planning_notes: 'Packet planning notes' },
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
] as ChapterPacket[];

describe('workstationReferences', () => {
  it('builds blueprint section references from spec fields and child docs', () => {
    const refs = buildBlueprintSectionReferences({
      specDetail: {
        title: 'Archive Siege',
        genre: 'Thriller',
        premise: 'A city archive is weaponized.',
        tone: 'Pressured',
      },
      childDocsByType: new Map([
        ['story_structure', { act_summaries: ['Act I setup'], midpoint_turn: 'The reveal' }],
      ]),
    });

    expect(refs[0]).toMatchObject({
      id: 'blueprint:premise_positioning',
      collection: 'blueprint',
      readOnly: true,
    });
    expect(refs.some((ref) => ref.label === 'Story Structure')).toBe(true);
  });

  it('builds planning references from scene cards and chapter packets', () => {
    const refs = buildPlanningDocumentReferences({
      planning: {
        project_id: 'PROJ-001',
        spec_id: 'SPEC-1',
        rows: planningRows,
        canonical_order: ['ROW-1'],
        reorder_enabled: true,
        sequence_notes: 'Check reveal order.',
        planning_notes: 'Keep chapter prep lean.',
      } as PlanningGridResponse,
      packets: chapterPackets,
    });

    expect(refs.map((ref) => ref.id)).toEqual([
      'chapter-packet:CHPK-1',
      'sequence-notes',
      'planning-notes',
    ]);
    expect(refs[0].subtitle).toContain('includes scene card context');
    expect(refs[0].preview).toContain('Packet planning notes');
    expect(refs[0].preview).toContain('Scene Card Context');
    expect(refs[1].label).toBe('Sequence Notes');
    expect(refs[1].subtitle).toContain('Planning Studio');
    expect(refs[2].subtitle).toContain('Planning Studio');
    expect(refs.every((ref) => ref.readOnly)).toBe(true);
  });
});
