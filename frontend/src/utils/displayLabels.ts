/**
 * Human-readable display label utilities.
 *
 * Maps machine-facing backend keys/values to writer-facing display strings.
 * Never modify canonical IDs or storage names — these functions are
 * purely presentation-layer helpers.
 *
 * FAIL-CLOSED POLICY: When a key is not found in the known label map,
 * formatter functions return safe writer-facing fallback copy instead of
 * exposing raw internal keys, IDs, or schema terms.
 */

/** Formats an unmapped key into a visible warning label. */
function unmappedKeyWarning(category: string): string {
  return `${category} unavailable`;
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
  planning: 'Planning Checkpoint',
  drafting: 'Draft Checkpoint',
  continuity_update: 'Continuity Checkpoint',
  qa_evaluation: 'Editorial Checkpoint',
  revision: 'Revision Checkpoint',
  export: 'Export Checkpoint',
};

/**
 * Returns a human-readable label for a pipeline stage key.
 * Returns a warning label for unmapped keys instead of silent title-casing.
 */
export function formatStageLabel(key: string): string {
  return STAGE_LABELS[key] ?? unmappedKeyWarning('Workflow stage');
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
  planning: 'Planning Document',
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
  return ARTIFACT_TYPE_LABELS[type] ?? 'Document';
}

/**
 * Returns a human-readable label for a QA pass/fail status string.
 * e.g. "pass" → "Passed", "fail" → "Failed"
 */
