/**
 * Tests that BlueprintPage uses governed section focus points from the
 * blueprint bundle when available, and falls back to hardcoded values
 * only when the bundle is absent.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { GovernedContentProvider } from '../components/governed/GovernedContentProvider';
import { BlueprintPage } from '../pages/BlueprintPage';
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
    artifacts: [
      {
        artifact_id: 'SPEC-001',
        type: 'novel_spec',
        lock_status: 'unlocked',
        revision_count: 1,
        story_architecture: { framework_id: 'save_the_cat' },
        metadata: { type: 'novel_spec' },
      },
    ],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: {
      artifact_id: 'SPEC-001',
      metadata: { type: 'novel_spec' },
      story_architecture: { framework_id: 'save_the_cat' },
      runtime_controls: {},
      governance: { governing_state: 'unlocked' },
    },
  }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [] }),
  getBlueprintSections: vi.fn().mockResolvedValue({ sections: [] }),
  getWorkflowState: vi.fn().mockResolvedValue({ status: 'active' }),
  getProjectHandoffState: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_locked: false,
    qa_passed: null,
    revision_applied: false,
    planning_ready: false,
    has_editorial_issues: false,
    export_ready: false,
    export_blockers: [],
    draft_ready: false,
    draft_blockers: [],
    governance_next_actions: [],
    recommended_surfaces: [],
    blockers: [],
    is_workflow_complete: false,
    is_export_ready: false,
    workflow_status: 'active',
    status: 'active',
    title: 'Test',
    workflow_mode: 'hybrid',
    run_id: null,
    spec_id: 'SPEC-001',
  }),
  getGovernanceExportReadiness: vi.fn().mockResolvedValue({ ready: false, blocking_reasons: [] }),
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

const BLUEPRINT_BUNDLE: GovernedSurfaceBundle = makeBundle('blueprint', [
    {
      asset_id: 'world_continuity',
      family: 'templates',
      subfamily: 'blueprint_sections',
      kind: 'section_template',
      label: 'World & Continuity',
      summary: 'World building section',
      visibility: 'user_visible',
      runtime_roles: ['scaffold'],
      source_asset_path: 'content/test/world_continuity.json',
      data: {
        purpose: 'Establish the fictional world',
        field_group_labels: ['Governed: Setting', 'Governed: Physical Laws', 'Governed: Continuity Rules'],
      },
    },
  ],
);

const EMPTY_BUNDLE: GovernedSurfaceBundle = makeBundle('guided_workflow', []);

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

function renderBlueprintPage() {
  return renderWithProviders(
    <GovernedContentProvider>
      <BlueprintPage />
    </GovernedContentProvider>,
    ['/blueprint?project_id=PROJ-001'],
    {
      project: {
        project_id: 'PROJ-001',
        title: 'Test Project',
        status: 'active',
        workflow_mode: 'hybrid',
        run_id: null,
        spec_id: 'SPEC-001',
        created_at: '',
        updated_at: '',
        is_demo: false,
      },
    },
  );
}

describe('Blueprint — governed section focus integration', () => {
  beforeEach(() => {
    vi.unstubAllGlobals();
  });

  it('renders the blueprint page without crashing when no bundle', async () => {
    mockFetchWithBundle({});
    renderBlueprintPage();
    // Should render the Blueprint page header
    await waitFor(() => {
      expect(screen.queryByText(/blueprint/i)).toBeInTheDocument();
    });
  });

  it('renders governed world_continuity focus labels when bundle is loaded', async () => {
    mockFetchWithBundle({
      blueprint: BLUEPRINT_BUNDLE,
      guided_workflow: EMPTY_BUNDLE,
      planning_studio: EMPTY_BUNDLE,
      writing_studio: EMPTY_BUNDLE,
      reference_panels: EMPTY_BUNDLE,
    });

    renderBlueprintPage();

    await waitFor(() => {
      expect(screen.queryByText('Governed: Setting')).toBeInTheDocument();
    }, { timeout: 3000 });

    // buildSectionFocus slices governed labels to first 2
    expect(screen.getByText('Governed: Physical Laws')).toBeInTheDocument();
    // Governed labels override fallback — fallback 'World rules' should not appear
    expect(screen.queryByText('World rules')).not.toBeInTheDocument();
    expect(screen.queryByText('Continuity anchors')).not.toBeInTheDocument();
  });
});
