import { describe, expect, it } from 'vitest';
import { buildPlanningDocumentItems } from '../config/planningDocuments';
import {
  buildChapterPacketPlanningPayload,
  buildPlanningDocumentIdentity,
  buildPlanningNotesPayload,
  buildSceneCardPlanningPayload,
  normalizeChapterPacketPlanningSnapshot,
} from '../planning/authority';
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
        notes: 'Introduce the breach and keep the scene pressure visible.',
      },
    ],
    canonical_order: ['ROW-1'],
    reorder_enabled: true,
    sequence_notes: 'Move the reveal after the breach chapter so the order escalates cleanly.',
    planning_notes: 'Draft only after the packet confirms the continuity evidence.',
    ...overrides,
  };
}

describe('Planning document authority', () => {
  it('builds canonical target identity per planning document kind from the live planning inventory', () => {
    const items = buildPlanningDocumentItems(
      buildPlanning(),
      [
        buildPacket({
          planning_snapshot: {
            planning_notes: 'Draft from Maya’s close POV.',
            summary: 'Maya discovers the breach and realizes the council already knows.',
          },
        }),
      ],
    );

    expect(items.find((item) => item.kind === 'scene_card')).toMatchObject({
      id: 'scene-card:ROW-1',
      identity: {
        kind: 'scene_card',
        targetId: 'ROW-1',
        uiSelectionId: 'scene-card:ROW-1',
        isSingleton: false,
        owningSavePath: 'PATCH /api/workstation/planning-grid/:rowId?project_id=:projectId',
      },
    });
    expect(items.find((item) => item.kind === 'chapter_packet')).toMatchObject({
      id: 'chapter-packet:CHPK-1',
      identity: {
        kind: 'chapter_packet',
        targetId: 'CHPK-1',
        uiSelectionId: 'chapter-packet:CHPK-1',
        isSingleton: false,
        owningSavePath: 'PATCH /api/workstation/chapter-packets/:packetRef/planning?project_id=:projectId',
      },
    });
    expect(items.find((item) => item.kind === 'sequence_notes')).toMatchObject({
      id: 'sequence-notes',
      identity: {
        kind: 'sequence_notes',
        targetId: 'sequence_notes',
        uiSelectionId: 'sequence-notes',
        isSingleton: true,
        owningSavePath: 'PATCH /api/workstation/planning-documents/sequence_notes?project_id=:projectId',
      },
    });
    expect(items.find((item) => item.kind === 'planning_notes')).toMatchObject({
      id: 'planning-notes',
      identity: {
        kind: 'planning_notes',
        targetId: 'planning_notes',
        uiSelectionId: 'planning-notes',
        isSingleton: true,
        owningSavePath: 'PATCH /api/workstation/planning-documents/planning_notes?project_id=:projectId',
      },
    });
  });

  it('keeps writable-field authority aligned with the live save payloads', () => {
    const items = buildPlanningDocumentItems(buildPlanning(), [buildPacket()]);
    const sceneCard = items.find((item) => item.kind === 'scene_card');
    const chapterPacket = items.find((item) => item.kind === 'chapter_packet');
    const sequenceNotes = items.find((item) => item.kind === 'sequence_notes');

    expect(sceneCard?.authority.liveWritableFields).toEqual([
      'title',
      'pov',
      'structure_role',
      'target_words',
      'notes',
    ]);
    expect(sceneCard?.authority.systemOwnedFields).toEqual([
      'id',
      'order',
      'spec_id',
      'chapter_number',
      'status',
    ]);
    expect(chapterPacket?.authority.liveWritableFields).toEqual(['title', 'planning_notes']);
    expect(chapterPacket?.authority.contextOwnedFields).toEqual([
      'summary',
      'continuity_focus',
      'risk_watch',
      'mode_metadata',
      'governance',
      'dependencies',
      'compiled_governing_snapshot',
      'runtime_controls_snapshot',
      'trace_metadata',
      'chapter_brief',
      'chapter_draft',
      'governing_matrix',
    ]);
    expect(sequenceNotes?.authority.liveWritableFields).toEqual(['notes']);
    expect(sequenceNotes?.authority.semanticPosture).toContain('Singleton');
    expect(sequenceNotes?.authority.liveWritableSurfaceSummary).toContain('Single notes body only');
    const planningNotes = items.find((item) => item.kind === 'planning_notes');
    expect(planningNotes?.authority.liveWritableFields).toEqual(['notes']);
    expect(planningNotes?.authority.semanticPosture).toContain('Singleton');
    expect(planningNotes?.authority.liveWritableSurfaceSummary).toContain('not a generic project log');

    expect(buildSceneCardPlanningPayload({
      title: 'Opening Move',
      pov: 'Maya',
      structure_role: 'Act I',
      target_words: '2500',
      notes: '<p>Introduce the breach.</p>',
    })).toEqual({
      title: 'Opening Move',
      pov: 'Maya',
      structure_role: 'Act I',
      target_words: 2500,
      notes: '<p>Introduce the breach.</p>',
    });
    expect(buildChapterPacketPlanningPayload({
      title: 'Opening Move',
      planning_notes: '<p>Draft from Maya’s close POV.</p>',
    })).toEqual({
      title: 'Opening Move',
      planning_notes: '<p>Draft from Maya’s close POV.</p>',
    });
    expect(buildPlanningNotesPayload({ notes: 'Keep the transition explicit.' })).toEqual({
      notes: 'Keep the transition explicit.',
    });
  });

  it('normalizes chapter packet planning snapshot truth to the live Planning Studio surface', () => {
    const snapshot = normalizeChapterPacketPlanningSnapshot({
      planning_notes: '<p>Draft from Maya’s close POV.</p>',
      summary: '<p>Maya discovers the breach.</p>',
      continuity_focus: '<p>Protect the audit ledger.</p>',
      risk_watch: '<p>Escalate the public hearing risk.</p>',
      packet_outline: 'future-only',
      target_words: 2500,
    });

    expect(snapshot).toEqual({
      planning_notes: '<p>Draft from Maya’s close POV.</p>',
      summary: '<p>Maya discovers the breach.</p>',
      continuity_focus: '<p>Protect the audit ledger.</p>',
      risk_watch: '<p>Escalate the public hearing risk.</p>',
    });

    const items = buildPlanningDocumentItems(
      buildPlanning(),
      [buildPacket({ planning_snapshot: snapshot })],
    );
    const chapterPacket = items.find(
      (item): item is Extract<typeof items[number], { kind: 'chapter_packet' }> => item.kind === 'chapter_packet',
    );

    expect(chapterPacket?.planningSnapshot).toEqual(snapshot);
    expect(chapterPacket?.description).toBe('Draft from Maya’s close POV.');
    expect(chapterPacket?.authority.governedTemplateOnlyFieldGroups).toEqual([
      'Chapter Identity',
      'Chapter Movement',
      'Scene Plan',
      'Pressure and Drafting Handoff',
    ]);
    expect(chapterPacket?.authority.liveWritableSurfaceSummary).toContain('title and planning notes');
  });
});