export function formatQAStatus(status: string): string {
  if (status === 'pass') return 'Passed';
  if (status === 'fail') return 'Failed';
  return 'Review status unavailable';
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

export function formatSpecLockLabel(locked: boolean): string {
  return formatLockStatus(locked ? 'locked' : 'unlocked');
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
  return PROVIDER_FIELD_LABELS[key] ?? 'Connection setting';
}

const FIELD_LABELS: Record<string, string> = {
  id: 'ID',
  type: 'Type',
  status: 'Status',
  title: 'Title',
  genre: 'Genre',
  premise: 'Premise',
  logline: 'Logline',
  synopsis: 'Synopsis',
  summary: 'Summary',
  setting: 'Setting',
  tone: 'Tone',
  protagonist: 'Protagonist',
  themes: 'Themes',
  structure_model: 'Story Structure Framework',
  chapter_count: 'Chapter Count',
  chapter_targets: 'Chapter Targets',
  target_words: 'Target Words',
  target_word_count: 'Target Word Count',
  chapter_number: 'Chapter Number',
  structure_role: 'Structure Role',
  character_id: 'Character Reference',
  relationship_id: 'Relationship Reference',
  rule_id: 'Rule Reference',
  workflow_mode: 'Workflow Mode',
  workflow_status: 'Workflow Status',
  workflow_phase: 'Workflow Stage',
  workflow_substatus: 'Workflow Note',
  parent_blueprint_id: 'Blueprint Document',
  document_id: 'Document ID',
  document_type: 'Document Type',
  provider_id: 'Connection ID',
  provider_type: 'Engine Type',
  model_name: 'Model',
  api_endpoint: 'Connection URL',
  display_name: 'Display Name',
  selected_label: 'Selected Option',
  selected_id: 'Selected Option ID',
  source_path: 'Reference Path',
  default_behavior: 'Default Behavior',
  created: 'Created',
  updated: 'Updated',
  created_at: 'Created',
  updated_at: 'Updated',
  updated_by: 'Edited By',
  version: 'Version',
  revision_id: 'Version',
  parent_revision: 'Based on Version',
  lock_status: 'Lock Status',
  freshness_state: 'Update Status',
  reconcile_state: 'Review Status',
  governing_state: 'Governance Status',
  depends_on: 'Linked Documents',
  tags: 'Tags',
  provenance: 'Source & Rights',
};

function titleCaseToken(key: string): string {
  return key
    .replace(/\./g, ' ')
    .replace(/\[(\d+)\]/g, ' $1')
    .split('_')
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}

export function formatFieldLabel(key: string): string {
  return FIELD_LABELS[key] ?? titleCaseToken(key);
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
    label: 'Planning Documents',
    description: 'Planning documents, chapter packets, and narrative execution materials.',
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
  return {
    label: 'Additional export file',
    description: 'Unrecognized project file — verify this file belongs to the current workflow.',
  };
}

/** Maps workflow status values → writer-facing labels. */
export const WORKFLOW_STATUS_LABELS: Record<string, string> = {
  completed: 'Completed',
  running: 'In Progress',
  failed: 'Failed',
  pending: 'Pending',
  waiting: 'Waiting',
  queued: 'Queued',
  ready: 'Ready',
  success: 'Completed',
  error: 'Failed',
  paused: 'Paused',
  unknown: 'Status unavailable',
};

export function formatWorkflowStatus(status: string): string {
  return WORKFLOW_STATUS_LABELS[status] ?? 'Status needs review';
}

export function workflowStatusVariant(
  status: string | null | undefined,
): 'success' | 'warning' | 'error' | 'info' | 'neutral' {
  switch (status) {
    case 'completed':
    case 'success':
    case 'ready':
      return 'success';
    case 'running':
      return 'info';
    case 'pending':
    case 'waiting':
    case 'queued':
      return 'warning';
    case 'failed':
    case 'error':
      return 'error';
    default:
      return 'neutral';
  }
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
  return QUEUE_STATE_LABELS[state] ?? 'Queue status unavailable';
}

/** Maps chapter approval status → writer-facing labels. */
export const APPROVAL_STATUS_LABELS: Record<string, string> = {
  approved: 'Approved',
  rejected: 'Rejected',
  pending: 'Awaiting Review',
  pending_review: 'Awaiting Review',
};

export function formatApprovalStatus(status: string): string {
  return APPROVAL_STATUS_LABELS[status] ?? 'Review status unavailable';
}

/** Maps revision lane keys → writer-facing labels. */
export const REVISION_LANE_LABELS: Record<string, string> = {
  developmental: 'Story & Structure',
  continuity: 'Continuity & Consistency',
  line: 'Line Editing & Polish',
};

export function formatRevisionLane(lane: string): string {
  return REVISION_LANE_LABELS[lane] ?? 'Revision lane unavailable';
}

/** Maps review gate status → writer-facing labels. */
export const REVIEW_STATUS_LABELS: Record<string, string> = {
  approved: 'Approved',
  rejected: 'Rejected',
  pending: 'Awaiting Review',
  defaulted: 'Defaulted',
};

export function formatReviewStatus(status: string): string {
  return REVIEW_STATUS_LABELS[status] ?? 'Review status unavailable';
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
  return EDITORIAL_ASSET_LABELS[key] ?? 'Editorial support file';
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
  return SEVERITY_LABELS[severity] ?? 'Severity unavailable';
}

/** Maps freshness state values → writer-facing labels for dependency/impact visibility. */
export const FRESHNESS_STATE_LABELS: Record<string, string> = {
  fresh: 'Up to Date',
  impacted: 'May Be Affected',
  stale: 'Needs Update',
  conflicting: 'Has Conflicts',
};

export function formatFreshnessState(state: string): string {
  return FRESHNESS_STATE_LABELS[state] ?? 'Update status unavailable';
}

/** Maps reconcile state values → writer-facing labels. */
export const RECONCILE_STATE_LABELS: Record<string, string> = {
  not_required: 'No Action Needed',
  required: 'Review Needed',
  in_progress: 'Review In Progress',
  completed: 'Review Complete',
};

export function formatReconcileState(state: string): string {
  return RECONCILE_STATE_LABELS[state] ?? 'Review status unavailable';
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
  return GOVERNING_STATE_LABELS[state] ?? 'Governance status unavailable';
}

const CHILD_DOCUMENT_STATUS_LABELS: Record<string, string> = {
  initialized: 'Ready to Edit',
  active: 'Active',
  draft: 'Draft',
  reviewed: 'Reviewed',
  approved: 'Approved',
  governing: 'Governing',
  locked: 'Locked',
  unlocked: 'Unlocked',
};

export function formatChildDocumentStatus(status: string | null | undefined): string {
  if (!status) return 'Ready to Edit';
  return CHILD_DOCUMENT_STATUS_LABELS[status]
    ?? GOVERNING_STATE_LABELS[status]
    ?? WORKFLOW_STATUS_LABELS[status]
    ?? 'Document status unavailable';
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
  return WORKFLOW_MODE_LABELS[mode] ?? 'Workflow mode unavailable';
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
  return DEPENDENCY_RELATION_LABELS[relation] ?? 'Linked';
}

/** Maps impact level values → writer-facing labels. */
export const IMPACT_LEVEL_LABELS: Record<string, string> = {
  advisory: 'Advisory',
  material: 'Material Impact',
  blocking: 'Blocking',
  export_critical: 'Export Critical',
};

export function formatImpactLevel(level: string): string {
  return IMPACT_LEVEL_LABELS[level] ?? 'Impact level unavailable';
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
  return CONSEQUENCE_TYPE_LABELS[type] ?? 'Consequence unavailable';
}

/** Maps impact classification values → writer-facing labels. */
export const IMPACT_CLASSIFICATION_LABELS: Record<string, string> = {
  stale: 'Needs Update',
  impacted: 'May Be Affected',
  conflicting: 'Has Conflicts',
  blocked: 'Blocked',
};

export function formatImpactClassification(classification: string): string {
  return IMPACT_CLASSIFICATION_LABELS[classification] ?? 'Impact classification unavailable';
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
  return RECONCILE_RECORD_STATUS_LABELS[status] ?? 'Review status unavailable';
}

/** Maps impact report statuses → writer-facing labels. */
export const IMPACT_REPORT_STATUS_LABELS: Record<string, string> = {
  open: 'Open',
  partially_resolved: 'Partially Resolved',
  resolved: 'Resolved',
};

export function formatImpactReportStatus(status: string): string {
  return IMPACT_REPORT_STATUS_LABELS[status] ?? 'Report status unavailable';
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
  return PROJECT_STATE_LABELS[status] ?? 'Project status unavailable';
}

export const SEARCH_RESULT_KIND_LABELS: Record<string, string> = {
  run: 'Workflow',
  artifact: 'Document',
};

export function formatSearchResultKind(kind: string): string {
  return SEARCH_RESULT_KIND_LABELS[kind] ?? 'Search result';
}

/**
 * Maps search result kind → a neutral "untitled" fallback label for results
 * that have no backend-supplied title. Prevents hollow generic labels like
 * "Workflow run result" from appearing in the search results list.
 */
export function formatSearchResultFallbackTitle(kind: string): string {
  switch (kind) {
    case 'run': return 'Untitled workflow run';
    case 'artifact': return 'Untitled document';
    default: return 'Untitled item';
  }
}

/**
 * Normalizes a backend-supplied export action scope → a writer-facing CTA label.
 * Never renders raw backend `action.label` values directly. Falls open to a
 * neutral truthful label when the scope is unrecognized.
 */
export function normalizeExportActionLabel(scope: string): string {
  switch (scope) {
    case 'release': return 'Export Manuscript';
    case 'project': return 'Export Project Package';
    case 'checkpoint': return 'Export at Checkpoint';
    case 'artifact': return 'Export Document';
    default: return 'Export';
  }
}

/** Maps surface identifiers to writer-facing surface names. */
export const SURFACE_LABELS: Record<string, string> = {
  workflow: 'Guided Workflow',
  'writing-studio': 'Writing Studio',
  'planning-studio': 'Planning Studio',
  'planning-board': 'Planning Studio',
  blueprint: 'Blueprint',
  export: 'Export & Readiness',
  dashboard: 'Project Overview',
};

export function formatSurfaceLabel(surface: string): string {
  return SURFACE_LABELS[surface] ?? 'Workspace';
}

/** Surface description for explaining what each surface does. */
export const SURFACE_DESCRIPTIONS: Record<string, string> = {
  workflow: 'Guided step-by-step project creation',
  'writing-studio': 'Chapter prose editing with Blueprint and Planning references beside it',
  'planning-studio': 'Planning documents and chapter packets for operational chapter planning',
  'planning-board': 'Planning documents and chapter packets for operational chapter planning',
  blueprint: 'Governing design surface for Blueprint Sections and upstream book definition',
  export: 'Package and download your finished project',
  dashboard: 'Project overview and quick actions',
};

export function formatSurfaceDescription(surface: string): string {
  return SURFACE_DESCRIPTIONS[surface] ?? '';
}

export function formatPersistenceMode(
  mode: 'explicit_save' | 'read_only' | 'blocked' | null | undefined,
): { label: string; description: string; variant: 'success' | 'warning' | 'error' | 'neutral' } {
  switch (mode) {
    case 'explicit_save':
      return {
        label: 'Save required',
        description: 'Changes stay local until you choose Save.',
        variant: 'success',
      };
    case 'read_only':
      return {
        label: 'Read-only',
        description: 'This surface is locked for review and does not allow edits.',
        variant: 'warning',
      };
    case 'blocked':
      return {
        label: 'Blocked',
        description: 'This surface cannot save changes until its governing prerequisites are met.',
        variant: 'error',
      };
    default:
      return {
        label: 'Status unavailable',
        description: 'Persistence details are not available yet.',
        variant: 'neutral',
      };
  }
}

/** Icons for handoff surfaces. */
export const SURFACE_ICONS: Record<string, string> = {
  workflow: '🔄',
  'writing-studio': '🖊️',
  'planning-studio': '📋',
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
  return PROPOSAL_STATUS_LABELS[status] ?? 'Proposal status unavailable';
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
  return REVISION_TASK_STATUS_LABELS[status] ?? 'Task status unavailable';
}

// ---------------------------------------------------------------------------
// Planning model labels
// ---------------------------------------------------------------------------

/** Maps planning model internal keys → writer-facing labels. */
export const PLANNING_MODEL_LABELS: Record<string, string> = {
  scene_plan: 'Scene Cards',
  binder: 'Binder Planning',
  outline: 'Outline Planning',
};

export function formatPlanningModel(model: string): string {
  return PLANNING_MODEL_LABELS[model] ?? 'Planning';
}
