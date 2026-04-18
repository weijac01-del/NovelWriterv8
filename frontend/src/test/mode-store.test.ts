import { describe, expect, it, beforeEach } from 'vitest';
import {
  useModeStore,
  DEFAULT_MODE,
  SUPPORTED_MODES,
  isModeSupported,
  resolveEffectiveMode,
  getFallbackPolicy,
} from '../store/modeStore';

describe('modeStore', () => {
  beforeEach(() => {
    localStorage.clear();
    useModeStore.getState().resetMode();
  });

  describe('constants', () => {
    it('default mode is hybrid', () => {
      expect(DEFAULT_MODE).toBe('hybrid');
    });

    it('supported modes are hybrid and quick_draft', () => {
      expect(SUPPORTED_MODES).toEqual(['hybrid', 'quick_draft']);
    });
  });

  describe('isModeSupported', () => {
    it('returns true for supported modes', () => {
      expect(isModeSupported('hybrid')).toBe(true);
      expect(isModeSupported('quick_draft')).toBe(true);
    });

    it('returns false for deferred modes', () => {
      expect(isModeSupported('heavy_outliner')).toBe(false);
      expect(isModeSupported('discovery')).toBe(false);
      expect(isModeSupported('series')).toBe(false);
    });

    it('returns false for null and undefined', () => {
      expect(isModeSupported(null)).toBe(false);
      expect(isModeSupported(undefined)).toBe(false);
    });
  });

  describe('resolveEffectiveMode', () => {
    it('passes through supported modes', () => {
      expect(resolveEffectiveMode('hybrid')).toBe('hybrid');
      expect(resolveEffectiveMode('quick_draft')).toBe('quick_draft');
    });

    it('falls back to default for deferred modes', () => {
      expect(resolveEffectiveMode('heavy_outliner')).toBe('hybrid');
      expect(resolveEffectiveMode('discovery')).toBe('hybrid');
      expect(resolveEffectiveMode('series')).toBe('hybrid');
    });

    it('falls back to default for null and undefined', () => {
      expect(resolveEffectiveMode(null)).toBe('hybrid');
      expect(resolveEffectiveMode(undefined)).toBe('hybrid');
    });
  });

  describe('getFallbackPolicy', () => {
    it('returns a policy object with correct mode', () => {
      const hybrid = getFallbackPolicy('hybrid');
      expect(hybrid.mode).toBe('hybrid');
      expect(hybrid.is_default).toBe(true);
      expect(hybrid.supported).toBe(true);
      expect(hybrid.stronger_lock_posture).toBe(false);

      const qd = getFallbackPolicy('quick_draft');
      expect(qd.mode).toBe('quick_draft');
      expect(qd.is_default).toBe(false);
      expect(qd.supported).toBe(true);
      expect(qd.stronger_lock_posture).toBe(true);
    });

    it('hybrid and quick_draft have material governance differences', () => {
      const hybrid = getFallbackPolicy('hybrid');
      const qd = getFallbackPolicy('quick_draft');
      // Difference 1: lock posture
      expect(hybrid.stronger_lock_posture).toBe(false);
      expect(qd.stronger_lock_posture).toBe(true);
      // Difference 2: lock before draft
      expect(hybrid.lock_before_draft_required).toBe(false);
      expect(qd.lock_before_draft_required).toBe(true);
      // Difference 3: stale handling
      expect(hybrid.stale_handling).toBe('warning');
      expect(qd.stale_handling).toBe('blocking');
      // Difference 4: readiness threshold
      expect(hybrid.readiness_threshold).toBe('standard');
      expect(qd.readiness_threshold).toBe('strict');
      // Difference 5: review tolerance
      expect(hybrid.review_tolerance).toBe('standard');
      expect(qd.review_tolerance).toBe('strict');
      // Difference 6: unlock warning severity
      expect(hybrid.unlock_warning_severity).toBe('warning');
      expect(qd.unlock_warning_severity).toBe('critical');
    });
  });

  describe('store state', () => {
    it('starts with default mode and no hydration', () => {
      const state = useModeStore.getState();
      expect(state.storedMode).toBe(null);
      expect(state.effectiveMode).toBe('hybrid');
      expect(state.policy).toBe(null);
      expect(state.hydrated).toBe(false);
    });

    it('setMode hydrates the store with a supported mode and real policy', () => {
      const policy = getFallbackPolicy('quick_draft');
      useModeStore.getState().setMode('quick_draft', policy);
      const state = useModeStore.getState();
      expect(state.storedMode).toBe('quick_draft');
      expect(state.effectiveMode).toBe('quick_draft');
      expect(state.hydrated).toBe(true);
      expect(state.policy).not.toBeNull();
      expect(state.policy?.mode).toBe('quick_draft');
    });

    it('setMode does NOT mark hydrated and leaves policy null when no policy is provided', () => {
      useModeStore.getState().setMode('quick_draft');
      const state = useModeStore.getState();
      expect(state.storedMode).toBe('quick_draft');
      expect(state.effectiveMode).toBe('quick_draft');
      expect(state.hydrated).toBe(false);
      // Policy must stay null until the backend provides authoritative data.
      // The frontend must not substitute a client-side fallback as governance truth.
      expect(state.policy).toBeNull();
    });

    it('setMode resolves deferred modes to default (not hydrated without real policy)', () => {
      useModeStore.getState().setMode('heavy_outliner');
      const state = useModeStore.getState();
      expect(state.storedMode).toBe('heavy_outliner');
      expect(state.effectiveMode).toBe('hybrid');
      // Policy remains null — backend has not confirmed governance for this mode.
      expect(state.policy).toBeNull();
      expect(state.hydrated).toBe(false);
    });

    it('setMode with null resolves to default (not hydrated without real policy)', () => {
      useModeStore.getState().setMode(null);
      const state = useModeStore.getState();
      expect(state.storedMode).toBe(null);
      expect(state.effectiveMode).toBe('hybrid');
      expect(state.hydrated).toBe(false);
    });

    it('setMode accepts a policy override', () => {
      const customPolicy = { ...getFallbackPolicy('quick_draft'), description: 'Custom' };
      useModeStore.getState().setMode('quick_draft', customPolicy);
      expect(useModeStore.getState().policy?.description).toBe('Custom');
    });

    it('resetMode clears all state', () => {
      useModeStore.getState().setMode('quick_draft');
      useModeStore.getState().resetMode();
      const state = useModeStore.getState();
      expect(state.storedMode).toBe(null);
      expect(state.effectiveMode).toBe('hybrid');
      expect(state.policy).toBe(null);
      expect(state.hydrated).toBe(false);
    });

    it('persists project mode shape for cross-surface reentry', () => {
      useModeStore.getState().setMode('quick_draft');
      const raw = localStorage.getItem('nw-mode-state');
      expect(raw).toBeTruthy();
      const parsed = JSON.parse(raw ?? '{}');
      expect(parsed.state.storedMode).toBe('quick_draft');
      expect(parsed.state.effectiveMode).toBe('quick_draft');
      // Policy must be null in persisted state when no real backend policy was provided.
      expect(parsed.state.policy).toBeNull();
    });
  });
});
