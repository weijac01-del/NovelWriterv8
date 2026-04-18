/**
 * Mode-aware store for tracking the current project's workflow mode and policy.
 *
 * This store is the frontend single source of truth for mode state.  It
 * derives from the centralized mode_policy backend and stays in sync with
 * the current project context from appStore.
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { ModePolicyRecord, SupportedMode, WorkflowMode } from '../types/api';

// ---------------------------------------------------------------------------
// Default policy constants (mirrors backend mode_policy.py DEFAULT_MODE)
// ---------------------------------------------------------------------------

export const DEFAULT_MODE: SupportedMode = 'hybrid';
export const SUPPORTED_MODES: readonly SupportedMode[] = ['hybrid', 'quick_draft'] as const;

/**
 * Returns true if a given mode string is a fully supported (non-deferred) mode.
 */
export function isModeSupported(mode: string | null | undefined): mode is SupportedMode {
  return mode === 'hybrid' || mode === 'quick_draft';
}

/**
 * Resolve any raw mode value to a supported mode.
 * Deferred/null/unknown modes resolve to the default.
 */
export function resolveEffectiveMode(mode: WorkflowMode | string | null | undefined): SupportedMode {
  if (isModeSupported(mode)) return mode;
  return DEFAULT_MODE;
}

// ---------------------------------------------------------------------------
// Store interface
// ---------------------------------------------------------------------------

interface ModeState {
  /** The raw workflow_mode value stored on the current project (may be null). */
  storedMode: WorkflowMode | null;

  /** The resolved effective mode (always a supported mode). */
  effectiveMode: SupportedMode;

  /** The full policy record for the effective mode (populated from API or local fallback). */
  policy: ModePolicyRecord | null;

  /** Whether mode data has been fetched for the current project context. */
  hydrated: boolean;

  /** Update mode state from a project record or API response. */
  setMode: (rawMode: WorkflowMode | string | null | undefined, policy?: ModePolicyRecord | null) => void;

  /** Reset mode state (e.g. when project context is cleared). */
  resetMode: () => void;
}

// ---------------------------------------------------------------------------
// Local fallback policies (used before API response arrives)
// ---------------------------------------------------------------------------

const HYBRID_FALLBACK_POLICY: ModePolicyRecord = {
  mode: 'hybrid',
  label: 'Hybrid',
  description: 'Balanced governance with flexible upstream documents, impact-aware changes, and explicit governing baseline approval.',
  is_default: true,
  supported: true,
  active_document_stack: ['premise', 'market_positioning', 'beat_sheet', 'character_documents', 'continuity_ledger', 'chapter_drafts', 'editorial_assessment', 'revision_plan'],
  hidden_document_types: [],
  required_before_drafting: ['premise', 'market_positioning', 'beat_sheet', 'character_documents'],
  optional_documents: ['chapter_outline', 'scene_cards', 'world_notes', 'theme_statement'],
  stronger_lock_posture: false,
  lock_before_draft_required: false,
  hard_lock_default: false,
  review_tolerance: 'standard',
  planning_rigor: 'moderate',
  blueprint_approval_required: true,
  readiness_threshold: 'standard',
  unlock_warning_severity: 'warning',
  stale_handling: 'warning',
  missing_doc_severity: 'warning',
  guided_progression: true,
  reentry_surface_preference: 'workflow',
};

const QUICK_DRAFT_FALLBACK_POLICY: ModePolicyRecord = {
  mode: 'quick_draft',
  label: 'Quick Draft',
  description: 'Fast, constrained path with the strongest lock posture, fewer choices, and aggressive stale/blocking enforcement.',
  is_default: false,
  supported: true,
  active_document_stack: ['premise', 'market_positioning', 'continuity_ledger', 'chapter_drafts', 'editorial_assessment', 'revision_plan'],
  hidden_document_types: ['chapter_outline', 'scene_cards', 'world_notes', 'theme_statement'],
  required_before_drafting: ['premise', 'market_positioning'],
  optional_documents: [],
  stronger_lock_posture: true,
  lock_before_draft_required: true,
  hard_lock_default: true,
  review_tolerance: 'strict',
  planning_rigor: 'minimal',
  blueprint_approval_required: true,
  readiness_threshold: 'strict',
  unlock_warning_severity: 'critical',
  stale_handling: 'blocking',
  missing_doc_severity: 'blocking',
  guided_progression: true,
  reentry_surface_preference: 'workflow',
};

export function getFallbackPolicy(mode: SupportedMode): ModePolicyRecord {
  return mode === 'quick_draft' ? QUICK_DRAFT_FALLBACK_POLICY : HYBRID_FALLBACK_POLICY;
}

// ---------------------------------------------------------------------------
// Store
// ---------------------------------------------------------------------------

export const useModeStore = create<ModeState>()(
  persist(
    (set) => ({
      storedMode: null,
      effectiveMode: DEFAULT_MODE,
      policy: null,
      hydrated: false,

      setMode: (rawMode, policy) => {
        const effective = resolveEffectiveMode(rawMode as WorkflowMode | null);
        const hasRealPolicy = policy != null;
        set({
          storedMode: (rawMode as WorkflowMode) ?? null,
          effectiveMode: effective,
          // Only use a real backend policy. Keep policy null until the backend
          // has provided authoritative governance data so that consumers cannot
          // accidentally treat a client-side fallback as confirmed backend truth.
          policy: hasRealPolicy ? policy : null,
          hydrated: hasRealPolicy,
        });
      },

      resetMode: () =>
        set({
          storedMode: null,
          effectiveMode: DEFAULT_MODE,
          policy: null,
          hydrated: false,
        }),
    }),
    {
      name: 'nw-mode-state',
      partialize: (state) => ({
        storedMode: state.storedMode,
        effectiveMode: state.effectiveMode,
        policy: state.policy,
      }),
    },
  ),
);
