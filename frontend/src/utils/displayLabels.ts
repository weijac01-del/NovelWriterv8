/**
 * Human-readable display label utilities.
 *
 * Maps machine-facing backend keys/values to writer-facing display strings.
 * Never modify canonical IDs or storage names — these functions are
 * purely presentation-layer helpers.
 */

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
  novel_spec: 'Novel Blueprint',
  concept: 'Story Concept',
  chapter_draft: 'Chapter Draft',
  chapter_plan: 'Chapter Outline',
  continuity_ledger: 'Continuity Record',
  qa_evaluation: 'Editorial Assessment',
  revision: 'Revision Plan',
  export: 'Export Package',
  planning: 'Planning Board',
  editorial_style: 'Style Guide',
  editorial_narrative: 'Narrative Guide',
  input_normalization: 'Project Intake',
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
 * Falls back to title-casing the key if not found.
 */
export function formatProviderFieldLabel(key: string): string {
  return (
    PROVIDER_FIELD_LABELS[key] ??
    key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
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
  // Fall back to cleaned-up file name
  const base = fileName.replace(/\.[^.]+$/, '').replace(/[-_]/g, ' ');
  return {
    label: base.replace(/\b\w/g, (c) => c.toUpperCase()),
    description: 'Project file produced during the guided workflow.',
  };
}

/** Maps workflow status values → writer-facing labels. */
export const WORKFLOW_STATUS_LABELS: Record<string, string> = {
  completed: 'Completed',
  running: 'In Progress',
  failed: 'Failed',
  pending: 'Pending',
  unknown: '—',
};

export function formatWorkflowStatus(status: string): string {
  return WORKFLOW_STATUS_LABELS[status] ?? status;
}

/** Replace raw "unknown" fallback with writer-facing dash. */
export function sanitizeFallback(value: string | null | undefined): string {
  if (!value || value === 'unknown') return '—';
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
  return (
    QUEUE_STATE_LABELS[state] ??
    state.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps chapter approval status → writer-facing labels. */
export const APPROVAL_STATUS_LABELS: Record<string, string> = {
  approved: 'Approved',
  rejected: 'Rejected',
  pending: 'Awaiting Review',
  pending_review: 'Awaiting Review',
};

export function formatApprovalStatus(status: string): string {
  return (
    APPROVAL_STATUS_LABELS[status] ??
    status.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps revision lane keys → writer-facing labels. */
export const REVISION_LANE_LABELS: Record<string, string> = {
  developmental: 'Story & Structure',
  continuity: 'Continuity & Consistency',
  line: 'Line Editing & Polish',
};

export function formatRevisionLane(lane: string): string {
  return (
    REVISION_LANE_LABELS[lane] ??
    lane.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps review gate status → writer-facing labels. */
export const REVIEW_STATUS_LABELS: Record<string, string> = {
  approved: 'Approved',
  rejected: 'Rejected',
  pending: 'Awaiting Review',
  defaulted: 'Using Default',
};

export function formatReviewStatus(status: string): string {
  return (
    REVIEW_STATUS_LABELS[status] ??
    status.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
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
  return (
    EDITORIAL_ASSET_LABELS[key] ??
    key.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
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
  return (
    SEVERITY_LABELS[severity] ??
    severity.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps freshness state values → writer-facing labels for dependency/impact visibility. */
export const FRESHNESS_STATE_LABELS: Record<string, string> = {
  fresh: 'Up to Date',
  impacted: 'May Be Affected',
  stale: 'Needs Update',
  conflicting: 'Has Conflicts',
};

export function formatFreshnessState(state: string): string {
  return (
    FRESHNESS_STATE_LABELS[state] ??
    state.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps reconcile state values → writer-facing labels. */
export const RECONCILE_STATE_LABELS: Record<string, string> = {
  not_required: 'No Action Needed',
  required: 'Reconcile Required',
  in_progress: 'Reconcile In Progress',
  completed: 'Reconcile Complete',
};

export function formatReconcileState(state: string): string {
  return (
    RECONCILE_STATE_LABELS[state] ??
    state.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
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
  return (
    GOVERNING_STATE_LABELS[state] ??
    state.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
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
    'Hybrid keeps the Blueprint as the governing baseline while allowing later changes through impact review and reconcile.',
  quick_draft:
    'Quick Draft uses the strongest lock posture. Downstream work expects a locked Blueprint and upstream changes need explicit reconcile.',
  heavy_outliner:
    'Heavy Outliner keeps Blueprint governance explicit while expecting a denser planning stack before drafting.',
  discovery:
    'Discovery keeps Blueprint governance explicit while allowing more structure to emerge through drafting and later reconcile.',
  series:
    'Series mode keeps Blueprint governance explicit while carrying stronger continuity and canon obligations across linked documents.',
};

export function formatWorkflowMode(mode: string): string {
  return (
    WORKFLOW_MODE_LABELS[mode] ??
    mode.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

export function formatWorkflowModeNote(
  mode: string | null | undefined,
  defaultMode = false,
): string {
  if (!mode) return defaultMode
    ? 'Hybrid is the accepted default mode for the current governed workflow path.'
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
  return (
    DEPENDENCY_RELATION_LABELS[relation] ??
    relation.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps impact level values → writer-facing labels. */
export const IMPACT_LEVEL_LABELS: Record<string, string> = {
  advisory: 'Advisory',
  material: 'Material Impact',
  blocking: 'Blocking',
  export_critical: 'Export Critical',
};

export function formatImpactLevel(level: string): string {
  return (
    IMPACT_LEVEL_LABELS[level] ??
    level.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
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
  return (
    CONSEQUENCE_TYPE_LABELS[type] ??
    type.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps impact classification values → writer-facing labels. */
export const IMPACT_CLASSIFICATION_LABELS: Record<string, string> = {
  stale: 'Needs Update',
  impacted: 'May Be Affected',
  conflicting: 'Has Conflicts',
  blocked: 'Blocked',
};

export function formatImpactClassification(classification: string): string {
  return (
    IMPACT_CLASSIFICATION_LABELS[classification] ??
    classification.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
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
  return (
    RECONCILE_RECORD_STATUS_LABELS[status] ??
    status.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps impact report statuses → writer-facing labels. */
export const IMPACT_REPORT_STATUS_LABELS: Record<string, string> = {
  open: 'Open',
  partially_resolved: 'Partially Resolved',
  resolved: 'Resolved',
};

export function formatImpactReportStatus(status: string): string {
  return (
    IMPACT_REPORT_STATUS_LABELS[status] ??
    status.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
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
  return (
    PROJECT_STATE_LABELS[status] ??
    status.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Maps surface identifiers to writer-facing surface names. */
export const SURFACE_LABELS: Record<string, string> = {
  workflow: 'Guided Workflow',
  'writing-studio': 'Writing Studio',
  'planning-board': 'Planning Board',
  export: 'Export & Readiness',
  dashboard: 'Project Dashboard',
};

export function formatSurfaceLabel(surface: string): string {
  return (
    SURFACE_LABELS[surface] ??
    surface.replace(/[-_]/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
  );
}

/** Surface description for explaining what each surface does. */
export const SURFACE_DESCRIPTIONS: Record<string, string> = {
  workflow: 'Guided step-by-step project creation',
  'writing-studio': 'Full project workspace for documents, chapters, and governance',
  'planning-board': 'Structural planning for chapters and narrative arc',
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
  export: '📦',
  dashboard: '📊',
};

export function surfaceIcon(surface: string): string {
  return SURFACE_ICONS[surface] ?? '→';
}
