import { afterEach, describe, expect, it, vi } from 'vitest';

import { ApiError, draftChapterPacket } from '../api/client';

describe('api client governance error handling', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('formats structured governance blockers into an actionable message', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 409,
        statusText: 'Conflict',
        text: async () =>
          JSON.stringify({
            detail: {
              operation: 'draft',
              project_id: 'PROJ-1',
              document_id: 'DOC-1',
              blockers: [
                {
                  reason: 'Planning approval is required before drafting.',
                  source_doc_state: 'governance.readiness',
                  required_action: 'Approve planning checkpoint.',
                },
              ],
              warnings: [],
              mode_context: { active_mode: 'hybrid', posture: 'balanced' },
            },
          }),
      }),
    );

    await expect(draftChapterPacket('DOC-1', 'PROJ-1')).rejects.toMatchObject({
      status: 409,
      message: expect.stringContaining('draft blocked by governance'),
    });
  });

  it('preserves structured payload on ApiError for UI rendering', async () => {
    const payload = {
      operation: 'export',
      project_id: 'PROJ-1',
      blockers: [{ reason: 'QA gate unresolved.' }],
      warnings: [],
      mode_context: { active_mode: 'quick_draft', posture: 'stronger_lock' },
    };
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 503,
        statusText: 'Service Unavailable',
        text: async () => JSON.stringify({ detail: payload }),
      }),
    );

    try {
      await draftChapterPacket('DOC-1', 'PROJ-1');
      throw new Error('Expected ApiError');
    } catch (error) {
      expect(error).toBeInstanceOf(ApiError);
      expect((error as ApiError).payload).toEqual(payload);
    }
  });

  it('promotes nested detail.code into ApiError.errorCode', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 422,
        statusText: 'Unprocessable Entity',
        text: async () =>
          JSON.stringify({
            detail: {
              code: 'invalid_payload',
              reason: 'Missing required field',
            },
          }),
      }),
    );

    try {
      await draftChapterPacket('DOC-1', 'PROJ-1');
      throw new Error('Expected ApiError');
    } catch (error) {
      expect(error).toBeInstanceOf(ApiError);
      expect((error as ApiError).errorCode).toBe('invalid_payload');
    }
  });
});
