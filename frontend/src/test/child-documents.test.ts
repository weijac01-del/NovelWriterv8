import { describe, expect, it } from 'vitest';
import { buildChildDocumentPayload, toChildDocumentEditorDraft } from '../utils/childDocuments';
import type { ChildDocumentType, ProjectRecord } from '../types/api';

const PROJECT: ProjectRecord = {
  project_id: 'PROJ-001',
  title: 'Test Project',
  status: 'draft',
  workflow_mode: 'hybrid',
  spec_id: 'SPEC-001',
  setup_context: {
    genre: 'Fantasy',
    premise: 'A hidden city wakes.',
    structure_model: 'Three-Act Structure',
    target_chapters: '24',
    target_word_count: '80000',
  },
  created_at: '2026-04-11T00:00:00Z',
  updated_at: '2026-04-11T00:00:00Z',
};

describe('child document payload adapters', () => {
  it('hydrates editor drafts from canonical project setup context', () => {
    expect(toChildDocumentEditorDraft('market_positioning', null, PROJECT)).toMatchObject({
      genre: 'Fantasy',
      promise_statement: 'A hidden city wakes.',
    });
    expect(toChildDocumentEditorDraft('chapter_outline_document', null, PROJECT)).toMatchObject({
      chapter_count: 24,
      target_word_count: 80000,
    });
  });

  it('builds a valid child-document envelope with normalized stable ids', () => {
    const payload = buildChildDocumentPayload({
      docType: 'character_document',
      projectRecord: PROJECT,
      parentBlueprintId: 'SPEC-001',
      draft: {
        characters: [{ character_id: 'char_temp', name: 'Mara', role: 'Lead', wants: '', needs: '', wound: '', arc: '' }],
        relationships: [{ relationship_id: 'rel_temp', character_ids: ['char_temp'], label: 'Alliance', dynamic: '', public_face: '', hidden_tension: '', constraints: [] }],
      },
    });

    expect(payload).toMatchObject({
      parent_blueprint_id: 'SPEC-001',
      metadata: {
        type: 'character_document',
        status: 'active',
        version: 'v1.0',
        depends_on: ['SPEC-001'],
      },
    });
    expect((payload.metadata as { id: string }).id).toMatch(/^CHARDOC-[A-Z0-9]+$/);
    expect(((payload.characters as Array<{ character_id: string }>)[0]).character_id).toMatch(/^CHAR-[A-Z0-9]+$/);
    expect(((payload.relationships as Array<{ relationship_id: string; character_ids: string[] }>)[0]).relationship_id).toMatch(/^REL-[A-Z0-9]+$/);
    expect(((payload.relationships as Array<{ relationship_id: string; character_ids: string[] }>)[0]).character_ids[0]).toMatch(/^CHAR-[A-Z0-9]+$/);
  });

  it.each<{
    docType: ChildDocumentType;
    expectedFields: string[];
  }>([
    { docType: 'market_positioning', expectedFields: ['genre', 'promise_statement', 'trope_bundle'] },
    { docType: 'story_structure', expectedFields: ['beat_model', 'act_summaries', 'theme_statement'] },
    { docType: 'character_document', expectedFields: ['characters', 'relationships'] },
    { docType: 'world_setting', expectedFields: ['setting_overview', 'locations', 'world_rules'] },
    { docType: 'chapter_outline_document', expectedFields: ['chapter_count', 'target_word_count', 'chapter_targets'] },
    { docType: 'revision_plan', expectedFields: ['priorities', 'non_regression_constraints'] },
  ])('builds the canonical save envelope for $docType', ({ docType, expectedFields }) => {
    const payload = buildChildDocumentPayload({
      docType,
      projectRecord: PROJECT,
      parentBlueprintId: 'SPEC-001',
      draft: toChildDocumentEditorDraft(docType, null, PROJECT),
    });

    expect(payload).toMatchObject({
      parent_blueprint_id: 'SPEC-001',
      metadata: {
        type: docType,
        status: 'active',
        depends_on: ['SPEC-001'],
        provenance: {
          source: 'generated',
          rights: 'owned',
        },
      },
      governance: {
        lifecycle_state: 'active',
        review_state: 'unreviewed',
      },
      dependencies: [
        expect.objectContaining({
          document_id: 'SPEC-001',
          document_type: 'novel_spec',
          relation: 'derives_from',
        }),
      ],
    });
    // Pre-earned governance posture must not be present in the client payload.
    const governance = payload.governance as Record<string, unknown>;
    expect(governance).not.toHaveProperty('governing_state');
    expect(governance).not.toHaveProperty('freshness_state');
    expect(governance).not.toHaveProperty('readiness_state');
    expect(governance).not.toHaveProperty('reconcile_state');
    expect(governance).not.toHaveProperty('export_state');
    const dep = (payload.dependencies as Array<Record<string, unknown>>)[0];
    expect(dep).not.toHaveProperty('freshness_state');
    expect(dep).not.toHaveProperty('reconcile_state');
    expectedFields.forEach((field) => {
      expect(payload).toHaveProperty(field);
    });
  });

  it('toChildDocumentEditorDraft strips envelope fields from a stored document', () => {
    // When an existing child document is opened for editing, the stored doc includes envelope
    // fields (metadata, parent_blueprint_id, governance, dependencies). These must NOT leak
    // into the editor draft — the draft should contain only type-specific content fields.
    const storedDoc = {
      metadata: {
        id: 'MKTPOS-ABCD',
        type: 'market_positioning',
        status: 'active',
        version: 'v1.0',
        created: '2026-04-01T00:00:00Z',
        updated: '2026-04-01T00:00:00Z',
        depends_on: ['SPEC-001'],
        tags: [],
        provenance: { source: 'generated', rights: 'owned' },
        summary: '',
      },
      parent_blueprint_id: 'SPEC-001',
      governance: { lifecycle_state: 'active' },
      dependencies: [{ document_id: 'SPEC-001', document_type: 'novel_spec', relation: 'derives_from' }],
      // Content fields:
      genre: 'Thriller',
      subgenre: 'Legal',
      audience_segment: 'Adults',
      promise_statement: 'A lawyer fights the system.',
      trope_bundle: { must: ['courtroom drama'], prefer: [], avoid: [] },
      comps_shape: [],
      series_strategy: '',
    };

    const draft = toChildDocumentEditorDraft('market_positioning', storedDoc, PROJECT);

    // Content fields should be present
    expect(draft.genre).toBe('Thriller');
    expect(draft.promise_statement).toBe('A lawyer fights the system.');
    // Envelope fields must NOT be in the draft
    expect(draft).not.toHaveProperty('metadata');
    expect(draft).not.toHaveProperty('parent_blueprint_id');
    expect(draft).not.toHaveProperty('governance');
    expect(draft).not.toHaveProperty('dependencies');
  });

  it('createChildDoc path: buildChildDocumentPayload with empty draft hydrates project context', () => {
    // This replicates the createChildDocMutation path: draft: {} (no starter payload).
    // buildChildDocumentPayload must fill project-context fields from the project record.
    const payloadMarket = buildChildDocumentPayload({
      docType: 'market_positioning',
      draft: {},
      parentBlueprintId: 'SPEC-001',
      projectRecord: PROJECT,
    });
    // Genre from project setup_context.genre, not empty string
    expect((payloadMarket as { genre: string }).genre).toBe('Fantasy');
    // promise_statement from project setup_context.premise
    expect((payloadMarket as { promise_statement: string }).promise_statement).toBe('A hidden city wakes.');

    const payloadChapter = buildChildDocumentPayload({
      docType: 'chapter_outline_document',
      draft: {},
      parentBlueprintId: 'SPEC-001',
      projectRecord: PROJECT,
    });
    // chapter_count from project setup_context.target_chapters
    expect((payloadChapter as { chapter_count: number }).chapter_count).toBe(24);
    // target_word_count from project setup_context.target_word_count
    expect((payloadChapter as { target_word_count: number }).target_word_count).toBe(80000);
  });

  it.each<ChildDocumentType>([
    'market_positioning',
    'story_structure',
    'character_document',
    'world_setting',
    'chapter_outline_document',
    'revision_plan',
  ])('create path stays safe for %s when draft is empty', (docType) => {
    const payload = buildChildDocumentPayload({
      docType,
      draft: {},
      parentBlueprintId: 'SPEC-001',
      projectRecord: PROJECT,
    });

    expect(payload).toMatchObject({
      metadata: expect.objectContaining({ type: docType, depends_on: ['SPEC-001'] }),
      parent_blueprint_id: 'SPEC-001',
      governance: expect.any(Object),
      dependencies: expect.any(Array),
    });
  });

  it('rehydrates edit drafts without leaking envelope fields back into the save payload', () => {
    const storedDoc = {
      metadata: {
        id: 'STRUC-001',
        type: 'story_structure',
        status: 'active',
        version: 'v3.0',
        created: '2026-04-01T00:00:00Z',
        updated: '2026-04-03T00:00:00Z',
        depends_on: ['SPEC-001'],
        tags: ['story-structure'],
        provenance: { source: 'generated', rights: 'owned' },
        summary: 'Existing structure',
      },
      parent_blueprint_id: 'SPEC-001',
      governance: { lifecycle_state: 'active', review_state: 'reviewed' },
      dependencies: [{ document_id: 'SPEC-001', document_type: 'novel_spec', relation: 'derives_from' }],
      beat_model: 'Three-Act Structure',
      framework_id: null,
      framework_notes: null,
      act_summaries: ['Act I'],
      midpoint_turn: 'The city wakes.',
      climax_design: 'Tower collapse',
      theme_statement: 'Truth costs comfort.',
      twist_budget: 2,
    };

    const draft = toChildDocumentEditorDraft('story_structure', storedDoc, PROJECT);
    expect(draft).toEqual({
      beat_model: 'Three-Act Structure',
      framework_id: null,
      framework_notes: null,
      act_summaries: ['Act I'],
      midpoint_turn: 'The city wakes.',
      climax_design: 'Tower collapse',
      theme_statement: 'Truth costs comfort.',
      twist_budget: 2,
    });

    const payload = buildChildDocumentPayload({
      docType: 'story_structure',
      draft,
      parentBlueprintId: 'SPEC-001',
      projectRecord: PROJECT,
      existingDocument: storedDoc,
    });

    expect(payload).not.toHaveProperty('status');
    expect(payload).not.toHaveProperty('version');
    expect(payload.metadata).toMatchObject({
      id: 'STRUC-001',
      type: 'story_structure',
      version: 'v3.0',
    });
    expect(payload).toMatchObject({
      beat_model: 'Three-Act Structure',
      midpoint_turn: 'The city wakes.',
      theme_statement: 'Truth costs comfort.',
      twist_budget: 2,
    });
  });
});
