/**
 * Human-readable display label utilities.
 *
 * Maps machine-facing backend keys/values to writer-facing display strings.
 * Never modify canonical IDs or storage names — these functions are
 * purely presentation-layer helpers.
 *
 * FAIL-CLOSED POLICY: When a key is not found in the known label map,
 * formatter functions return a bracketed warning label (e.g. "[Unknown stage: xyz]")
 * instead of silently title-casing the raw key.  This makes unmapped
 * backend values visually obvious so they can be triaged rather than
 * rendered as plausible-looking product text.
 */

/** Formats an unmapped key into a visible warning label. */
function unmappedKeyWarning(category: string, key: string): string {
  return `[Unknown ${category}: ${key}]`;
}

/** Maps backend pipeline stage keys → human-readable labels. */
export const STAGE_LABELS: Record<string, string> = {
  input_normalization: 'Project Intake',
  concept_generation: 'Concept Development',
  concept_evaluation: 'Concept Review',
  concept_greenlight: 'Concept Selection',
  spec_generation: 'Novel Blueprint',
  spec_validation: 'Blueprint Readiness Check',
  spec_lock: 'Blueprint Lock',
  planning: 'Planning Board',
  drafting: 'Manuscript Draft',
  continuity_update: 'Continuity Check',
  qa_evaluation: 'Editorial Assessment',
  revision: 'Revision Plan',
  export: 'Export Package',
};

/**
 * Returns a human-readable label for a pipeline stage key.
 * Returns a warning label for unmapped keys instead of silent title-casing.
 */
export function formatStageLabel(key: string): string {
  return STAGE_LABELS[key] ?? unmappedKeyWarning('stage', key);
}

/** Maps backend artifact type strings → human-readable display names. */
export const ARTIFACT_TYPE_LABELS: Record<string, string> = {
  novel_spec: 'Novel Blueprint',
  concept: 'Story Concept',
  chapter_draft: 'Chapter Draft',
  chapter_plan: 'Chapter Outline',
  chapter_packet: 'Chapter Packet',
  continuity_ledger: 'Continuity Record',
  qa_evaluation: 'Editorial Assessment',
  revision: 'Revision Plan',
  export: 'Export Package',
  planning: 'Planning Board',
  editorial_style: 'Style Guide',
  editorial_narrative: 'Narrative Guide',
  input_normalization: 'Project Intake',
  normalized_brief: 'Normalized Brief',
  scene: 'Scene',
  beat_sheet: 'Beat Sheet',
  character_summary: 'Character Summary',
  chapter_outline: 'Chapter Outline',
  world_notes: 'World Notes',
  theme_statement: 'Theme Statement',
  scene_cards: 'Scene Cards',
};

/**
 * Returns a human-readable display name for an artifact type key.
 * Returns a warning label for unmapped keys instead of silent title-casing.
 */
export function formatArtifactType(type: string): string {
  return ARTIFACT_TYPE_LABELS[type] ?? unmappedKeyWarning('type', type);
}

/**
 * Returns a human-readable label for a QA pass/fail status string.
 * e.g. "pass" → "Passed", "fail" → "Failed"
 */
export function formatQAStatus(status: string): string {
  if (status === 'pass') return 'Passed';
  if (status === 'fail') return 'Failed';
  return unmappedKeyWarning('editorial review status', status);
}

/**
 * Returns a human-readable label for an artifact lock status.
 * e.g. "locked" → "Locked", "unlocked" → "Unlocked"
 */
export function formatLockStatus(status: string): string {
  if (status === 'locked') return 'Locked';
  if (status === 'unlocked') return 'Unlocked';
  if (status === 'unknown') return 'Lock status unavailable';
  return 'Lock status needs review';
}

/** Maps raw provider config field keys → writer-facing display labels. */
export const PROVIDER_FIELD_LABELS: Record<string, string> = {
  provider_type: 'Engine Type',
  model_name: 'Model',
  api_endpoint: 'Connection URL',
  max_tokens: 'Max Response Length',
  temperature: 'Creativity',
  cost_per_1k_input: 'Input Cost / 1K Tokens',
  cost_per_1k_output: 'Output Cost / 1K Tokens',
};

