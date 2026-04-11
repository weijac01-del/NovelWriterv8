import { describe, expect, it } from 'vitest';
import { rewriteProjectScopedPath } from '../utils/projectRoutes';

describe('rewriteProjectScopedPath', () => {
  it('rewrites project-scoped return targets to the newly selected project', () => {
    expect(
      rewriteProjectScopedPath('/workstation?project_id=PROJ-OLD&artifact_id=SPEC-1', 'PROJ-NEW'),
    ).toBe('/workstation?project_id=PROJ-NEW&artifact_id=SPEC-1');
  });

  it('leaves non-project routes unchanged', () => {
    expect(rewriteProjectScopedPath('/settings?tab=appearance', 'PROJ-NEW')).toBe('/settings?tab=appearance');
  });
});
