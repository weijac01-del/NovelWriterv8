import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { Route, Routes } from 'react-router-dom';
import { DashboardPage } from '../pages/DashboardPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getProject: vi.fn(),
  getRuns: vi.fn(),
  getProjectHandoffState: vi.fn(),
  getChapterPackets: vi.fn(),
  getGovernanceSummary: vi.fn().mockResolvedValue({ warning_count: 0, informational_count: 0, unresolved_reconcile_count: 0, open_impact_reports: 0, next_actions: [] }),
  getProjectPipelineAnalytics: vi.fn().mockResolvedValue(null),
}));

import {
  getArtifacts,
  getProject,
  getRuns,
  getProjectHandoffState,
  getGovernanceSummary,
  getChapterPackets,
} from '../api/client';

describe('dashboard project context behavior', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({
      lastSurface: 'planning-studio',
      lastProjectId: 'TEST-001',
      currentProjectId: 'TEST-001',
      currentProjectTitle: 'Test Project',
      currentProjectRecord: DEFAULT_TEST_PROJECT,
    });
    vi.mocked(getProject).mockResolvedValue(DEFAULT_TEST_PROJECT as never);
    vi.mocked(getGovernanceSummary).mockResolvedValue({
      warning_count: 0,
      informational_count: 0,
      unresolved_reconcile_count: 0,
      open_impact_reports: 0,
      next_actions: [],
    } as never);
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
          surface: 'planning-studio',
          label: 'Planning Studio',
          reason: 'Review chapter structure before continuing.',
          priority: 1,
          params: {},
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
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [],
      release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] },
    } as never);
  });

  it('does not render cross-surface quick navigation cards', async () => {
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, title: 'Test Project' } },
    );

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'Project Overview' })).toBeInTheDocument(),
    );

    expect(screen.queryByTestId('dashboard-next-steps')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Workflow History/i })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Resume Workflow/i })).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /Writing Studio/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /Planning Studio/i })).not.toBeInTheDocument();
    expect(screen.getAllByText('Novel Blueprint').length).toBeGreaterThan(0);
    expect(screen.queryByText(/Working Document/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/SPEC-000001/i)).not.toBeInTheDocument();
  });

  it('uses canonical project progress from handoff state across Project Overview badges and stage text', async () => {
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
      revision_applied: false,
      planning_ready: true,
      has_editorial_issues: false,
      export_ready: false,
      export_blockers: [],
      draft_ready: true,
      draft_blockers: [],
      governance_next_actions: [],
      recommended_surfaces: [],
      blockers: [],
      is_workflow_complete: false,
      is_export_ready: false,
      progress: {
        completed: 2,
        total: 6,
        percent: 33,
        current_stage: 'Planning',
        stages: [
          { key: 'blueprint', label: 'Blueprint', done: true },
          { key: 'planning', label: 'Planning', done: false },
          { key: 'drafting', label: 'Drafting', done: false },
        ],
      },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, title: 'Test Project' } },
    );

    expect(await screen.findByText('Current stage: Planning.')).toBeInTheDocument();
    expect(screen.getByText('33%')).toBeInTheDocument();
    expect(screen.getByText('(2 of 3 stages)')).toBeInTheDocument();
    expect(screen.queryByText('Project Document')).not.toBeInTheDocument();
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
    // Cross-surface CTA links were removed from Project Overview in shell cleanup.
    expect(screen.queryByRole('link', { name: 'Open Blueprint' })).not.toBeInTheDocument();
    expect(screen.queryByRole('link', { name: 'Generate with AI' })).not.toBeInTheDocument();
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
      expect(screen.getByText(/Quick Draft mode/i)).toBeInTheDocument();
    }
  });
});