/**
 * Returns a writer-facing label for a provider config key.
 * Returns a warning label for unmapped keys.
 */
export function formatProviderFieldLabel(key: string): string {
  return PROVIDER_FIELD_LABELS[key] ?? unmappedKeyWarning('provider field', key);
}

/** Maps export file names/patterns → human-friendly display names and descriptions. */
export const EXPORT_FILE_DESCRIPTIONS: Record<string, { label: string; description: string }> = {
  manuscript: {
    label: 'Manuscript',
    description: 'The complete novel draft as a formatted document.',
  },
  novel: {
    label: 'Novel Draft',
    description: 'Your finished novel draft, assembled from all chapter drafts.',
  },
  continuity: {
    label: 'Continuity Record',
    description: 'Characters, facts, and world details verified for consistency.',
  },
  manifest: {
    label: 'Project Manifest',
    description: 'An index of all project files and their relationships.',
  },
  planning: {
    label: 'Planning Board',
    description: 'Chapter outlines, beat sheets, and narrative arc planning.',
  },
  qa: {
    label: 'Editorial Review',
    description: 'Quality and editorial assessment results for the draft.',
  },
  analytics: {
    label: 'Progress & Quality Data',
    description: 'Metrics and analytics recorded during the workflow.',
  },
  blueprint: {
    label: 'Novel Blueprint',
    description: 'The locked governing document: cast, plot, world, and structure.',
  },
  spec: {
    label: 'Novel Blueprint',
    description: 'The locked governing document: cast, plot, world, and structure.',
  },
  workflow: {
    label: 'Workflow State',
    description: 'A snapshot of the guided workflow session and stage results.',
  },
  session: {
    label: 'Workflow State',
    description: 'A snapshot of the guided workflow session and stage results.',
  },
};

/**
 * Returns a friendly display name and description for an export file.
 * Matches by scanning the file name for known patterns.
 */
export function formatExportFile(fileName: string): { label: string; description: string } {
  const lower = fileName.toLowerCase();
  for (const [key, value] of Object.entries(EXPORT_FILE_DESCRIPTIONS)) {
    if (lower.includes(key)) return value;
  }
  // Fall back to cleaned-up file name with warning marker
  const base = fileName.replace(/\.[^.]+$/, '').replace(/[-_]/g, ' ');
  return {
    label: `[Unknown export file: ${base}]`,
    description: 'Unrecognized project file — verify this file belongs to the current workflow.',
  };
}

/** Maps workflow status values → writer-facing labels. */
export const WORKFLOW_STATUS_LABELS: Record<string, string> = {
  completed: 'Completed',
  running: 'In Progress',
  failed: 'Failed',
  pending: 'Pending',
  ready: 'Ready',
  unknown: 'Status unavailable',
};

export function formatWorkflowStatus(status: string): string {
  return WORKFLOW_STATUS_LABELS[status] ?? 'Status needs review';
}

/** Replace raw "unknown" fallback with writer-facing dash; distinguish null/missing from explicit "unknown". */
export function sanitizeFallback(value: string | null | undefined): string {
  if (value == null) return 'Not available';
  if (value === 'unknown') return 'Status unknown';
  return value;
}

/** Maps chapter packet queue states → writer-facing labels. */
export const QUEUE_STATE_LABELS: Record<string, string> = {
  planned: 'Outlined',
  ready_to_draft: 'Ready to Write',
  drafting: 'Writing in Progress',
  continuity_review: 'Checking Continuity',
  qa_blocked: 'Under Editorial Review',
  revision_required: 'Needs Revision',
  approved: 'Approved',
  rejected: 'Rejected',
};

export function formatQueueState(state: string): string {
  return QUEUE_STATE_LABELS[state] ?? unmappedKeyWarning('queue state', state);
}

