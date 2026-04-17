import { describe, expect, it } from 'vitest';
import { buildSeedIdea, normalizeStructureModelId, sessionToRunDetail } from '../utils/goldenPath';
import { isNovelSpecArtifact } from '../utils/artifacts';
import type { GoldenPathRunDetail } from '../types/api';

function makeSession(overrides: Partial<GoldenPathRunDetail> = {}): GoldenPathRunDetail {
  return {
    run_id: 'GPRUN-001',
    status: 'completed',
    created_at: '2026-01-01',
    updated_at: '2026-01-01',
    input: {},
    stages: [
      { stage: 'concept_evaluation', status: 'success', artifact_ids: ['CPT-001'], summary: 'done', duration_ms: 1200 },
      { stage: 'drafting', status: 'success', artifact_ids: ['MANU-001'], summary: 'drafted', duration_ms: 5400 },
    ],
    concept_candidates: [],
    auto_selected_concept_id: 'CPT-001',
    selected_concept_id: 'CPT-001',
    artifact_ids: ['CPT-001', 'MANU-001'],
    spec_id: 'SPEC-001',
    spec_locked: true,
    qa_passed: true,
    revision_applied: false,
    error: null,
    success: true,
    ...overrides,
  };
}

describe('golden path helper utilities', () => {
  it('builds a seed idea from non-empty launch inputs', () => {
    const seedIdea = buildSeedIdea({
      projectName: 'Signal Fire',
      genre: 'Speculative Thriller',
      themes: 'memory and loss',
      seed: 'A cartographer finds maps that predict disasters',
      chapterCount: 6,
      useAiDrafting: true,
      structureModelId: '',
      structureModelLabel: '',
      wordCount: null,
    });

    expect(seedIdea).toBe(
      'A cartographer finds maps that predict disasters. memory and loss. Speculative Thriller. Signal Fire',
    );
  });

  it('falls back to the project name when optional launch fields are empty', () => {
    const seedIdea = buildSeedIdea({
      projectName: 'Signal Fire',
      genre: '',
      themes: '',
      seed: '',
      chapterCount: 6,
      useAiDrafting: true,
      structureModelId: '',
      structureModelLabel: '',
      wordCount: null,
    });

    expect(seedIdea).toBe('Signal Fire');
  });

  it('includes structure model label in seed idea when provided', () => {
    const seedIdea = buildSeedIdea({
      projectName: 'Signal Fire',
      genre: 'Thriller',
      themes: '',
      seed: 'A cartographer discovers predictive maps',
      chapterCount: 12,
      useAiDrafting: true,
      structureModelId: 'hero_journey',
      structureModelLabel: "Hero's Journey",
      wordCount: 80000,
    });

    expect(seedIdea).toBe(
      "A cartographer discovers predictive maps. Structure: Hero's Journey. Thriller. Signal Fire",
    );
  });

  it('normalizes legacy structure labels and aliases into governed IDs', () => {
    expect(normalizeStructureModelId('save-the-cat')).toBe('save_the_cat');
    expect(normalizeStructureModelId('Three-Act Structure')).toBe('custom');
    expect(normalizeStructureModelId('Snowflake Method')).toBe('snowflake_progression');
    expect(normalizeStructureModelId("Hero's Journey")).toBe('hero_journey');
    expect(normalizeStructureModelId('Hero’s Journey')).toBe('hero_journey');
    expect(normalizeStructureModelId('heros journey')).toBe('hero_journey');
  });

  it('normalizes direct governed IDs without governed options', () => {
    expect(normalizeStructureModelId('chapter_24')).toBe('chapter_24');
    expect(normalizeStructureModelId('save_the_cat')).toBe('save_the_cat');
  });

  it('prefers governed option labels when normalizing current surface values', () => {
    expect(
      normalizeStructureModelId('24-Chapter / 25-Beat Commercial Spine', [
        { id: 'chapter_24', label: '24-Chapter / 25-Beat Commercial Spine' },
      ]),
    ).toBe('chapter_24');
  });

  it('maps a golden path session to run detail status and artifacts', () => {
    const detail = sessionToRunDetail({
      run_id: 'GPRUN-001',
      status: 'failed',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [
        { stage: 'concept_evaluation', status: 'success', artifact_ids: ['CPT-001'], summary: 'done' },
      ],
      concept_candidates: [],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: null,
      artifact_ids: ['CPT-001'],
      spec_id: null,
      spec_locked: false,
      qa_passed: null,
      revision_applied: false,
      error: 'Boom',
      success: false,
    });

    expect(detail?.checkpoint.status).toBe('failed');
    expect(detail?.artifacts).toEqual(['CPT-001']);
    expect(detail?.issues[0]?.description).toBe('Boom');
  });

  it('detects novel spec artifacts from metadata or story architecture', () => {
    expect(
      isNovelSpecArtifact({
        metadata: { type: 'novel_spec' },
      }),
    ).toBe(true);
    expect(
      isNovelSpecArtifact({
        metadata: { type: 'other' },
        story_architecture: {},
      }),
    ).toBe(true);
    expect(
      isNovelSpecArtifact({
        metadata: { type: 'other' },
        story_architecture: null,
      }),
    ).toBe(false);
  });

  it('preserves qa_passed in the converted RunDetail checkpoint', () => {
    const detail = sessionToRunDetail(makeSession({ qa_passed: true }));
    expect(detail?.checkpoint.qa_passed).toBe(true);

    const failedQA = sessionToRunDetail(makeSession({ qa_passed: false }));
    expect(failedQA?.checkpoint.qa_passed).toBe(false);

    const nullQA = sessionToRunDetail(makeSession({ qa_passed: null }));
    expect(nullQA?.checkpoint.qa_passed).toBeNull();
  });

  it('preserves duration_ms in timeline entries', () => {
    const detail = sessionToRunDetail(makeSession());
    expect(detail?.timeline[0]).toMatchObject({ step: 'concept_evaluation', status: 'completed', duration_ms: 1200 });
    expect(detail?.timeline[1]).toMatchObject({ step: 'drafting', status: 'completed', duration_ms: 5400 });
  });

  it('completed run renders completed status, not unknown', () => {
    const detail = sessionToRunDetail(makeSession({ status: 'completed' }));
    expect(detail?.checkpoint.status).toBe('completed');
    expect(detail?.checkpoint.status).not.toBe('unknown');
  });

  it('stage statuses are coherent between timeline and graph nodes', () => {
    const detail = sessionToRunDetail(makeSession());
    for (let i = 0; i < detail!.timeline.length; i++) {
      expect(detail!.timeline[i].status).toBe(detail!.graph.nodes[i].status);
    }
  });

  it('graph nodes carry real token/cost from stage data, not fabricated zeros', () => {
    const sessionWithMetrics = makeSession({
      stages: [
        { stage: 'concept_evaluation', status: 'success', artifact_ids: [], summary: 'done', token_usage: 1500, cost: 0.003 },
        { stage: 'drafting', status: 'success', artifact_ids: [], summary: 'drafted', token_usage: null, cost: null },
      ],
    });
    const detail = sessionToRunDetail(sessionWithMetrics);
    expect(detail?.graph.nodes[0].tokens).toBe(1500);
    expect(detail?.graph.nodes[0].cost).toBe(0.003);
    // When metrics are absent they must be null, not fabricated zeros
    expect(detail?.graph.nodes[1].tokens).toBeNull();
    expect(detail?.graph.nodes[1].cost).toBeNull();
  });
});
