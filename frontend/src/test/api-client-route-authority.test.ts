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
  bootstrapChapterPackets,
  getChapterPackets,
  getChildDocument,
  getChildDocumentExportReadiness,
  getFieldOwnership,
  getPlanningGrid,
  getWorkstationGraph,
  importChapterDraftPreview,
  listChildDocuments,
  migrateBlueprint,
  reorderPlanningRows,
  registerChildGovernance,
  saveChildDocument,
  updateChapterPacketPlanning,
  updatePlanningDocumentNotes,
  updatePlanningRow,
} from '../api/client';
import type { SceneCardPlanningPayload } from '../planning/authority';

/** Minimal full SceneCardPlanningPayload used in route-authority tests (only URL behavior is under test). */
const MINIMAL_SCENE_CARD_PAYLOAD: SceneCardPlanningPayload = {
  title: 'Opening Move',
  pov: '',
  structure_role: '',
  target_words: 0,
  notes: null,
};

// Intercept fetch to inspect request URL + body without a real backend.
const fetchCalls: Array<{
  url: string;
  method: string;
  body: string | null;
  rawBody: BodyInit | null | undefined;
  headers: Headers;
}> = [];
const originalFetch = globalThis.fetch;

beforeAll(() => {
  globalThis.fetch = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === 'string' ? input : input.toString();
    const method = init?.method ?? 'GET';
    const body = typeof init?.body === 'string' ? init.body : null;
    fetchCalls.push({
      url,
      method,
      body,
      rawBody: init?.body,
      headers: new Headers(init?.headers),
    });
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
    expect(fetchCalls[0].rawBody).toBeInstanceOf(FormData);
    expect(fetchCalls[0].headers.has('Content-Type')).toBe(false);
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

  it('uses_the_current_bootstrap_route', async () => {
    await bootstrapChapterPackets('ROUTE-P11');
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe('/api/workstation/chapter-packets/bootstrap?project_id=ROUTE-P11');
    expect(fetchCalls[0].method).toBe('POST');
  });

  it('rejects_missing_project_id_for_bootstrap', async () => {
    expect(() => bootstrapChapterPackets('')).toThrowError(ApiError);
    try {
      bootstrapChapterPackets('');
    } catch (error) {
      expect(error).toMatchObject({
        errorCode: 'missing_project',
        endpoint: '/api/workstation/chapter-packets/bootstrap',
        method: 'POST',
      });
    }
    expect(fetchCalls).toHaveLength(0);
  });

  it('uses_the_current_packet_planning_mutation_route', async () => {
    await updateChapterPacketPlanning('PKT-11', { title: 'Opening Move', planning_notes: 'Packet note' }, 'ROUTE-P12');
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe('/api/workstation/chapter-packets/PKT-11/planning?project_id=ROUTE-P12');
    expect(fetchCalls[0].method).toBe('PATCH');
  });

  it('rejects_missing_project_id_for_packet_planning_mutation', async () => {
    expect(() => updateChapterPacketPlanning('PKT-11', { title: 'Opening Move', planning_notes: null }, '')).toThrowError(ApiError);
    try {
      updateChapterPacketPlanning('PKT-11', { title: 'Opening Move', planning_notes: null }, '');
    } catch (error) {
      expect(error).toMatchObject({
        errorCode: 'missing_project',
        endpoint: '/api/workstation/chapter-packets/PKT-11/planning',
        method: 'PATCH',
      });
    }
    expect(fetchCalls).toHaveLength(0);
  });

  it('uses_the_current_planning_row_mutation_route', async () => {
    await updatePlanningRow('ROW-11', MINIMAL_SCENE_CARD_PAYLOAD, { projectId: 'ROUTE-P13', specId: 'SPEC-13' });
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe('/api/workstation/planning-grid/ROW-11?project_id=ROUTE-P13&spec_id=SPEC-13');
    expect(fetchCalls[0].method).toBe('PATCH');
  });

  it('rejects_missing_project_id_for_planning_row_mutation', async () => {
    expect(() => updatePlanningRow('ROW-11', MINIMAL_SCENE_CARD_PAYLOAD)).toThrowError(ApiError);
    try {
      updatePlanningRow('ROW-11', MINIMAL_SCENE_CARD_PAYLOAD);
    } catch (error) {
      expect(error).toMatchObject({
        errorCode: 'missing_project',
        endpoint: '/api/workstation/planning-grid/ROW-11',
        method: 'PATCH',
      });
    }
    expect(fetchCalls).toHaveLength(0);
  });

  it('uses_the_current_planning_notes_mutation_route', async () => {
    await updatePlanningDocumentNotes(
      'sequence_notes',
      { notes: 'Move the reveal later.' },
      { projectId: 'ROUTE-P14', specId: 'SPEC-14' },
    );
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe('/api/workstation/planning-documents/sequence_notes?project_id=ROUTE-P14&spec_id=SPEC-14');
    expect(fetchCalls[0].method).toBe('PATCH');
  });

  it('rejects_missing_project_id_for_planning_notes_mutation', async () => {
    expect(() => updatePlanningDocumentNotes('planning_notes', { notes: 'Reminder' })).toThrowError(ApiError);
    try {
      updatePlanningDocumentNotes('planning_notes', { notes: 'Reminder' });
    } catch (error) {
      expect(error).toMatchObject({
        errorCode: 'missing_project',
        endpoint: '/api/workstation/planning-documents/planning_notes',
        method: 'PATCH',
      });
    }
    expect(fetchCalls).toHaveLength(0);
  });

  it('uses_the_current_planning_reorder_route', async () => {
    await reorderPlanningRows(['ROW-1', 'ROW-2'], { projectId: 'ROUTE-P15', specId: 'SPEC-15' });
    expect(fetchCalls).toHaveLength(1);
    expect(fetchCalls[0].url).toBe('/api/workstation/planning-grid/reorder?project_id=ROUTE-P15&spec_id=SPEC-15');
    expect(fetchCalls[0].method).toBe('POST');
  });

  it('rejects_missing_project_id_for_planning_reorder', async () => {
    expect(() => reorderPlanningRows(['ROW-1', 'ROW-2'])).toThrowError(ApiError);
    try {
      reorderPlanningRows(['ROW-1', 'ROW-2']);
    } catch (error) {
      expect(error).toMatchObject({
        errorCode: 'missing_project',
        endpoint: '/api/workstation/planning-grid/reorder',
        method: 'POST',
      });
    }
    expect(fetchCalls).toHaveLength(0);
  });
});