/** Maps chapter approval status → writer-facing labels. */
export const APPROVAL_STATUS_LABELS: Record<string, string> = {
  approved: 'Approved',
  rejected: 'Rejected',
  pending: 'Awaiting Review',
  pending_review: 'Awaiting Review',
};

export function formatApprovalStatus(status: string): string {
  return APPROVAL_STATUS_LABELS[status] ?? unmappedKeyWarning('approval status', status);
}

/** Maps revision lane keys → writer-facing labels. */
export const REVISION_LANE_LABELS: Record<string, string> = {
  developmental: 'Story & Structure',
  continuity: 'Continuity & Consistency',
  line: 'Line Editing & Polish',
};

export function formatRevisionLane(lane: string): string {
  return REVISION_LANE_LABELS[lane] ?? unmappedKeyWarning('revision lane', lane);
}

/** Maps review gate status → writer-facing labels. */
export const REVIEW_STATUS_LABELS: Record<string, string> = {
  approved: 'Approved',
  rejected: 'Rejected',
  pending: 'Awaiting Review',
  defaulted: 'Defaulted',
};

export function formatReviewStatus(status: string): string {
  return REVIEW_STATUS_LABELS[status] ?? unmappedKeyWarning('review status', status);
}

/** Maps editorial asset family keys → writer-facing display labels. */
export const EDITORIAL_ASSET_LABELS: Record<string, string> = {
  editorial_rules: 'Editorial Quality Rules',
  scene_lexicon: 'Scene Signal Library',
  narrative_graph: 'Narrative Pattern Graph',
  voice_palette: 'Voice & Diction Guide',
  phrase_patterns: 'Phrase Quality Patterns',
  repair_precedents: 'Revision Playbook',
};

export function formatEditorialAsset(key: string): string {
  return EDITORIAL_ASSET_LABELS[key] ?? unmappedKeyWarning('editorial asset', key);
}

/** Maps severity keys → writer-facing labels. */
export const SEVERITY_LABELS: Record<string, string> = {
  critical: 'Critical',
  high: 'Important',
  medium: 'Moderate',
  low: 'Minor',
  info: 'Note',
};

export function formatSeverity(severity: string): string {
  return SEVERITY_LABELS[severity] ?? unmappedKeyWarning('severity', severity);
}

/** Maps freshness state values → writer-facing labels for dependency/impact visibility. */
export const FRESHNESS_STATE_LABELS: Record<string, string> = {
  fresh: 'Up to Date',
  impacted: 'May Be Affected',
  stale: 'Needs Update',
  conflicting: 'Has Conflicts',
};

export function formatFreshnessState(state: string): string {
  return FRESHNESS_STATE_LABELS[state] ?? unmappedKeyWarning('freshness', state);
}

/** Maps reconcile state values → writer-facing labels. */
export const RECONCILE_STATE_LABELS: Record<string, string> = {
  not_required: 'No Action Needed',
  required: 'Review Needed',
  in_progress: 'Review In Progress',
  completed: 'Review Complete',
};

export function formatReconcileState(state: string): string {
  return RECONCILE_STATE_LABELS[state] ?? unmappedKeyWarning('reconcile state', state);
}

/** Maps governing state values → writer-facing labels. */
export const GOVERNING_STATE_LABELS: Record<string, string> = {
  unreviewed: 'Not Yet Reviewed',
  reviewed: 'Reviewed',
  approved: 'Approved',
  governing: 'Governing',
  locked: 'Locked',
  unlocked: 'Unlocked',
  rejected: 'Rejected',
};

export function formatGoverningState(state: string): string {
  return GOVERNING_STATE_LABELS[state] ?? unmappedKeyWarning('governing state', state);
}

/** Maps workflow mode keys → writer-facing labels. */
export const WORKFLOW_MODE_LABELS: Record<string, string> = {
  hybrid: 'Hybrid',
  quick_draft: 'Quick Draft',
  heavy_outliner: 'Heavy Outliner',
  discovery: 'Discovery',
  series: 'Series',
};

