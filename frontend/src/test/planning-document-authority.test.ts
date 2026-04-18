import { describe, expect, it } from 'vitest';
import {
  buildChapterPacketWritablePatch,
  buildPlanningDocumentIdentity,
  buildPlanningNotesWritablePatch,
  buildSceneCardWritablePatch,
  planningDocumentAuthority,
} from '../planning/authority';
import type { ChapterPacket, PlanningRow } from '../types/api';

function sampleRow(overrides: Partial<PlanningRow> = {}): PlanningRow {
  return {
    id: 'ROW-1',
    order: 1,
    spec_id: 'SPEC-1',
    chapter_number: 1,
    title: 'Row',
    structure_role: 'Setup',
    pov: 'Maya',
    target_words: 1200,
    status: 'planned',
    notes: '<p>Scene notes.</p>',
    ...overrides,
  };
}

function samplePacket(overrides: Partial<ChapterPacket> = {}): ChapterPacket {
  return {
    artifact_id: 'ART-1',
    packet_id: 'PKT-1',
    chapter_id: 'CH-1',
    chapter_number: 1,
    title: 'Packet',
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
    regeneration_budget: 0,
    regeneration_used: 0,
    state_history: [],
    checkpoint_id: 'draft',
    release_ready: false,
    release_blockers: [],
    ...overrides,
  };
}

describe('planning document identity authority', () => {
  it('fails_closed_when_record_backed_target_ids_are_missing_or_blank', () => {
    expect(() => buildPlanningDocumentIdentity({ kind: 'chapter_packet' })).toThrow(/requires a non-empty targetId/);
    expect(() => buildPlanningDocumentIdentity({ kind: 'chapter_packet', targetId: '' })).toThrow(/requires a non-empty targetId/);
    expect(() => buildPlanningDocumentIdentity({ kind: 'scene_card', targetId: '   ' })).toThrow(/requires a non-empty targetId/);
  });

  it('builds_valid_record_backed_selection_ids_when_target_id_exists', () => {
    expect(buildPlanningDocumentIdentity({ kind: 'chapter_packet', targetId: 'PKT-9' })).toEqual({
      kind: 'chapter_packet',
      targetId: 'PKT-9',
      uiSelectionId: 'chapter-packet:PKT-9',
    });
    expect(buildPlanningDocumentIdentity({ kind: 'scene_card', targetId: 'ROW-9' })).toEqual({
      kind: 'scene_card',
      targetId: 'ROW-9',
      uiSelectionId: 'scene-card:ROW-9',
    });
  });
});

describe('planning writable authority', () => {
  it('keeps_chapter_packet_writable_fields_in_canonical_snake_case', () => {
    expect(planningDocumentAuthority.chapter_packet.liveWritableFields).toEqual(['title', 'planning_notes']);
  });

  it('builds_scene_card_patch_from_authoritative_writable_field_contract', () => {
    const patch = buildSceneCardWritablePatch(sampleRow(), {
      title: 'Updated scene',
      pov: 'Jonah',
      structure_role: 'Escalation',
      target_words: '1800',
      notes: '<p>Updated scene notes.</p>',
      ignored_field: 'drop me',
    });

    expect(patch).toEqual({
      title: 'Updated scene',
      pov: 'Jonah',
      structure_role: 'Escalation',
      target_words: 1800,
      notes: '<p>Updated scene notes.</p>',
    });
    expect(patch).not.toHaveProperty('ignored_field');
  });

  it('builds_chapter_packet_patch_from_authoritative_writable_field_contract', () => {
    const patch = buildChapterPacketWritablePatch(samplePacket(), {
      title: 'Updated packet',
      planning_notes: '<p>Packet note</p>',
      planningNotes: 'legacy key should be ignored',
    });

    expect(patch).toEqual({
      title: 'Updated packet',
      planning_notes: '<p>Packet note</p>',
    });
    expect(patch).not.toHaveProperty('planningNotes');
  });

  it('builds_notes_patch_from_authoritative_writable_field_contract', () => {
    expect(buildPlanningNotesWritablePatch('sequence_notes', { notes: 'A', extra: 'drop' })).toEqual({ notes: 'A' });
    expect(buildPlanningNotesWritablePatch('planning_notes', { notes: '' })).toEqual({ notes: null });
  });
});
