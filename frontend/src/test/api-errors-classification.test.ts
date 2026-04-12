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

  it('accepts structured error code from payload when errorCode field is absent', () => {
    const err = {
      status: 422,
      endpoint: '/api/child-documents/PROJ-1/story_structure',
      payload: { code: 'invalid_payload' },
    };
    expect(classifyApiError(err)).toBe('invalid_payload');
  });

  it('accepts structured nested detail codes for missing-project responses', () => {
    const err = new ApiError(
      404,
      'Project not found',
      { detail: { code: 'missing_project', message: 'Project not found', project_id: 'PROJ-404' } },
      '/api/projects/PROJ-404',
      'GET',
    );
    expect(classifyApiError(err)).toBe('missing_project');
  });


  it('treats unstructured missing-project errors as missing_project for invalid-context gates', () => {
    const err = new Error('missing project');
    expect(classifyApiError(err)).toBe('missing_project');
  });
});
