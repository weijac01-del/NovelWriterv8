/**
 * Export blocker classification model.
 *
 * Each raw blocker string from the backend is classified into a structured
 * `ExportBlockerEntry` with a deterministic category, owning surface, route,
 * and user-facing description.
 *
 * Classification strategy:
 * - Source metadata is the primary discriminator where it is a reliable signal.
 *   Governance blockers are always classified by source alone.
 *   Release-state blockers use source as the primary gate.
 * - Content-based heuristics serve as secondary signals for cases where source
 *   alone is insufficient (e.g. provenance, continuity, editorial keywords that
 *   can appear in either handoff or release_state).
 * - When the same message text appears in multiple sources, the most authoritative
 *   source wins using explicit precedence: governance > release_state > handoff.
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
 * 1. `handoffBlockers` — from ProjectHandoffState.blockers (type='export')
 * 2. `handoffExportBlockers` — from ProjectHandoffState.export_blockers
 * 3. `releaseBlockers` — from ReleaseState.blockers
 * 4. `governanceBlockingReasons` — from GovernanceReadiness.blocking_reasons
 *
 * When the same message text appears in multiple sources, the most authoritative
 * source wins using explicit precedence:
 *   governance (3) > release_state (2) > handoff (1)
 *
 * Governance blocking_reasons are always classified as hard blockers (not warnings).
 */

/** Source authority levels: higher number = more authoritative. */
const SOURCE_AUTHORITY: Record<BlockerSource['source'], number> = {
  governance: 3,
  release_state: 2,
  handoff: 1,
};

export function buildExportBlockerList(
  params: {
    handoffBlockers?: Array<{ type: string; message: string }>;
    handoffExportBlockers?: string[];
    releaseBlockers?: string[];
    governanceBlockingReasons?: string[];
    projectId: string | null;
  },
): { blockers: ExportBlockerEntry[]; warnings: ExportBlockerEntry[] } {
  type RawBlocker = {
    message: string;
    source: BlockerSource['source'];
    isHardBlocker: boolean;
  };

  // Collect all (source, message) pairs from every source before any dedup.
  const rawBlockers: RawBlocker[] = [];

  for (const b of params.handoffBlockers ?? []) {
    if (b.type !== 'export') continue;
    rawBlockers.push({ message: b.message, source: 'handoff', isHardBlocker: true });
  }
  for (const msg of params.handoffExportBlockers ?? []) {
    rawBlockers.push({ message: msg, source: 'handoff', isHardBlocker: true });
  }
  for (const msg of params.releaseBlockers ?? []) {
    rawBlockers.push({ message: msg, source: 'release_state', isHardBlocker: true });
  }
  // Governance reasons are always hard blockers.
  for (const msg of params.governanceBlockingReasons ?? []) {
    rawBlockers.push({ message: msg, source: 'governance', isHardBlocker: true });
  }

  // Deduplicate by message text, keeping the highest-authority source.
  // This ensures governance always wins over release_state which wins over handoff.
  const byMessage = new Map<string, RawBlocker>();
  for (const raw of rawBlockers) {
    const existing = byMessage.get(raw.message);
    if (!existing || SOURCE_AUTHORITY[raw.source] > SOURCE_AUTHORITY[existing.source]) {
      byMessage.set(raw.message, raw);
    }
  }

  // Classify the winner for each unique message.
  const allEntries: ExportBlockerEntry[] = [];
  for (const { message, source, isHardBlocker } of byMessage.values()) {
    allEntries.push(classifyBlocker(message, source, params.projectId, isHardBlocker));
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
