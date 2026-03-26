import { describe, expect, it } from 'vitest';
import { buildSeedIdea, sessionToRunDetail } from '../pages/GoldenPathPage';
import { isNovelSpecArtifact } from '../utils/artifacts';

describe('golden path helper utilities', () => {
  it('builds a seed idea from non-empty launch inputs', () => {
    const seedIdea = buildSeedIdea({
      projectName: 'Archive Siege',
      genre: 'Speculative Thriller',
      themes: 'memory markets',
      seed: 'History is being rewritten in real time',
      chapterCount: 6,
    });

    expect(seedIdea).toBe(
      'History is being rewritten in real time. memory markets. Speculative Thriller. Archive Siege',
    );
  });

  it('falls back to the project name when optional launch fields are empty', () => {
    const seedIdea = buildSeedIdea({
      projectName: 'Archive Siege',
      genre: '',
      themes: '',
      seed: '',
      chapterCount: 6,
    });

    expect(seedIdea).toBe('Archive Siege');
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
});
