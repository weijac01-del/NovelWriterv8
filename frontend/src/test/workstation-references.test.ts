import { describe, expect, it } from 'vitest';

import { buildReferenceArtifacts } from '../utils/workstationReferences';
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
});
