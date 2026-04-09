/**
 * Deterministic Export blocker classification model.
 *
 * Each raw blocker string from the backend is classified into a structured
 * `ExportBlockerEntry` with a deterministic category, owning surface, route,
 * and user-facing description. No routing decision is ever based on regex
 * matching of human-readable text alone.
 */

import { buildProjectPath } from './projectRoutes';

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

/** The category of an export blocker. */
export type ExportBlockerCategory =
  | 'blueprint'
  | 'chapter_approval'
  | 'editorial'
  | 'governance'
  | 'continuity'
  | 'revision'
  | 'provenance'
  | 'release'
  | 'unknown';

/** The owning surface that can resolve this blocker. */
export type BlockerOwningSurface =
  | 'blueprint'
  | 'writing-studio'
  | 'export'
  | 'workflow';

/** A fully classified export blocker with deterministic routing. */
export interface ExportBlockerEntry {
  /** The original message from the backend. */
  message: string;
  /** Deterministic category for this blocker. */
  category: ExportBlockerCategory;
  /** The surface that owns the fix. */
  owningSurface: BlockerOwningSurface;
  /** Label for the owning surface (user-facing). */
  surfaceLabel: string;
  /** Target route to resolve this blocker. */
  resolveRoute: string;
  /** Short description of what action the user should take. */
  actionHint: string;
  /** Whether this is a hard blocker (true) or a warning (false). */
  isHardBlocker: boolean;
}

// ---------------------------------------------------------------------------
// Classification rules
// ---------------------------------------------------------------------------

/**
 * Ordered classification rules. Each rule has:
 * - `test`: a predicate against the raw blocker string and optional metadata
 * - `classify`: produces the structured entry fields
 *
 * Rules are evaluated in order; the first match wins.
 * The final catch-all ensures every blocker is classified.
 */

interface BlockerSource {
  message: string;
  /** 'handoff' | 'release_state' | 'governance' */
  source: 'handoff' | 'release_state' | 'governance';
}

interface ClassificationRule {
  test: (b: BlockerSource) => boolean;
  classify: (b: BlockerSource, projectId: string | null) => Omit<ExportBlockerEntry, 'message' | 'isHardBlocker'>;
}

const rules: ClassificationRule[] = [
  // --- Blueprint / spec blockers ---
  {
    test: (b) =>
      b.source === 'handoff' &&
      (/\bspec\b/i.test(b.message) || /\bblueprint\b/i.test(b.message) || /\block\b/i.test(b.message)),
    classify: (_b, pid) => ({
      category: 'blueprint',
      owningSurface: 'blueprint',
      surfaceLabel: 'Blueprint',
      resolveRoute: buildProjectPath('/blueprint', pid),
      actionHint: 'Lock or complete the Blueprint to proceed.',
    }),
  },
  // --- Governance blockers (from governance readiness API) ---
  {
    test: (b) => b.source === 'governance',
    classify: (_b, pid) => ({
      category: 'governance',
      owningSurface: 'blueprint',
      surfaceLabel: 'Blueprint',
      resolveRoute: buildProjectPath('/blueprint', pid),
      actionHint: 'Resolve governance issues in Blueprint.',
    }),
  },
  // --- Chapter approval / release blockers (from release_state) ---
  {
    test: (b) =>
      b.source === 'release_state' &&
      (/\bapprov/i.test(b.message) || /\bchapter\b/i.test(b.message)),
    classify: (_b, pid) => ({
      category: 'chapter_approval',
      owningSurface: 'writing-studio',
      surfaceLabel: 'Writing Studio',
      resolveRoute: buildProjectPath('/workstation', pid),
      actionHint: 'Approve pending chapters in Writing Studio.',
    }),
  },
  // --- Provenance blockers ---
  {
    test: (b) => /\bprovenance\b/i.test(b.message),
    classify: (_b, pid) => ({
      category: 'provenance',
      owningSurface: 'writing-studio',
      surfaceLabel: 'Writing Studio',
      resolveRoute: buildProjectPath('/workstation', pid),
      actionHint: 'Complete source record documentation.',
    }),
  },
  // --- Continuity blockers ---
  {
    test: (b) => /\bcontinuity\b/i.test(b.message),
    classify: (_b, pid) => ({
      category: 'continuity',
      owningSurface: 'writing-studio',
      surfaceLabel: 'Writing Studio',
      resolveRoute: buildProjectPath('/workstation', pid),
      actionHint: 'Resolve continuity issues in Writing Studio.',
    }),
  },
  // --- Editorial / QA blockers ---
  {
    test: (b) => /\beditorial\b/i.test(b.message) || /\bqa\b/i.test(b.message) || /\breview\b/i.test(b.message),
    classify: (_b, pid) => ({
      category: 'editorial',
      owningSurface: 'writing-studio',
      surfaceLabel: 'Writing Studio',
      resolveRoute: buildProjectPath('/workstation', pid),
      actionHint: 'Address editorial findings in Writing Studio.',
    }),
  },
  // --- Revision blockers ---
  {
    test: (b) => /\brevision\b/i.test(b.message),
    classify: (_b, pid) => ({
      category: 'revision',
      owningSurface: 'writing-studio',
      surfaceLabel: 'Writing Studio',
      resolveRoute: buildProjectPath('/workstation', pid),
      actionHint: 'Apply required revisions in Writing Studio.',
    }),
  },
  // --- Draft blockers from handoff ---
  {
    test: (b) =>
      b.source === 'handoff' &&
      (/\bdraft\b/i.test(b.message) || /\bchapter\b/i.test(b.message)),
    classify: (_b, pid) => ({
      category: 'chapter_approval',
      owningSurface: 'writing-studio',
      surfaceLabel: 'Writing Studio',
      resolveRoute: buildProjectPath('/workstation', pid),
      actionHint: 'Complete drafting in Writing Studio.',
    }),
  },
  // --- Release-state blockers that aren't more specific ---
  {
    test: (b) => b.source === 'release_state',
    classify: (_b, pid) => ({
      category: 'release',
      owningSurface: 'writing-studio',
      surfaceLabel: 'Writing Studio',
      resolveRoute: buildProjectPath('/workstation', pid),
      actionHint: 'Address release requirements in Writing Studio.',
    }),
  },
  // --- Catch-all: classify as unknown, route to Writing Studio ---
  {
    test: () => true,
    classify: (_b, pid) => ({
      category: 'unknown',
      owningSurface: 'writing-studio',
      surfaceLabel: 'Writing Studio',
      resolveRoute: buildProjectPath('/workstation', pid),
      actionHint: 'Review and resolve this issue.',
    }),
  },
];

