import { describe, expect, it } from 'vitest';

import {
  buildReferenceArtifacts,
  dedupePlanningReferenceArtifacts,
  filterReferenceArtifacts,
  isBlueprintReferenceType,
  isChapterReferenceType,
  isPlanningReferenceType,
} from '../utils/workstationReferences';
import type { ArtifactSummary, WorkstationBinderNode } from '../types/api';

describe('buildReferenceArtifacts', () => {
  it('de-duplicates fallback binder nodes by artifact_id and preserves metadata.type', () => {
    const nodes: WorkstationBinderNode[] = [
      {
        id: 'n1',
        parent_id: null,
        title: 'Scene Plan A',
        kind: 'scene',
        status: 'ok',
        lock_status: 'unlocked',
        artifact_id: 'SCENES-000001',
        metadata: { type: 'scene_plan' },
      },
      {
        id: 'n2',
        parent_id: null,
        title: 'Scene Plan Duplicate',
        kind: 'scene',
        status: 'ok',
        lock_status: 'unlocked',
        artifact_id: 'SCENES-000001',
        metadata: { type: 'scene_plan' },
      },
      {
        id: 'n3',
        parent_id: null,
        title: 'Blueprint',
        kind: 'spec',
        status: 'ok',
        lock_status: 'locked',
        artifact_id: 'SPEC-000001',
        metadata: { type: 'novel_spec' },
      },
    ];

    const refs = buildReferenceArtifacts(undefined, nodes);
    expect(refs).toHaveLength(2);
    expect(refs.map((item) => item.artifact_id)).toEqual(['SCENES-000001', 'SPEC-000001']);
    expect(refs.find((item) => item.artifact_id === 'SCENES-000001')?.type).toBe('scene_plan');
    expect(refs.find((item) => item.artifact_id === 'SPEC-000001')?.type).toBe('novel_spec');
  });

  it('uses authoritative API artifact list when present', () => {
    const apiArtifacts: ArtifactSummary[] = [
      {
        artifact_id: 'CHAR-000001',
        type: 'character_summary',
        producer_step: 'planning',
        checkpoint_id: 'planning',
        lock_status: 'unlocked',
      },
    ];

    const refs = buildReferenceArtifacts(apiArtifacts, []);
    expect(refs).toEqual(apiArtifacts);
  });

  it('classifies planning, blueprint, and chapter reference types centrally', () => {
    expect(isPlanningReferenceType('story_structure')).toBe(true);
    expect(isPlanningReferenceType('beat_sheet')).toBe(true);
    expect(isPlanningReferenceType('scene_plan')).toBe(true);
    expect(isPlanningReferenceType('novel_spec')).toBe(false);

    expect(isBlueprintReferenceType('novel_spec')).toBe(true);
    expect(isBlueprintReferenceType('story_structure')).toBe(false);

    expect(isChapterReferenceType('chapter_draft')).toBe(true);
    expect(isChapterReferenceType('chapter_packet')).toBe(true);
    expect(isChapterReferenceType('scene_plan')).toBe(false);
  });

  it('prefers canonical planning child documents over duplicate legacy planning artifacts', () => {
    const refs: ArtifactSummary[] = [
      {
        artifact_id: 'BEAT-001',
        type: 'beat_sheet',
        producer_step: 'planning',
        checkpoint_id: 'planning',
        lock_status: 'locked',
      },
      {
        artifact_id: 'STRUCT-001',
        type: 'story_structure',
        producer_step: 'child-documents',
        checkpoint_id: 'planning',
        lock_status: 'locked',
      },
      {
        artifact_id: 'SCENE-001',
        type: 'scene_plan',
        producer_step: 'planning',
        checkpoint_id: 'planning',
        lock_status: 'unlocked',
      },
    ];

    expect(dedupePlanningReferenceArtifacts(refs).map((artifact) => artifact.artifact_id)).toEqual([
      'STRUCT-001',
      'SCENE-001',
    ]);
    expect(filterReferenceArtifacts(refs, 'planning').map((artifact) => artifact.type)).toEqual([
      'story_structure',
      'scene_plan',
    ]);
  });
});
