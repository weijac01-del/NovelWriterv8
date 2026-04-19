/**
 * Frontend tests for V2 Planning-Document Import types and helpers.
 *
 * Tests the shared V2 type definitions, classification helpers,
 * and commit-allowed logic.
 */
import { describe, expect, it } from 'vitest';
import {
  CLASSIFICATION_COLORS,
  CLASSIFICATION_LABELS,
  isCommitAllowed,
} from '../features/imports/v2/types';
import type {
  ClassificationState,
  ReviewArtifact,
  V2Envelope,
  ValidationResult,
} from '../features/imports/v2/types';

describe('V2 Classification helpers', () => {
  it('labels all four classification states', () => {
    const states: ClassificationState[] = ['acceptable', 'incomplete', 'ambiguous', 'malformed'];
    for (const s of states) {
      expect(CLASSIFICATION_LABELS[s]).toBeTruthy();
      expect(CLASSIFICATION_COLORS[s]).toBeTruthy();
    }
  });

  it('allows commit for acceptable', () => {
    expect(isCommitAllowed('acceptable')).toBe(true);
  });

  it('blocks commit for incomplete', () => {
    expect(isCommitAllowed('incomplete')).toBe(false);
  });

  it('blocks commit for ambiguous', () => {
    expect(isCommitAllowed('ambiguous')).toBe(false);
  });

  it('blocks commit for malformed', () => {
    expect(isCommitAllowed('malformed')).toBe(false);
  });
});

describe('V2 type shapes', () => {
  it('V2Envelope matches expected shape', () => {
    const envelope: V2Envelope = {
      contract_version: 'v2.planning_import.v1',
      target_document: {
        kind: 'chapter_packet',
        label: 'Chapter 1',
        template_asset_id: 'chapter_packet',
        document_id: 'cp-001',
      },
      result_status: 'ok',
      fields: { title: 'The Arrival' },
      open_questions: [],
      warnings: [],
      unmapped_source_material: [],
    };
    expect(envelope.contract_version).toBe('v2.planning_import.v1');
    expect(envelope.target_document.kind).toBe('chapter_packet');
  });

  it('ReviewArtifact matches expected shape', () => {
    const artifact: ReviewArtifact = {
      target_summary: 'chapter_packet: Chapter 1',
      result_status: 'ok',
      parsed_fields: { title: 'The Arrival' },
      synthesized_preview: 'Chapter Job\nIntroduce the world',
      warnings: [],
      open_questions: [],
      unmapped_source_material: [],
      validation_failures: [],
      classification: 'acceptable',
    };
    expect(artifact.classification).toBe('acceptable');
    expect(artifact.synthesized_preview).toContain('Chapter Job');
  });

  it('ValidationResult matches expected shape', () => {
    const result: ValidationResult = {
      classification: 'malformed',
      errors: [
        {
          error_code: 'parse_error',
          message: 'Invalid JSON',
          severity: 'error',
        },
      ],
      warnings: [],
      open_questions: [],
      unmapped_material: [],
    };
    expect(result.classification).toBe('malformed');
    expect(result.errors).toHaveLength(1);
  });
});