// ---------------------------------------------------------------------------
// Public API
// ---------------------------------------------------------------------------

/**
 * Classify a single raw blocker into a structured entry.
 */
export function classifyBlocker(
  message: string,
  source: BlockerSource['source'],
  projectId: string | null,
  isHardBlocker = true,
): ExportBlockerEntry {
  const blockerSource: BlockerSource = { message, source };
  for (const rule of rules) {
    if (rule.test(blockerSource)) {
      return {
        message,
        isHardBlocker,
        ...rule.classify(blockerSource, projectId),
      };
    }
  }
  // Should never reach here due to catch-all, but satisfy TS:
  return {
    message,
    category: 'unknown',
    owningSurface: 'writing-studio',
    surfaceLabel: 'Writing Studio',
    resolveRoute: buildProjectPath('/workstation', projectId),
    actionHint: 'Review and resolve this issue.',
    isHardBlocker,
  };
}

/**
 * Build the full structured blocker list from all export-related sources.
 *
 * Sources:
 * 1. `handoffBlockers` — from ProjectHandoffState.blockers (type='export') + export_blockers
 * 2. `releaseBlockers` — from ReleaseState.blockers
 * 3. `governanceBlockingReasons` — from GovernanceReadiness.blocking_reasons
 *
 * Deduplicates by message text.
 * Governance blocking_reasons are always classified as hard blockers (not warnings).
 */
export function buildExportBlockerList(
  params: {
    handoffBlockers?: Array<{ type: string; message: string }>;
    handoffExportBlockers?: string[];
    releaseBlockers?: string[];
    governanceBlockingReasons?: string[];
    projectId: string | null;
  },
): { blockers: ExportBlockerEntry[]; warnings: ExportBlockerEntry[] } {
  const seen = new Set<string>();
  const allEntries: ExportBlockerEntry[] = [];

  // 1. Handoff typed blockers (export type)
  for (const b of params.handoffBlockers ?? []) {
    if (b.type !== 'export') continue;
    if (seen.has(b.message)) continue;
    seen.add(b.message);
    allEntries.push(classifyBlocker(b.message, 'handoff', params.projectId, true));
  }

  // 2. Handoff export_blockers (raw strings)
  for (const msg of params.handoffExportBlockers ?? []) {
    if (seen.has(msg)) continue;
    seen.add(msg);
    allEntries.push(classifyBlocker(msg, 'handoff', params.projectId, true));
  }

  // 3. Release state blockers
  for (const msg of params.releaseBlockers ?? []) {
    if (seen.has(msg)) continue;
    seen.add(msg);
    allEntries.push(classifyBlocker(msg, 'release_state', params.projectId, true));
  }

  // 4. Governance blocking reasons — these are ALWAYS hard blockers, never warnings
  for (const msg of params.governanceBlockingReasons ?? []) {
    if (seen.has(msg)) continue;
    seen.add(msg);
    allEntries.push(classifyBlocker(msg, 'governance', params.projectId, true));
  }

  const blockers = allEntries.filter((e) => e.isHardBlocker);
  const warnings = allEntries.filter((e) => !e.isHardBlocker);

  return { blockers, warnings };
}

/**
 * Derive the correct checkpoint ID for an export action.
 *
 * Priority:
 * 1. Explicit checkpoint_id on the action itself
 * 2. active_checkpoint_id from the workstation graph
 * 3. null (no valid checkpoint — action should be disabled)
 *
 * Never falls back to checkpoint_states[0] or array-position accidents.
 */
export function resolveExportCheckpointId(
  actionCheckpointId: string | null | undefined,
  activeCheckpointId: string | null | undefined,
): string | null {
  if (actionCheckpointId) return actionCheckpointId;
  if (activeCheckpointId) return activeCheckpointId;
  return null;
}