export const WORKFLOW_MODE_NOTES: Record<string, string> = {
  hybrid:
    'Hybrid keeps the Blueprint as the governing baseline while allowing later changes through review.',
  quick_draft:
    'Quick Draft uses the strongest lock posture. Your Blueprint must be locked and changes to it require explicit review.',
  heavy_outliner:
    'Heavy Outliner keeps the Blueprint as the governing baseline while expecting a denser planning stack before drafting.',
  discovery:
    'Discovery keeps the Blueprint as the governing baseline while allowing more structure to emerge through drafting and later review.',
  series:
    'Series keeps the Blueprint as the governing baseline while carrying stronger continuity and canon obligations across linked documents.',
};

export function formatWorkflowMode(mode: string): string {
  return WORKFLOW_MODE_LABELS[mode] ?? unmappedKeyWarning('workflow mode', mode);
}

export function formatWorkflowModeNote(
  mode: string | null | undefined,
  defaultMode = false,
): string {
  if (!mode) return defaultMode
    ? 'Hybrid is the recommended default mode for this project.'
    : 'Workflow mode changes defaults, warnings, and governance posture across the project.';
  const base = WORKFLOW_MODE_NOTES[mode] ?? `${formatWorkflowMode(mode)} changes defaults, warnings, and governance posture across the project.`;
  if (defaultMode && mode === 'hybrid') {
    return `${base} Hybrid is the accepted default mode.`;
  }
  return base;
}

/** Maps dependency relation types → writer-facing labels. */
export const DEPENDENCY_RELATION_LABELS: Record<string, string> = {
  governs: 'Governs',
  derives_from: 'Derived From',
  references: 'References',
  informs: 'Informs',
  depends_on: 'Linked Document',
  snapshots: 'Snapshot Of',
  supersedes: 'Supersedes',
  conflicts_with: 'Conflicts With',
};

export function formatDependencyRelation(relation: string): string {
  return DEPENDENCY_RELATION_LABELS[relation] ?? unmappedKeyWarning('relation', relation);
}

/** Maps impact level values → writer-facing labels. */
export const IMPACT_LEVEL_LABELS: Record<string, string> = {
  advisory: 'Advisory',
  material: 'Material Impact',
  blocking: 'Blocking',
  export_critical: 'Export Critical',
};

export function formatImpactLevel(level: string): string {
  return IMPACT_LEVEL_LABELS[level] ?? unmappedKeyWarning('impact level', level);
}

// ---------------------------------------------------------------------------
// Phase 3 — Governance Engine display labels
// ---------------------------------------------------------------------------

/** Maps governance consequence types → writer-facing labels. */
export const CONSEQUENCE_TYPE_LABELS: Record<string, string> = {
  hard_blocker: 'Blocker',
  soft_blocker: 'Soft Blocker',
  warning: 'Warning',
  informational: 'Info',
};

export function formatConsequenceType(type: string): string {
  return CONSEQUENCE_TYPE_LABELS[type] ?? unmappedKeyWarning('consequence type', type);
}

/** Maps impact classification values → writer-facing labels. */
export const IMPACT_CLASSIFICATION_LABELS: Record<string, string> = {
  stale: 'Needs Update',
  impacted: 'May Be Affected',
  conflicting: 'Has Conflicts',
  blocked: 'Blocked',
};

export function formatImpactClassification(classification: string): string {
  return IMPACT_CLASSIFICATION_LABELS[classification] ?? unmappedKeyWarning('impact classification', classification);
}

/** Maps reconcile record statuses → writer-facing labels. */
export const RECONCILE_RECORD_STATUS_LABELS: Record<string, string> = {
  created: 'New',
  visible: 'Visible',
  pending: 'Pending',
  in_progress: 'In Progress',
  resolved: 'Resolved',
  dismissed: 'Dismissed',
  re_opened: 'Re-opened',
};

export function formatReconcileRecordStatus(status: string): string {
  return RECONCILE_RECORD_STATUS_LABELS[status] ?? unmappedKeyWarning('reconcile status', status);
}

