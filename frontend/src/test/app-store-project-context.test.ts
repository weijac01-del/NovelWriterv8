/**
 * app-store-project-context.test.ts — Anti-fake-state guardrails for appStore project context.
 *
 * Invariant owned: current project, last project, and provisional context
 * remain distinct.
 *
 * Must NOT test: rail collapse, toast behavior, or persistence internals
 * unrelated to project context.
 */

import { beforeEach, describe, expect, it } from 'vitest';
import { useAppStore } from '../store/appStore';
import type { ProjectRecord } from '../types/api';

const FULL_RECORD: ProjectRecord = {
  project_id: 'PROJ-A',
  title: 'Project Alpha',
  status: 'active',
  workflow_mode: 'hybrid',
  run_id: null,
  spec_id: null,
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
  is_demo: false,
};

describe('appStore project context', () => {
  beforeEach(() => {
    useAppStore.setState({
      currentProjectId: null,
      currentProjectTitle: null,
      currentProjectRecord: null,
      lastProjectId: null,
    });
  });

  it('setCurrentProject_record_sets_current_and_last_project_identity', () => {
    useAppStore.getState().setCurrentProject(FULL_RECORD);

    const state = useAppStore.getState();
    expect(state.currentProjectId).toBe('PROJ-A');
    expect(state.currentProjectTitle).toBe('Project Alpha');
    expect(state.currentProjectRecord).toMatchObject({ project_id: 'PROJ-A' });
    expect(state.lastProjectId).toBe('PROJ-A');
  });

  it('clearCurrentProject_clears_current_without_reactivating_last_project', () => {
    useAppStore.getState().setCurrentProject(FULL_RECORD);
    useAppStore.getState().clearCurrentProject();

    const state = useAppStore.getState();
    expect(state.currentProjectId).toBeNull();
    expect(state.currentProjectTitle).toBeNull();
    expect(state.currentProjectRecord).toBeNull();
    // lastProjectId preserved for reentry
    expect(state.lastProjectId).toBe('PROJ-A');
  });

  it('setLastProjectId_does_not_create_active_project_context', () => {
    useAppStore.getState().setLastProjectId('PROJ-B');

    const state = useAppStore.getState();
    expect(state.lastProjectId).toBe('PROJ-B');
    expect(state.currentProjectId).toBeNull();
    expect(state.currentProjectRecord).toBeNull();
  });

  it('setCurrentProject_same_id_updates_title_without_losing_record_fields', () => {
    useAppStore.getState().setCurrentProject(FULL_RECORD);
    useAppStore.getState().setCurrentProject('PROJ-A', 'Renamed Alpha');

    const state = useAppStore.getState();
    expect(state.currentProjectTitle).toBe('Renamed Alpha');
    // Record fields preserved from the existing record
    expect(state.currentProjectRecord?.status).toBe('active');
    expect(state.currentProjectRecord?.workflow_mode).toBe('hybrid');
  });

  it('setCurrentProject_new_id_does_not_inherit_unrelated_record_fields', () => {
    useAppStore.getState().setCurrentProject(FULL_RECORD);
    useAppStore.getState().setCurrentProject('PROJ-C', 'Gamma');

    const state = useAppStore.getState();
    expect(state.currentProjectId).toBe('PROJ-C');
    expect(state.currentProjectTitle).toBe('Gamma');
    // New string-based project does not invent a resolved record before fetch
    expect(state.currentProjectRecord).toBeNull();
  });

  it('setCurrentProject_null_behaves_like_clear_for_active_context', () => {
    useAppStore.getState().setCurrentProject(FULL_RECORD);
    useAppStore.getState().setCurrentProject(null);

    const state = useAppStore.getState();
    expect(state.currentProjectId).toBeNull();
    expect(state.currentProjectRecord).toBeNull();
    // lastProjectId preserved
    expect(state.lastProjectId).toBe('PROJ-A');
  });

  it('clearCurrentProject_preserves_lastProjectId_for_reentry_only', () => {
    useAppStore.getState().setCurrentProject(FULL_RECORD);
    useAppStore.getState().clearCurrentProject();

    const state = useAppStore.getState();
    expect(state.lastProjectId).toBe('PROJ-A');
    // But current context is fully cleared
    expect(state.currentProjectId).toBeNull();
    expect(state.currentProjectTitle).toBeNull();
  });

  it('clearCurrentProject_with_preserveLastProjectId_false_does_not_retain_stale_id', () => {
    useAppStore.getState().setCurrentProject(FULL_RECORD);
    // Simulate what happens when a project is detected as invalid/deleted
    useAppStore.getState().clearCurrentProject({ preserveLastProjectId: false });

    const state = useAppStore.getState();
    expect(state.currentProjectId).toBeNull();
    expect(state.currentProjectTitle).toBeNull();
    expect(state.currentProjectRecord).toBeNull();
    // The deleted project ID must NOT be preserved in lastProjectId
    expect(state.lastProjectId).toBeNull();
  });

  it('rehydrated_lastProjectId_alone_does_not_make_project_commands_available', () => {
    // Simulate rehydration from localStorage
    useAppStore.setState({ lastProjectId: 'PROJ-STALE' });

    const state = useAppStore.getState();
    expect(state.lastProjectId).toBe('PROJ-STALE');
    expect(state.currentProjectId).toBeNull();
    // No active project context from stale lastProjectId
    expect(state.currentProjectRecord).toBeNull();
  });

  it('provisional_string_project_does_not_claim_demo_or_run_identity', () => {
    useAppStore.getState().setCurrentProject('PROJ-X', 'Provisional');

    const state = useAppStore.getState();
    expect(state.currentProjectId).toBe('PROJ-X');
    expect(state.currentProjectTitle).toBe('Provisional');
    expect(state.currentProjectRecord).toBeNull();
  });
});
