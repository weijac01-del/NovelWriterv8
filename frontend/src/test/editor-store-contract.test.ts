/**
 * editor-store-contract.test.ts
 *
 * Tests for editorStore.ts against the FAIL-CLOSED contract.
 *
 * The store currently defaults mode to 'structured', which means it carries a
 * mode assumption before any editor profile is known.  These tests assert the
 * CORRECT post-demolition behavior:
 *
 *   - The initial mode must NOT be 'structured' (should be null or a sentinel)
 *   - resetForNewArtifact must NOT reset mode to 'structured'
 *   - loadArtifact must NOT change mode (mode is profile-driven externally)
 *
 * Tests that assert "not 'structured'" WILL FAIL on the pre-demolition code
 * and MUST pass after the architecture fix.
 *
 * Other lifecycle tests (setMode, payload management) are also included and
 * should pass both before and after demolition.
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { useEditorStore, type EditorMode } from '../store/editorStore';

beforeEach(() => {
  useEditorStore.getState().resetForNewArtifact();
});

// ── B3: Fail-closed initial mode (WILL FAIL pre-demolition) ──────────────────

describe('editorStore — fail-closed initial mode contract (WILL FAIL pre-demolition)', () => {
  it('initial mode must not be structured before any profile is loaded', () => {
    // After demolition, INITIAL_STATE.mode must be null or a sentinel value so that
    // the editor does not assume a family before profile truth is known.
    // 'structured' as a default is a silent assumption that the profile will always
    // return structured — which breaks the fail-closed contract.
    // This test WILL FAIL on the pre-demolition code (mode === 'structured') and
    // MUST pass after the architecture fix changes INITIAL_STATE.mode to null.
    expect(useEditorStore.getState().mode).not.toBe('structured');
  });

  it('resetForNewArtifact must not reset mode to structured', () => {
    // After demolition, resetForNewArtifact must return mode to null or a sentinel,
    // not to 'structured'. Returning to 'structured' reinstates the same pre-profile
    // assumption on every artifact navigation, bypassing the fail-closed contract.
    useEditorStore.getState().setMode('manuscript');
    useEditorStore.getState().resetForNewArtifact();

    // WILL FAIL pre-demolition: mode goes back to 'structured' on reset
    expect(useEditorStore.getState().mode).not.toBe('structured');
  });
});

// ── setMode: mode transitions ─────────────────────────────────────────────────

describe('editorStore — setMode lifecycle', () => {
  it('setMode updates mode to manuscript', () => {
    useEditorStore.getState().setMode('manuscript');
    expect(useEditorStore.getState().mode).toBe('manuscript');
  });

  it('setMode updates mode to raw', () => {
    useEditorStore.getState().setMode('raw');
    expect(useEditorStore.getState().mode).toBe('raw');
  });

  it('setMode updates mode to structured', () => {
    useEditorStore.getState().setMode('manuscript');
    useEditorStore.getState().setMode('structured');
    expect(useEditorStore.getState().mode).toBe('structured');
  });

  it('setMode accepts all valid EditorMode values without throwing', () => {
    const modes: EditorMode[] = ['structured', 'manuscript', 'raw'];
    for (const mode of modes) {
      expect(() => useEditorStore.getState().setMode(mode)).not.toThrow();
      expect(useEditorStore.getState().mode).toBe(mode);
    }
  });
});

// ── loadArtifact: must not change mode ───────────────────────────────────────

describe('editorStore — loadArtifact must not touch mode', () => {
  it('loadArtifact does not change the current mode — mode is profile-driven externally', () => {
    useEditorStore.getState().setMode('manuscript');
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'NEW-001', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-01', summary: 'new' },
      lock_status: 'unlocked',
    } as never);
    // loadArtifact must NOT change mode — mode is controlled by the editor profile,
    // set externally by the page after the profile query resolves.
    expect(useEditorStore.getState().mode).toBe('manuscript');
  });

  it('loadArtifact sets loadedArtifactId from metadata.id', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'EXPECTED-ID', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'unlocked',
    } as never);
    expect(useEditorStore.getState().loadedArtifactId).toBe('EXPECTED-ID');
  });

  it('loadArtifact sets isLocked when lock_status is locked', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'LOCKED-001', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'locked',
    } as never);
    expect(useEditorStore.getState().isLocked).toBe(true);
  });

  it('loadArtifact sets isLocked to false when lock_status is unlocked', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'UNLOCKED-001', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'unlocked',
    } as never);
    expect(useEditorStore.getState().isLocked).toBe(false);
  });
});

// ── resetForNewArtifact: artifact isolation ───────────────────────────────────

describe('editorStore — resetForNewArtifact artifact isolation', () => {
  it('clears loadedArtifactId to null', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'OLD-ID', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'unlocked',
    } as never);
    useEditorStore.getState().resetForNewArtifact();
    expect(useEditorStore.getState().loadedArtifactId).toBeNull();
  });

  it('clears isDirty to false', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'DIRTY-001', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'unlocked',
    } as never);
    useEditorStore.getState().updatePayload('{"changed": true}');
    expect(useEditorStore.getState().isDirty).toBe(true);
    useEditorStore.getState().resetForNewArtifact();
    expect(useEditorStore.getState().isDirty).toBe(false);
  });

  it('clears validationErrors', () => {
    useEditorStore.getState().setValidationErrors([{ field: 'x', message: 'err', type: 'test' }]);
    useEditorStore.getState().resetForNewArtifact();
    expect(useEditorStore.getState().validationErrors).toHaveLength(0);
  });
});

// ── Payload lifecycle ─────────────────────────────────────────────────────────

describe('editorStore — payload lifecycle', () => {
  it('isDirty starts as false after reset', () => {
    expect(useEditorStore.getState().isDirty).toBe(false);
  });

  it('updatePayload sets isDirty to true when payload differs from original', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'A-001', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'unlocked',
    } as never);
    const original = useEditorStore.getState().originalPayload;
    useEditorStore.getState().updatePayload(original + '\n// changed');
    expect(useEditorStore.getState().isDirty).toBe(true);
  });

  it('updatePayload does not set isDirty when payload matches original', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'A-001', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'unlocked',
    } as never);
    const original = useEditorStore.getState().originalPayload;
    useEditorStore.getState().updatePayload(original);
    expect(useEditorStore.getState().isDirty).toBe(false);
  });

  it('discardChanges restores original payload and clears isDirty', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'A-001', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'unlocked',
    } as never);
    const original = useEditorStore.getState().originalPayload;
    useEditorStore.getState().updatePayload(original + '\n// changed');
    useEditorStore.getState().discardChanges();

    expect(useEditorStore.getState().isDirty).toBe(false);
    expect(useEditorStore.getState().editedPayload).toBe(original);
  });

  it('resetDirty promotes editedPayload to originalPayload', () => {
    useEditorStore.getState().loadArtifact({
      metadata: { id: 'A-001', type: 'novel_spec', status: 'ready', version: '1', created: '', updated: '', summary: '' },
      lock_status: 'unlocked',
    } as never);
    const modified = '{"modified": true}';
    useEditorStore.getState().updatePayload(modified);
    useEditorStore.getState().resetDirty();

    expect(useEditorStore.getState().isDirty).toBe(false);
    expect(useEditorStore.getState().originalPayload).toBe(modified);
  });
});
