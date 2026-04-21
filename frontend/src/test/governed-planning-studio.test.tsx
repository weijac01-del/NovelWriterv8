/**
 * Tests that Planning Studio (PlanningHubPage) renders PlanningTemplateGuide
 * when the governed planning_studio bundle provides templates — verifying
 * the integration is real, not a no-op.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { GovernedContentProvider } from '../components/governed/GovernedContentProvider';
import { PlanningHubPage } from '../pages/PlanningHubPage';
import type { GovernedSurfaceBundle } from '../types/api';

function makeBundle(
  surface: string,
  items: GovernedSurfaceBundle['items'],
): GovernedSurfaceBundle {
  return {
    bundle_id: `${surface}-bundle`,
    surface,
    schema_version: 'content.runtime-bundle.v1',
    description: `${surface} test bundle`,
    compactness_model: {},
    items,
  };
}

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-1', type: 'novel_spec', lock_status: 'unlocked', revision_count: 1 }],
  }),
  getPlanningGrid: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    rows: [],
    sequence_notes: '',
    planning_notes: '',
  }),
  getChapterPackets: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'SPEC-1',
    packets: [
      {
        packet_id: 'PKT-001',
        chapter_number: 1,
        title: 'Chapter 1',
        queue_state: 'planned',
        governed_by_spec_revision_id: 'SPEC-1',
        structure_artifact_id: null,
        scene_plan_artifact_id: null,
        governing_matrix: null,
        mode_metadata: null,
        governance: null,
        compiled_governing_snapshot: null,
        planning_snapshot: null,
        chapter_brief: null,
        chapter_draft: null,
      },
    ],
    release_state: { ready: false, approved_count: 0, total_count: 1, blockers: [] },
  }),
  getPlanningStaleQueue: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', count: 0, chapters: [] }),
  getRefreshPreflight: vi.fn().mockResolvedValue({ requires_manual_edit_loss_warning: false, reason: 'n/a', project_id: 'PROJ-001', chapter_id: 'CH-1', packet_id: 'PKT-1', manual_word_count: 0 }),
  composeChapter: vi.fn(),
  refreshChapter: vi.fn(),
  getChapterComposeRun: vi.fn(),
  getChapterRefreshRun: vi.fn(),
  bootstrapChapterPackets: vi.fn(),
  updatePlanningRow: vi.fn(),
  updateChapterPacketPlanning: vi.fn(),
  updatePlanningDocumentNotes: vi.fn(),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Test Project',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({ isSpecLocked: false }),
}));

const PLANNING_STUDIO_BUNDLE: GovernedSurfaceBundle = makeBundle('planning_studio', [
    {
      asset_id: 'chapter_packet',
      family: 'templates',
      subfamily: 'planning_templates',
      kind: 'planning_template',
      label: 'Chapter Packet',
      summary: 'Chapter drafting guidance',
      visibility: 'user_visible',
      runtime_roles: ['template'],
      source_asset_path: 'content/test/chapter_packet.json',
      data: {
        field_group_labels: ['Opening Hook', 'Scene Goals', 'Turning Point', 'Chapter Close', 'planning_notes'],
        read_only_surfaces: [],
      },
    },
    {
      asset_id: 'scene_card',
      family: 'templates',
      subfamily: 'planning_templates',
      kind: 'planning_template',
      label: 'Scene Card',
      summary: 'Scene intent and beat targets',
      visibility: 'user_visible',
      runtime_roles: ['template'],
      source_asset_path: 'content/test/scene_card.json',
      data: {
        field_group_labels: ['Scene Intent', 'Beat Target', 'POV Anchor'],
        read_only_surfaces: [],
      },
    },
  ],
);

const EMPTY_BUNDLE: GovernedSurfaceBundle = makeBundle('blueprint', []);

function mockFetchWithBundle(bundleMap: Record<string, GovernedSurfaceBundle | null>) {
  vi.stubGlobal('fetch', vi.fn((url: string) => {
    const surface = (url as string).split('/').pop() ?? '';
    const bundle = bundleMap[surface] ?? null;
    if (!bundle) {
      return Promise.resolve({ ok: false, status: 404, statusText: 'Not Found', json: () => Promise.resolve({}) });
    }
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(bundle) });
  }));
}

function renderPlanningHub() {
  return renderWithProviders(
    <GovernedContentProvider>
      <PlanningHubPage />
    </GovernedContentProvider>,
    ['/planning?project_id=PROJ-001'],
    { project: { project_id: 'PROJ-001', title: 'Test Project', status: 'active', workflow_mode: 'hybrid', run_id: null, spec_id: null, created_at: '', updated_at: '', is_demo: false } },
  );
}

describe('Planning Studio — governed template guide integration', () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });

  it('shows the Planning Studio surface without crashing when no bundle', async () => {
    mockFetchWithBundle({});
    renderPlanningHub();
    expect(await screen.findByText('Planning Studio')).toBeInTheDocument();
  });

  it('renders PlanningTemplateGuide for chapter_packet when bundle provides templates', async () => {
    mockFetchWithBundle({
      planning_studio: PLANNING_STUDIO_BUNDLE,
      blueprint: EMPTY_BUNDLE,
      guided_workflow: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    renderPlanningHub();

    // Wait for the governed bundle to load and the component to render
    await waitFor(() => {
      expect(screen.queryByTestId('planning-template-guide-chapter_packet')).toBeInTheDocument();
    }, { timeout: 3000 });

    const guide = screen.getByTestId('planning-template-guide-chapter_packet');
    expect(guide).toBeInTheDocument();
  });

  it('renders governed field group labels for chapter_packet template', async () => {
    mockFetchWithBundle({
      planning_studio: PLANNING_STUDIO_BUNDLE,
      blueprint: EMPTY_BUNDLE,
      guided_workflow: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    renderPlanningHub();

    await waitFor(() => {
      expect(screen.queryByTestId('planning-template-guide-chapter_packet')).toBeInTheDocument();
    }, { timeout: 3000 });

    expect(screen.getByText('Opening Hook')).toBeInTheDocument();
    expect(screen.getByText('Scene Goals')).toBeInTheDocument();
    expect(screen.getByText('Turning Point')).toBeInTheDocument();
    expect(screen.getByText('Chapter Close')).toBeInTheDocument();
    expect(screen.queryByText('planning_notes')).not.toBeInTheDocument();
    expect(screen.getByTestId('planning-template-guide-contract-note-chapter_packet')).toHaveTextContent(
      'Live writes in Planning Studio persist only: title, planning_notes.',
    );
    expect(screen.getByTestId('planning-document-contract-chapter_packet')).toHaveTextContent(
      'Planning Studio edits only packet title and planning notes',
    );
  });

  it('does not render PlanningTemplateGuide when bundle is absent (degraded mode)', async () => {
    mockFetchWithBundle({});
    renderPlanningHub();

    // Wait for the Planning Studio header to confirm the page rendered
    await screen.findByText('Planning Studio');

    // Wait for React Query data to arrive (chapter packet)
    await waitFor(() => {
      expect(screen.queryByTestId('planning-template-guide-chapter_packet')).toBeNull();
    }, { timeout: 3000 });

    // Guide should NOT appear without a bundle — component collapses silently in degraded mode
    expect(screen.queryByTestId('planning-template-guide-scene_card')).not.toBeInTheDocument();
  });
});
