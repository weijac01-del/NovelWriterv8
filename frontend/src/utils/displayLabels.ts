/**
 * Human-readable display label utilities.
 *
 * Maps machine-facing backend keys/values to writer-facing display strings.
 * Never modify canonical IDs or storage names — these functions are
 * purely presentation-layer helpers.
 */

/** Maps backend pipeline stage keys → human-readable labels. */
export const STAGE_LABELS: Record<string, string> = {
  input_normalization: 'Input Normalization',
  concept_generation: 'Concept Generation',
  concept_evaluation: 'Concept Evaluation',
  concept_greenlight: 'Concept Greenlight',
  spec_generation: 'Novel Spec',
  spec_validation: 'Spec Validation',
  spec_lock: 'Spec Lock',
  planning: 'Chapter Planning',
  drafting: 'Drafting',
  continuity_update: 'Continuity Check',
  qa_evaluation: 'Quality Evaluation',
  revision: 'Revision',
  export: 'Export',
};

/**
 * Returns a human-readable label for a pipeline stage key.
 * Falls back to title-casing the key if not found in the map.
 */
export function formatStageLabel(key: string): string {
  return (
    STAGE_LABELS[key] ??
    key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps backend artifact type strings → human-readable display names. */
export const ARTIFACT_TYPE_LABELS: Record<string, string> = {
  novel_spec: 'Novel Spec',
  concept: 'Concept',
  chapter_draft: 'Chapter Draft',
  chapter_plan: 'Chapter Plan',
  continuity_ledger: 'Continuity Ledger',
  qa_evaluation: 'QA Evaluation',
  revision: 'Revision',
  export: 'Export',
  planning: 'Planning',
  editorial_style: 'Editorial Style',
  editorial_narrative: 'Editorial Narrative',
  input_normalization: 'Input Normalization',
  scene: 'Scene',
  beat_sheet: 'Beat Sheet',
};

/**
 * Returns a human-readable display name for an artifact type key.
 * Falls back to title-casing the key if not found in the map.
 */
export function formatArtifactType(type: string): string {
  return (
    ARTIFACT_TYPE_LABELS[type] ??
    type.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/**
 * Returns a human-readable label for a QA pass/fail status string.
 * e.g. "pass" → "Passed", "fail" → "Failed"
 */
export function formatQAStatus(status: string): string {
  if (status === 'pass') return 'Passed';
  if (status === 'fail') return 'Failed';
  return status.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

/**
 * Returns a human-readable label for an artifact lock status.
 * e.g. "locked" → "Locked", "unlocked" → "Unlocked"
 */
export function formatLockStatus(status: string): string {
  if (status === 'locked') return 'Locked';
  if (status === 'unlocked') return 'Unlocked';
  return status.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}
