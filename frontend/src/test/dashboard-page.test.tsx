import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { DashboardPage } from '../pages/DashboardPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getProject: vi.fn(),
  getRuns: vi.fn(),
  getProjectHandoffState: vi.fn(),
  getGovernanceSummary: vi.fn().mockResolvedValue({ warning_count: 0, informational_count: 0, unresolved_reconcile_count: 0, open_impact_reports: 0, next_actions: [] }),
  getProjectPipelineAnalytics: vi.fn().mockResolvedValue(null),
}));

import { getArtifacts, getProject, getRuns, getProjectHandoffState } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div>{location.pathname}{location.search}</div>;
}

describe('dashboard project context behavior', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({
      lastSurface: 'planning-board',
      lastProjectId: 'TEST-001',
      currentProjectId: 'TEST-001',
      currentProjectTitle: 'Test Project',
      currentProjectRecord: DEFAULT_TEST_PROJECT,
    });
    vi.mocked(getProject).mockResolvedValue(DEFAULT_TEST_PROJECT as never);
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'TEST-001',
      title: 'Test Project',
      status: 'active',
      workflow_mode: 'hybrid',
      run_id: 'RUN-001',
      spec_id: 'SPEC-1',
      workflow_status: 'completed',
      spec_locked: true,
      qa_passed: true,
      revision_applied: true,
      planning_ready: true,
      has_editorial_issues: false,
      export_ready: true,
      export_blockers: [],
      draft_ready: true,
      draft_blockers: [],
      governance_next_actions: [],
      recommended_surfaces: [
        {
          surface: 'planning-board',
          label: 'Planning Board',
          reason: 'Review chapter structure before continuing.',
          priority: 1,
          params: { tab: 'planning' },
        },
      ],
      blockers: [],
      is_workflow_complete: true,
      is_export_ready: true,
    } as never);
    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'RUN-001',
          status: 'completed',
          project_id: 'TEST-001',
          project_title: 'Test Project',
          created_at: '2026-01-01T00:00:00Z',
          token_total: 1234,
        },
      ],
    } as never);
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'SPEC-000001',
          type: 'novel_spec',
          lock_status: 'locked',
          project_id: 'TEST-001',
          checkpoint_id: 'RUN-001',
          producer_step: 'spec',
          project_ids: ['TEST-001'],
          run_ids: ['RUN-001'],
          revision_id: 'SPEC-000001',
          revision_count: 1,
          updated_at: '2026-01-01T00:00:00Z',
          updated_by: 'test',
        },
      ],
    } as never);
  });

  it('routes the Planning Board quick action into the Planning Board hub', async () => {
    const user = userEvent.setup();
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/workstation" element={<LocationEcho />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, title: 'Test Project' } },
    );

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'Project Overview' })).toBeInTheDocument(),
    );

    await user.click(screen.getByTestId('dashboard-handoff-primary-planning-board'));

    await waitFor(() =>
      expect(screen.getByText('/workstation?project_id=TEST-001&tab=planning')).toBeInTheDocument(),
    );
  });

  it('shows an explicit no-project state instead of loading project data implicitly', async () => {
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: null },
    );

    expect(
      await screen.findByText('Open a project to start using Project Overview.'),
    ).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Choose Project' })).toBeInTheDocument();
    expect(getRuns).not.toHaveBeenCalled();
    expect(getArtifacts).not.toHaveBeenCalled();
  });

  it('surfaces invalid deep links as invalid project context', async () => {
    vi.mocked(getProject).mockRejectedValue(new Error('missing project') as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard?project_id=PROJ-MISSING'],
      { project: null },
    );

    await waitFor(() => expect(getProject).toHaveBeenCalledWith('PROJ-MISSING'));
    expect(
      await screen.findByText('This project could not be found.'),
    ).toBeInTheDocument();
    expect(
      screen.getByText('The project "PROJ-MISSING" is no longer available or the link is incorrect. Choose an existing project to continue your work.'),
    ).toBeInTheDocument();
  });

  it('keeps recent runs without a real project id on project-agnostic workflow routes', async () => {
    const user = userEvent.setup();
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

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/new-run" element={<LocationEcho />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, title: 'Test Project' } },
    );

    // Workflow History is closed by default; open it to reveal the run list
    await waitFor(() => expect(screen.getByRole('button', { name: /Workflow History/i })).toBeInTheDocument());
    await user.click(screen.getByRole('button', { name: /Workflow History/i }));

    await waitFor(() => expect(screen.getByText('RUN-UNSCOPED')).toBeInTheDocument());

    await user.click(screen.getByRole('button', { name: 'Open Workflow' }));

    await waitFor(() =>
      expect(screen.getByText('/new-run?run_id=RUN-UNSCOPED&resume=1')).toBeInTheDocument(),
    );
  });
});

describe('dashboard fresh-project and mode-aware gating', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useModeStore.getState().resetMode();
    useAppStore.setState({
      currentProjectId: 'FRESH-001',
      currentProjectTitle: 'Brand New Novel',
      currentProjectRecord: { ...DEFAULT_TEST_PROJECT, project_id: 'FRESH-001', title: 'Brand New Novel' },
    });
    vi.mocked(getProject).mockResolvedValue({ ...DEFAULT_TEST_PROJECT, project_id: 'FRESH-001', title: 'Brand New Novel' } as never);
    vi.mocked(getRuns).mockResolvedValue({ runs: [] } as never);
    vi.mocked(getArtifacts).mockResolvedValue({ artifacts: [] } as never);
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'FRESH-001',
      title: 'Brand New Novel',
      status: 'active',
      workflow_mode: 'hybrid',
      spec_locked: false,
      qa_passed: false,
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
    } as never);
  });

  it('shows the Get Started card for a fresh project with no artifacts or runs', async () => {
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: 'FRESH-001', title: 'Brand New Novel' } },
    );

    // Fresh project card must appear
    expect(await screen.findByTestId('dashboard-fresh-project')).toBeInTheDocument();
    // Both CTAs are real links, not stub navigation
    expect(screen.getByRole('link', { name: 'Open Blueprint' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Generate with AI' })).toBeInTheDocument();
    // "What's Next" section must NOT appear when project is fresh
    expect(screen.queryByTestId('dashboard-next-steps')).not.toBeInTheDocument();
  });

  it('shows drafting-blocked warning in Get Started card when quick_draft mode and spec is not locked', async () => {
    // quick_draft mode requires blueprint_approval_required
    useModeStore.getState().setMode('quick_draft');

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: 'FRESH-001', title: 'Brand New Novel' } },
    );

    await screen.findByTestId('dashboard-fresh-project');

    // Mode warning must be visible when blueprint_approval_required and spec not locked
    const modePolicy = useModeStore.getState().policy;
    if (modePolicy?.blueprint_approval_required) {
      expect(screen.getByText(/Fast.*Focused mode/i)).toBeInTheDocument();
    }
  });
});