describe('buildPlanningDocumentIdentity — fail-closed for record-backed kinds', () => {
  it('throws when chapter_packet targetId is empty string', () => {
    expect(() => buildPlanningDocumentIdentity('chapter_packet', '')).toThrow(
      /record-backed kind 'chapter_packet' requires a non-empty targetId/,
    );
  });

  it('throws when chapter_packet targetId is whitespace only', () => {
    expect(() => buildPlanningDocumentIdentity('chapter_packet', '   ')).toThrow(
      /record-backed kind 'chapter_packet' requires a non-empty targetId/,
    );
  });

  it('throws when scene_card targetId is empty string', () => {
    expect(() => buildPlanningDocumentIdentity('scene_card', '')).toThrow(
      /record-backed kind 'scene_card' requires a non-empty targetId/,
    );
  });

  it('throws when scene_card targetId is whitespace only', () => {
    expect(() => buildPlanningDocumentIdentity('scene_card', '   ')).toThrow(
      /record-backed kind 'scene_card' requires a non-empty targetId/,
    );
  });

  it('returns a valid identity for chapter_packet with a non-empty targetId', () => {
    const identity = buildPlanningDocumentIdentity('chapter_packet', 'CHPK-99');
    expect(identity.targetId).toBe('CHPK-99');
    expect(identity.uiSelectionId).toBe('chapter-packet:CHPK-99');
    expect(identity.isSingleton).toBe(false);
  });

  it('returns a valid identity for scene_card with a non-empty targetId', () => {
    const identity = buildPlanningDocumentIdentity('scene_card', 'ROW-99');
    expect(identity.targetId).toBe('ROW-99');
    expect(identity.uiSelectionId).toBe('scene-card:ROW-99');
    expect(identity.isSingleton).toBe(false);
  });

  it('returns singleton identity for sequence_notes without targetId', () => {
    const identity = buildPlanningDocumentIdentity('sequence_notes');
    expect(identity.targetId).toBe('sequence_notes');
    expect(identity.uiSelectionId).toBe('sequence-notes');
    expect(identity.isSingleton).toBe(true);
  });

  it('returns singleton identity for planning_notes without targetId', () => {
    const identity = buildPlanningDocumentIdentity('planning_notes');
    expect(identity.targetId).toBe('planning_notes');
    expect(identity.uiSelectionId).toBe('planning-notes');
    expect(identity.isSingleton).toBe(true);
  });
});
