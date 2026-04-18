/**
 * project-routing-truth.test.tsx — Anti-fake-state guardrails for projectless routing.
 *
 * Invariant owned: unowned items stay unowned in navigation, and owned items
 * use their own authoritative project_id.
 *
 * Must NOT test: search filtering, metadata hydration, revision rendering,
 * or per-page layout.
 *
 * Extracted from: dashboard-page.test.tsx, runs-page.test.tsx,
 * artifact-browser-truth.test.tsx, artifact-detail.test.tsx,
 * compare-page.test.tsx, editor-page.test.tsx.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';

// Mock all API functions used across the page tests we extract from.
vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getArtifactDetail: vi.fn(),
  getArtifactDiff: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  getArtifactHistory: vi.fn(),
  getArtifactLineage: vi.fn(),
  getProject: vi.fn(),
  getProjectHandoffState: vi.fn(),
  getRuns: vi.fn(),
  lockArtifact: vi.fn(),
  runEvaluation: vi.fn(),
  createRepairPlan: vi.fn(),
  saveArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
}));

import {
  getArtifactDetail,
  getArtifactDiff,
  getArtifactEditorProfile,
  getArtifactHistory,
  getArtifacts,
  getProjectHandoffState,
  getRuns,
} from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div data-testid="location-echo">{location.pathname}{location.search}</div>;
}

describe('project routing truth', () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  // ---------------------------------------------------------------------------
  // Dashboard — projectless runs
  // ---------------------------------------------------------------------------

  it('dashboard_recent_run_without_project_id_stays_project_agnostic', async () => {
    const user = userEvent.setup();
    const { DashboardPage } = await import('../pages/DashboardPage');

    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'RUN-UNSCOPED',
          status: 'completed',
          project_id: null,
          project_title: null,
          created_at: '2026-01-01T00:00:00Z',
          token_total: 321,
        },
      ],
    } as never);
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'TEST-001',
      workflow_status: 'in_progress',
      recommended_surfaces: [],
      blockers: [],
      next_actions: [],
      suggested_next_step: null,
      handoff_notes: null,
      spec_locked: false,
      draft_allowed: false,
      export_ready: false,
      qa_passed: false,
      revision_applied: false,
      planning_ready: false,
      continuity_ok: false,
      provenance_complete: false,
      pending_editorial_items: 0,
      mode: 'workflow',
      policy: null,
      export_blockers: [],
      release_state: null,
      progress: {
        current_stage: 'Blueprint',
        stages: [
          { key: 'blueprint', label: 'Blueprint', done: false },
          { key: 'planning', label: 'Planning', done: false },
          { key: 'drafting', label: 'Drafting', done: false },
          { key: 'editorial_review', label: 'Editorial Review', done: false },
          { key: 'revision', label: 'Revision', done: false },
          { key: 'export', label: 'Export Ready', done: false },
        ],
      },
    } as never);
    vi.mocked(getArtifacts).mockResolvedValue({ artifacts: [] } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/new-run" element={<LocationEcho />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, title: 'Test Project' } },
    );

    await waitFor(() => expect(screen.getByRole('button', { name: 'Resume Workflow' })).toBeInTheDocument());
    await user.click(screen.getByRole('button', { name: 'Resume Workflow' }));

    await waitFor(() =>
      expect(screen.getByText('/new-run?run_id=RUN-UNSCOPED&resume=1')).toBeInTheDocument(),
    );
  });

  // ---------------------------------------------------------------------------
  // Runs — projectless runs
  // ---------------------------------------------------------------------------

  it('runs_list_projectless_continue_stays_project_agnostic', async () => {
    const { RunsPage } = await import('../pages/RunsPage');

    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'run-unscoped',
          status: 'running',
          project_id: null,
          project_title: null,
          created_at: '2026-03-01T10:00:00Z',
          token_total: 1000,
          cost_total: 0.1234,
        },
      ],
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/runs" element={<RunsPage />} />
        <Route path="/new-run" element={<LocationEcho />} />
      </Routes>,
      ['/runs'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByText('run-unscoped')).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: 'Open Workflow' }));

    expect(screen.getByText('/new-run?run_id=run-unscoped&resume=1')).toBeInTheDocument();
  });

  it('runs_list_projectless_open_workflow_never_appends_project_id_for_null_project', async () => {
    // Projectless runs must route without a project_id so that the new-run flow
    // stays project-agnostic. Writing Studio is not involved here.
    const { RunsPage } = await import('../pages/RunsPage');

    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'run-unscoped',
          status: 'running',
          project_id: null,
          project_title: null,
          created_at: '2026-03-01T10:00:00Z',
          token_total: 1000,
          cost_total: 0.1234,
        },
      ],
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/runs" element={<RunsPage />} />
        <Route path="/new-run" element={<LocationEcho />} />
      </Routes>,
      ['/runs'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByText('run-unscoped')).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: 'Open Workflow' }));

    // Must route to /new-run without a project_id — the run is project-agnostic
    const echo = screen.getByTestId('location-echo');
    expect(echo.textContent).toContain('run_id=run-unscoped');
    expect(echo.textContent).not.toContain('project_id');
  });

  // ---------------------------------------------------------------------------
  // Artifacts — projectless items
  // ---------------------------------------------------------------------------

  it('artifact_browser_projectless_artifact_uses_project_agnostic_editor_route', async () => {
    const user = userEvent.setup();
    const { ArtifactBrowserPage } = await import('../pages/ArtifactBrowserPage');

    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'ART-001',
          type: 'novel_spec',
          producer_step: 'spec',
          checkpoint_id: 'run-1',
          project_id: null,
        },
      ],
    } as never);
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'ART-001', type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        revision_id: 'rev-1',
        lock_status: 'unlocked',
      },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/artifacts" element={<ArtifactBrowserPage />} />
        <Route path="/editor/:artifactId" element={<LocationEcho />} />
      </Routes>,
      ['/artifacts?scope=global'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByText('ART-001')).toBeInTheDocument());
    await user.click(screen.getByRole('button', { name: /edit/i }));

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/editor/ART-001'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });

  it('artifact_detail_projectless_links_stay_project_agnostic', async () => {
    const user = userEvent.setup();
    const { ArtifactDetailPage } = await import('../pages/ArtifactDetailPage');

    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        revision_id: 'rev-1',
        lock_status: 'unlocked',
      },
    } as never);
    vi.mocked(getArtifactHistory).mockResolvedValue({
      revisions: [
        { revision_id: 'rev-1', created_at: '2026-01-01T00:00:00Z', revision_number: 1 },
        { revision_id: 'rev-2', created_at: '2026-01-02T00:00:00Z', revision_number: 2 },
      ],
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
        <Route path="/editor/:artifactId" element={<LocationEcho />} />
      </Routes>,
      ['/artifacts/artifact-a'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument(),
    );
    // Back link
    expect(screen.getByRole('link', { name: 'Documents' })).toHaveAttribute('href', '/artifacts');

    await user.click(screen.getByRole('button', { name: /edit/i }));

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/editor/artifact-a'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });

  // ---------------------------------------------------------------------------
  // Compare — projectless navigation
  // ---------------------------------------------------------------------------

  it('compare_page_projectless_navigation_stays_project_agnostic', async () => {
    const user = userEvent.setup();
    const { ComparePage } = await import('../pages/ComparePage');

    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        revision_id: 'rev-1',
        lock_status: 'unlocked',
      },
    } as never);
    vi.mocked(getArtifactHistory).mockResolvedValue({
      revisions: [
        { revision_id: 'rev-1', created_at: '2026-01-01T00:00:00Z', revision_number: 1 },
        { revision_id: 'rev-2', created_at: '2026-01-02T00:00:00Z', revision_number: 2 },
      ],
    } as never);
    vi.mocked(getArtifactDiff).mockResolvedValue({
      diff: 'no changes',
      metadata: { changed_field_count: 0, left_revision: 'rev-1', right_revision: 'rev-2' },
      changed_fields: [],
    } as never);

    function CompareWithLocation() {
      return (
        <>
          <ComparePage />
          <LocationEcho />
        </>
      );
    }

    renderWithProviders(
      <Routes>
        <Route path="/compare/:artifactId/:otherRevision" element={<CompareWithLocation />} />
      </Routes>,
      ['/compare/artifact-a/rev-1'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByText('Compare Versions')).toBeInTheDocument());

    expect(screen.getByRole('link', { name: /back to document/i })).toHaveAttribute(
      'href',
      '/artifacts/artifact-a',
    );

    await user.selectOptions(screen.getByDisplayValue('rev-1'), 'rev-2');

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/compare/artifact-a/rev-2'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });

  // ---------------------------------------------------------------------------
  // Editor — projectless back-navigation
  // ---------------------------------------------------------------------------

  it('editor_page_projectless_back_navigation_stays_project_agnostic', async () => {
    const user = userEvent.setup();
    const { EditorPage } = await import('../pages/EditorPage');

    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ok', version: '1', created: '', updated: '' },
        revision_id: 'rev-1',
        lock_status: 'unlocked',
      },
    } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      schema: {},
      ui_schema: {},
      data: {},
      format: 'json-forms',
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/editor/:artifactId" element={<EditorPage />} />
        <Route path="/artifacts/:artifactId" element={<LocationEcho />} />
      </Routes>,
      ['/editor/artifact-a'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByText(/Edit Novel Blueprint/i)).toBeInTheDocument());

    expect(screen.getByRole('link', { name: /back/i })).toHaveAttribute(
      'href',
      '/artifacts/artifact-a',
    );

    await user.click(screen.getByRole('button', { name: 'Discard' }));

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/artifacts/artifact-a'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });

  // ---------------------------------------------------------------------------
  // Route builder contract
  // ---------------------------------------------------------------------------

  it('route_builder_never_substitutes_currentProjectId_for_missing_item_project', async () => {
    // When project is null, buildProjectPath must NOT inject a default
    const { buildProjectPath } = await import('../utils/projectRoutes');
    const result = buildProjectPath('/editor/ART-001', null);
    expect(result).toBe('/editor/ART-001');
    expect(result).not.toContain('project_id');
  });
});
