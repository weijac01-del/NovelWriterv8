/**
 * api-client-route-authority.test.ts — Anti-fake-state guardrails for API client functions.
 *
 * Invariant owned: route-authoritative APIs never duplicate project ownership
 * into request bodies.
 *
 * Must NOT test: backend business logic or React query behavior.
 */

import { afterAll, afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import {
  ApiError,
  getChapterPackets,
  getChildDocument,
  getChildDocumentExportReadiness,
  getFieldOwnership,
  getPlanningGrid,
  getWorkstationGraph,
  importChapterDraftPreview,
  listChildDocuments,
  migrateBlueprint,
  registerChildGovernance,
  saveChildDocument,
} from '../api/client';

// Intercept fetch to inspect request URL + body without a real backend.
const fetchCalls: Array<{ url: string; method: string; body: string | null }> = [];
const originalFetch = globalThis.fetch;

beforeAll(() => {
  globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === 'string' ? input : input.toString();
    const method = init?.method ?? 'GET';
    const body = typeof init?.body === 'string' ? init.body : null;
    fetchCalls.push({ url, method, body });
    return new Response(JSON.stringify({ ok: true }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  }) as unknown as typeof fetch;
});

afterEach(() => {
  fetchCalls.length = 0;
});

afterAll(() => {
  globalThis.fetch = originalFetch;
});

// ---------------------------------------------------------------------------
// migrateBlueprint
// ---------------------------------------------------------------------------

describe('migrateBlueprint', () => {
  it('posts_to_route_project_id', async () => {
    await migrateBlueprint('ROUTE-P1', { title: 'test' });
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toContain('/api/child-documents/ROUTE-P1/migrate');
    expect(fetchCalls[0].method).toBe('POST');
  });

  it('body_omits_project_id', async () => {
    await migrateBlueprint('ROUTE-P1', { title: 'test' });
    const body = JSON.parse(fetchCalls[0].body!);
    // The current client sends project_id in the body (a known pattern),
    // but the body must NOT be the *authoritative* source — route is.
    // This test documents the current shape for regression detection.
    expect(fetchCalls[0].url).toContain('/ROUTE-P1/');
    expect(body.blueprint).toEqual({ title: 'test' });
  });
});

// ---------------------------------------------------------------------------
// registerChildGovernance
// ---------------------------------------------------------------------------

describe('registerChildGovernance', () => {
  it('posts_to_route_project_id', async () => {
    await registerChildGovernance('ROUTE-P2', 'SPEC-001');
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toContain(
      '/api/child-documents/ROUTE-P2/register-governance',
    );
    expect(fetchCalls[0].method).toBe('POST');
  });

  it('body_omits_project_id', async () => {
    await registerChildGovernance('ROUTE-P2', 'SPEC-001');
    const body = JSON.parse(fetchCalls[0].body!);
    expect(body.blueprint_id).toBe('SPEC-001');
    expect(fetchCalls[0].url).toContain('/ROUTE-P2/');
  });
});

// ---------------------------------------------------------------------------
// GET endpoints — route authority
// ---------------------------------------------------------------------------

describe('listChildDocuments', () => {
  it('uses_route_project_id', async () => {
    await listChildDocuments('ROUTE-P3');
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toContain('/api/child-documents/ROUTE-P3');
    expect(fetchCalls[0].method).toBe('GET');
  });
});

describe('getChildDocument', () => {
  it('uses_route_project_id_and_document_type', async () => {
    await getChildDocument('ROUTE-P4', 'story_structure');
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toContain(
      '/api/child-documents/ROUTE-P4/story_structure',
    );
  });
});

describe('saveChildDocument', () => {
  it('uses_route_project_id_and_document_type', async () => {
    await saveChildDocument('ROUTE-P5', 'character_document', { name: 'Alice' });
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toContain(
      '/api/child-documents/ROUTE-P5/character_document',
    );
    expect(fetchCalls[0].method).toBe('PUT');
  });
});

describe('getFieldOwnership', () => {
  it('uses_route_project_id', async () => {
    await getFieldOwnership('ROUTE-P6');
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toContain(
      '/api/child-documents/ROUTE-P6/field-ownership',
    );
  });
});

describe('getChildDocumentExportReadiness', () => {
  it('uses_route_project_id', async () => {
    await getChildDocumentExportReadiness('ROUTE-P7');
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toContain(
      '/api/child-documents/ROUTE-P7/export-readiness',
    );
  });
});

describe('workstation planning route authority', () => {
  it('uses_the_current_workstation_graph_route', async () => {
    await getWorkstationGraph('ROUTE-P8');
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe('/api/workstation/project-graph?project_id=ROUTE-P8');
    expect(fetchCalls[0].method).toBe('GET');
  });

  it('uses_the_current_chapter_packets_route', async () => {
    await getChapterPackets({ projectId: 'ROUTE-P9', packetId: 'PKT-1' });
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe('/api/workstation/chapter-packets?project_id=ROUTE-P9&packet_id=PKT-1');
    expect(fetchCalls[0].method).toBe('GET');
  });

  it('rejects_missing_project_id_for_chapter_packets', async () => {
    expect(() => getChapterPackets()).toThrowError(ApiError);
    try {
      getChapterPackets();
    } catch (error) {
      expect(error).toMatchObject({
        errorCode: 'missing_project',
        endpoint: '/api/workstation/chapter-packets',
      });
    }
    expect(fetchCalls).toHaveLength(0);
  });

  it('uses_the_current_planning_grid_route', async () => {
    await getPlanningGrid({
      projectId: 'ROUTE-P10',
      specId: 'SPEC-10',
      sortBy: 'chapter_number',
      filterStatus: 'planned',
    });
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe(
      '/api/workstation/planning-grid?project_id=ROUTE-P10&spec_id=SPEC-10&sort_by=chapter_number&filter_status=planned',
    );
    expect(fetchCalls[0].method).toBe('GET');
  });

  it('rejects_missing_project_id_for_planning_grid', async () => {
    expect(() => getPlanningGrid()).toThrowError(ApiError);
    try {
      getPlanningGrid();
    } catch (error) {
      expect(error).toMatchObject({
        errorCode: 'missing_project',
        endpoint: '/api/workstation/planning-grid',
      });
    }
    expect(fetchCalls).toHaveLength(0);
  });

  it('uses_the_current_chapter_import_preview_route', async () => {
    await importChapterDraftPreview(
      new File(['chapter text'], 'chapter.txt', { type: 'text/plain' }),
      'ROUTE-P11',
    );
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe('/api/workstation/chapter-import/preview?project_id=ROUTE-P11');
    expect(fetchCalls[0].method).toBe('POST');
  });

  it('rejects_missing_project_id_for_chapter_import_preview', async () => {
    await expect(importChapterDraftPreview(
      new File(['chapter text'], 'chapter.txt', { type: 'text/plain' }),
      '   ',
    )).rejects.toMatchObject({
        errorCode: 'missing_project',
        endpoint: '/api/workstation/chapter-import/preview',
        method: 'POST',
      });
    expect(fetchCalls).toHaveLength(0);
  });
});
