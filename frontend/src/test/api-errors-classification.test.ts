import { describe, expect, it } from 'vitest';

import { ApiError } from '../api/client';
import { classifyApiError } from '../utils/apiErrors';

describe('api error classification', () => {
  it('prefers explicit backend error codes when present', () => {
    const err = new ApiError(
      404,
      'Not Found',
      { detail: 'missing', error_code: 'feature_unavailable' },
      '/api/projects/PROJ-1/planning-grid',
      'GET',
      'feature_unavailable',
    );
    expect(classifyApiError(err)).toBe('feature_unavailable');
  });

  it('keeps missing-project 404 distinct from feature-unavailable', () => {
    const err = new ApiError(404, 'Not Found', { detail: 'Project not found' }, '/api/projects/PROJ-404');
    expect(classifyApiError(err)).toBe('missing_project');
  });

  it('uses endpoint-aware fallback only when structured code is absent', () => {
    const err = new ApiError(404, 'Not Found', { detail: 'Not found' }, '/api/workstation/planning-grid');
    expect(classifyApiError(err)).toBe('feature_unavailable');
  });
});
