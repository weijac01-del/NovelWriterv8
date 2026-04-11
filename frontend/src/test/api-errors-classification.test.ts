import { describe, expect, it } from 'vitest';

import { ApiError } from '../api/client';
import { classifyApiError } from '../utils/apiErrors';

describe('api error classification', () => {
  it('uses endpoint metadata for feature-unavailable 404s', () => {
    const err = new ApiError(404, 'Not Found', { detail: 'missing' }, '/api/projects/PROJ-1/planning-grid');
    expect(classifyApiError(err)).toBe('feature_unavailable');
  });

  it('keeps missing-project 404 distinct from feature-unavailable', () => {
    const err = new ApiError(404, 'Not Found', { detail: 'Project not found' }, '/api/projects/PROJ-404');
    expect(classifyApiError(err)).toBe('missing_project');
  });
});