/** Maps impact report statuses → writer-facing labels. */
export const IMPACT_REPORT_STATUS_LABELS: Record<string, string> = {
  open: 'Open',
  partially_resolved: 'Partially Resolved',
  resolved: 'Resolved',
};

export function formatImpactReportStatus(status: string): string {
  return IMPACT_REPORT_STATUS_LABELS[status] ?? unmappedKeyWarning('report status', status);
}

// ---------------------------------------------------------------------------
// Handoff / Next-Surface labels
// ---------------------------------------------------------------------------

/** Maps workflow status to writer-facing project state. */
export const PROJECT_STATE_LABELS: Record<string, string> = {
  not_started: 'Not Started',
  running: 'In Progress',
  completed: 'Complete',
  failed: 'Needs Attention',
};

export function formatProjectState(status: string): string {
  return PROJECT_STATE_LABELS[status] ?? unmappedKeyWarning('project state', status);
}

/** Maps surface identifiers to writer-facing surface names. */
export const SURFACE_LABELS: Record<string, string> = {
  workflow: 'Guided Workflow',
  'writing-studio': 'Writing Studio',
  'planning-board': 'Planning Board',
  blueprint: 'Blueprint',
  export: 'Export & Readiness',
  dashboard: 'Project Overview',
};

export function formatSurfaceLabel(surface: string): string {
  return SURFACE_LABELS[surface] ?? unmappedKeyWarning('surface', surface);
}

/** Surface description for explaining what each surface does. */
export const SURFACE_DESCRIPTIONS: Record<string, string> = {
  workflow: 'Guided step-by-step project creation',
  'writing-studio': 'Full project workspace for documents and chapters',
  'planning-board': 'Structural planning for chapters and narrative arc',
  blueprint: 'Governing design surface for project structure and planning documents',
  export: 'Package and download your finished project',
  dashboard: 'Project overview and quick actions',
};

export function formatSurfaceDescription(surface: string): string {
  return SURFACE_DESCRIPTIONS[surface] ?? '';
}

/** Icons for handoff surfaces. */
export const SURFACE_ICONS: Record<string, string> = {
  workflow: '🔄',
  'writing-studio': '🖊️',
  'planning-board': '📋',
  blueprint: '📐',
  export: '📦',
  dashboard: '📊',
};

export function surfaceIcon(surface: string): string {
  return SURFACE_ICONS[surface] ?? '→';
}

// ---------------------------------------------------------------------------
// Continuity proposal status labels
// ---------------------------------------------------------------------------

/** Maps continuity proposal status values → writer-facing labels. */
export const PROPOSAL_STATUS_LABELS: Record<string, string> = {
  pending: 'Pending Review',
  committed: 'Committed',
  rejected: 'Rejected',
};

export function formatProposalStatus(status: string): string {
  return PROPOSAL_STATUS_LABELS[status] ?? unmappedKeyWarning('proposal status', status);
}

// ---------------------------------------------------------------------------
// Revision task status labels
// ---------------------------------------------------------------------------

/** Maps revision task status values → writer-facing labels. */
export const REVISION_TASK_STATUS_LABELS: Record<string, string> = {
  pending: 'Pending',
  in_progress: 'In Progress',
  completed: 'Completed',
  rejected: 'Rejected',
};

export function formatRevisionTaskStatus(status: string): string {
  return REVISION_TASK_STATUS_LABELS[status] ?? unmappedKeyWarning('revision task status', status);
}

// ---------------------------------------------------------------------------
// Planning model labels
// ---------------------------------------------------------------------------

/** Maps planning model internal keys → writer-facing labels. */
export const PLANNING_MODEL_LABELS: Record<string, string> = {
  scene_plan: 'Scene Planning',
  binder: 'Binder Planning',
  outline: 'Outline Planning',
};

export function formatPlanningModel(model: string): string {
  return PLANNING_MODEL_LABELS[model] ?? unmappedKeyWarning('planning model', model);
}
