import { describe, expect, it } from 'vitest';
import { buildChildDocumentPayload, toChildDocumentEditorDraft } from '../utils/childDocuments';
import type { ProjectRecord } from '../types/api';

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
});
