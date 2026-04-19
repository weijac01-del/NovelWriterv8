/**
 * V2 Planning-Document Import — Shared TypeScript types.
 *
 * Mirrors the Python models in `src/novelwriter/imports/v2/types.py`.
 * Reuses PlanningDocumentKind from the authority module.
 */

import type { PlanningDocumentKind } from '../../../planning/authority';

// ---------------------------------------------------------------------------
// Enums (as union types)
// ---------------------------------------------------------------------------

export type ClassificationState = 'acceptable' | 'incomplete' | 'ambiguous' | 'malformed';

export type ResultStatus = 'ok' | 'insufficient_source' | 'conflicted_source';

export type ImportErrorSeverity = 'error' | 'warning' | 'info';

// ---------------------------------------------------------------------------
// Envelope sub-types
// ---------------------------------------------------------------------------

export interface TargetDocument {
  kind: PlanningDocumentKind;
  label: string;
  template_asset_id: string;
  document_id: string;
}

export interface V2Envelope {
  contract_version: 'v2.planning_import.v1';
  target_document: TargetDocument;
  result_status: ResultStatus;
  fields: Record<string, unknown>;
  open_questions: string[];
  warnings: string[];
  unmapped_source_material: string[];
}

// ---------------------------------------------------------------------------
// Validation / classification
// ---------------------------------------------------------------------------

export interface V2ImportError {
  error_code: string;
  message: string;
  field_path?: string | null;
  severity: ImportErrorSeverity;
}

export interface ValidationResult {
  classification: ClassificationState;
  errors: V2ImportError[];
  warnings: string[];
  open_questions: string[];
  unmapped_material: string[];
}

// ---------------------------------------------------------------------------
// Review artifact
// ---------------------------------------------------------------------------

export interface ReviewArtifact {
  target_summary: string;
  result_status: string;
  parsed_fields: Record<string, unknown>;
  synthesized_preview: string;
  warnings: string[];
  open_questions: string[];
  unmapped_source_material: string[];
  validation_failures: V2ImportError[];
  classification: ClassificationState;
}

// ---------------------------------------------------------------------------
// API request/response types
// ---------------------------------------------------------------------------

export interface GeneratePromptRequest {
  project_id: string;
  document_kind: PlanningDocumentKind;
  document_id: string;
  extra_context?: string;
}

export interface ImportResultResponse {
  review_artifact: ReviewArtifact;
  envelope: V2Envelope | null;
}

export interface CommitRequest {
  project_id: string;
  document_kind: PlanningDocumentKind;
  document_id: string;
  envelope: V2Envelope;
  mapped_fields: Record<string, unknown>;
}

export interface CommitResponse {
  success: boolean;
  committed_fields: Record<string, unknown>;
  error?: string;
}

// ---------------------------------------------------------------------------
// Classification display helpers
// ---------------------------------------------------------------------------

export const CLASSIFICATION_LABELS: Record<ClassificationState, string> = {
  acceptable: 'Acceptable',
  incomplete: 'Incomplete',
  ambiguous: 'Ambiguous',
  malformed: 'Malformed',
};

export const CLASSIFICATION_COLORS: Record<ClassificationState, string> = {
  acceptable: 'green',
  incomplete: 'yellow',
  ambiguous: 'orange',
  malformed: 'red',
};

/**
 * Whether a classification state allows commit.
 * Acceptable and incomplete allow commit; ambiguous and malformed block it.
 */
export function isCommitAllowed(classification: ClassificationState): boolean {
  return classification === 'acceptable' || classification === 'incomplete';
}
