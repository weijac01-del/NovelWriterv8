/**
 * project-routes.test.ts — Anti-fake-state guardrails for projectRoutes helpers.
 *
 * Invariant owned: project query parameters are explicit, preserved
 * correctly, and removed when ownership is absent.
 *
 * Must NOT test: page rendering, history behavior, or data fetching.
 */

import { describe, expect, it } from 'vitest';
import {
  buildProjectPath,
  getProjectIdFromSearch,
  isProjectFacingPath,
} from '../utils/projectRoutes';

// ---------------------------------------------------------------------------
// getProjectIdFromSearch
// ---------------------------------------------------------------------------

describe('getProjectIdFromSearch', () => {
  it('returns_value', () => {
    expect(getProjectIdFromSearch('?project_id=PROJ-001')).toBe('PROJ-001');
  });

  it('returns_null_for_blank_or_whitespace', () => {
    expect(getProjectIdFromSearch('')).toBeNull();
    expect(getProjectIdFromSearch('?project_id=')).toBeNull();
    expect(getProjectIdFromSearch('?project_id=  ')).toBeNull();
  });
});

// ---------------------------------------------------------------------------
// buildProjectPath
// ---------------------------------------------------------------------------

describe('buildProjectPath', () => {
  it('adds_project_id_when_provided', () => {
    expect(buildProjectPath('/dashboard', 'PROJ-001')).toBe(
      '/dashboard?project_id=PROJ-001',
    );
  });

  it('removes_project_id_when_null', () => {
    expect(buildProjectPath('/dashboard?project_id=OLD', null)).toBe(
      '/dashboard',
    );
  });

  it('replaces_existing_project_id_without_duplicating', () => {
    const result = buildProjectPath('/dashboard?project_id=OLD', 'NEW');
    expect(result).toBe('/dashboard?project_id=NEW');
    // Ensure no duplicate param
    const params = new URLSearchParams(result.split('?')[1]);
    expect(params.getAll('project_id')).toHaveLength(1);
  });

  it('preserves_unrelated_query_params', () => {
    const result = buildProjectPath('/runs?filter=active', 'PROJ-001');
    const params = new URLSearchParams(result.split('?')[1]);
    expect(params.get('project_id')).toBe('PROJ-001');
    expect(params.get('filter')).toBe('active');
  });

  it('drops_blank_extra_params', () => {
    const result = buildProjectPath('/dashboard', 'PROJ-001', {
      tab: 'overview',
      empty: '',
      nully: null,
    });
    const params = new URLSearchParams(result.split('?')[1]);
    expect(params.get('project_id')).toBe('PROJ-001');
    expect(params.get('tab')).toBe('overview');
    expect(params.has('empty')).toBe(false);
    expect(params.has('nully')).toBe(false);
  });
});

// ---------------------------------------------------------------------------
// isProjectFacingPath
// ---------------------------------------------------------------------------

describe('isProjectFacingPath', () => {
  it('true_for_project_surfaces', () => {
    expect(isProjectFacingPath('/dashboard')).toBe(true);
    expect(isProjectFacingPath('/runs')).toBe(true);
    expect(isProjectFacingPath('/artifacts')).toBe(true);
    expect(isProjectFacingPath('/workstation')).toBe(true);
    expect(isProjectFacingPath('/planning')).toBe(true);
    expect(isProjectFacingPath('/analytics')).toBe(true);
  });

  it('false_for_global_surfaces', () => {
    expect(isProjectFacingPath('/projects')).toBe(false);
    expect(isProjectFacingPath('/new-project')).toBe(false);
    expect(isProjectFacingPath('/settings')).toBe(false);
    expect(isProjectFacingPath('/search')).toBe(false);
    expect(isProjectFacingPath('/')).toBe(false);
  });

  it('true_for_nested_editor_and_compare_paths', () => {
    expect(isProjectFacingPath('/editor/ART-001')).toBe(true);
    expect(isProjectFacingPath('/compare/ART-001/rev-1')).toBe(true);
  });
});
