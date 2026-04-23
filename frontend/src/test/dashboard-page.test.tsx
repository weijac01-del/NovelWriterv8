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
          artifact_id: 'DOC-ABCDEF12',
          type: 'mystery_record',
          lock_status: 'unlocked',
          project_id: 'TEST-001',
          checkpoint_id: 'RUN-001',
          producer_step: 'analysis',
          project_ids: ['TEST-001'],
          run_ids: ['RUN-001'],
          revision_id: 'DOC-ABCDEF12',
          revision_count: 1,
          updated_at: '2026-01-02T00:00:00Z',
          updated_by: 'test',
        },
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
    expect(screen.getByRole('button', { name: /Planning Studio/i })).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /Writing Studio/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('link', { name: /Planning Studio/i })).not.toBeInTheDocument();
    expect(screen.getAllByText('Blueprint').length).toBeGreaterThan(0);
    expect(screen.getByText('Analysis Notes')).toBeInTheDocument();
    expect(screen.queryByText(/DOC-ABCD/i)).not.toBeInTheDocument();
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

    expect(await screen.findByText(/Current stage: Planning\./)).toBeInTheDocument();
    expect(screen.getByText('33%')).toBeInTheDocument();
    expect(screen.getByText('(1 of 3 stages)')).toBeInTheDocument();
    expect(screen.queryByText('Project Document')).not.toBeInTheDocument();
  });

  it('falls back to derived stage when handoff current_stage contradicts stage completion order', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'TEST-001',
      title: 'Test Project',
      status: 'active',
      workflow_mode: 'hybrid',
      run_id: 'RUN-001',
      spec_id: 'SPEC-1',
      workflow_status: 'completed',
      spec_locked: true,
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
      progress: {
        completed: 4,
        total: 6,
        percent: 66,
        current_stage: 'Drafting',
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

    expect(await screen.findByText(/Current stage: Planning\./)).toBeInTheDocument();
    expect(screen.queryByText(/Current stage: Drafting\./)).not.toBeInTheDocument();
  });

  it('keeps blocker messaging in one supporting status area without repeating it in Next step', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'TEST-001',
      title: 'Test Project',
      status: 'active',
      workflow_mode: 'hybrid',
      run_id: 'RUN-001',
      spec_id: 'SPEC-1',
      workflow_status: 'completed',
      spec_locked: false,
      qa_passed: false,
      revision_applied: false,
      planning_ready: false,
      has_editorial_issues: false,
      export_ready: false,
      export_blockers: ['Blueprint must be locked before drafting.'],
      draft_ready: false,
      draft_blockers: ['Blueprint must be locked before drafting.'],
      governance_next_actions: [],
      recommended_surfaces: [],
      blockers: [{ type: 'draft', message: 'Blueprint must be locked before drafting.' }],
      is_workflow_complete: false,
      is_export_ready: false,
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, title: 'Test Project' } },
    );

    const progressSummary = await screen.findByTestId('project-handoff-banner');
    expect(progressSummary).toHaveTextContent('Needs attention:');
    expect(progressSummary).toHaveTextContent('Blueprint must be locked before drafting.');
    expect(progressSummary).toHaveTextContent('Owner: Blueprint');
    expect(screen.queryByText('Blocked: Blueprint must be locked before drafting.')).not.toBeInTheDocument();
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
      await screen.findByText('Project Overview requires an active project.'),
    ).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Choose a project' })).toBeInTheDocument();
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
      await screen.findByText('Project Overview project link is no longer available.'),
    ).toBeInTheDocument();
    expect(
      screen.getByText('The project "PROJ-MISSING" is not available in this workspace. This surface stays blocked until you choose another project.'),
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
    vi.mocked(getGovernanceSummary).mockResolvedValue({
      warning_count: 0,
      informational_count: 0,
      unresolved_reconcile_count: 0,
      open_impact_reports: 0,
      next_actions: [],
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [],
      release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] },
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

describe('dashboard auto-provisioned Blueprint truth', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useModeStore.getState().resetMode();
    useAppStore.setState({
      currentProjectId: 'AUTO-001',
      currentProjectTitle: 'Auto Blueprint Novel',
      currentProjectRecord: {
        ...DEFAULT_TEST_PROJECT,
        project_id: 'AUTO-001',
        title: 'Auto Blueprint Novel',
        workflow_mode: 'hybrid',
        spec_id: 'SPEC-AUTO-001',
      },
    });
    vi.mocked(getProject).mockResolvedValue({
      ...DEFAULT_TEST_PROJECT,
      project_id: 'AUTO-001',
      title: 'Auto Blueprint Novel',
      workflow_mode: 'hybrid',
      spec_id: 'SPEC-AUTO-001',
    } as never);
    vi.mocked(getRuns).mockResolvedValue({ runs: [] } as never);
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'SPEC-AUTO-001',
          type: 'novel_spec',
          lock_status: 'unlocked',
          project_id: 'AUTO-001',
          checkpoint_id: null,
          producer_step: 'project_bootstrap',
          project_ids: ['AUTO-001'],
          run_ids: [],
          revision_id: 'SPEC-AUTO-001',
          revision_count: 1,
          updated_at: '2026-01-01T00:00:00Z',
          updated_by: 'test',
        },
      ],
    } as never);
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'AUTO-001',
      title: 'Auto Blueprint Novel',
      status: 'active',
      workflow_mode: 'hybrid',
      run_id: null,
      spec_id: 'SPEC-AUTO-001',
      workflow_status: 'running',
      workflow_phase: 'blueprint_exists_not_locked',
      workflow_substatus: 'Blueprint exists but is not locked yet.',
      project_lifecycle: 'blueprint_in_progress',
      spec_locked: false,
      qa_passed: false,
      revision_applied: false,
      planning_ready: false,
      has_editorial_issues: false,
      export_ready: false,
      export_blockers: [],
      draft_ready: false,
      draft_blockers: ['Blueprint must be locked before drafting.', 'Planning must be created before drafting.'],
      governance_next_actions: [],
      recommended_surfaces: [
        {
          surface: 'blueprint',
          label: 'Finish Blueprint',
          reason: 'Blueprint work has started but still needs review and lock posture',
          priority: 1,
          params: {},
        },
      ],
      blockers: [],
      is_workflow_complete: false,
      is_export_ready: false,
    } as never);
    vi.mocked(getGovernanceSummary).mockResolvedValue({
      warning_count: 0,
      informational_count: 0,
      unresolved_reconcile_count: 0,
      open_impact_reports: 0,
      next_actions: [],
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [],
      release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] },
    } as never);
  });

  it('shows Blueprint-first next action for the auto-provisioned hybrid default path', async () => {
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      {
        project: {
          ...DEFAULT_TEST_PROJECT,
          project_id: 'AUTO-001',
          title: 'Auto Blueprint Novel',
          workflow_mode: 'hybrid',
          spec_id: 'SPEC-AUTO-001',
        },
      },
    );

    expect(await screen.findByTestId('dashboard-fresh-project')).toBeInTheDocument();
    expect(screen.getByText(/Current stage: Blueprint\./)).toBeInTheDocument();
    expect(screen.getByText(/Your Blueprint shell is ready/i)).toBeInTheDocument();
    expect(screen.getByText(/define your story decisions and lock them before planning/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Finish Blueprint' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Lock Blueprint' })).not.toBeInTheDocument();
  });

  it('keeps Quick Draft start-state warnings truthful after the auto-provisioned Blueprint shell exists', async () => {
    useModeStore.getState().setMode('quick_draft');
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'AUTO-001',
      title: 'Auto Blueprint Novel',
      status: 'active',
      workflow_mode: 'quick_draft',
      run_id: null,
      spec_id: 'SPEC-AUTO-001',
      workflow_status: 'running',
      workflow_phase: 'blueprint_exists_not_locked',
      workflow_substatus: 'Blueprint exists but is not locked yet.',
      project_lifecycle: 'blueprint_in_progress',
      spec_locked: false,
      qa_passed: false,
      revision_applied: false,
      planning_ready: false,
      has_editorial_issues: false,
      export_ready: false,
      export_blockers: [],
      draft_ready: false,
      draft_blockers: ['Blueprint must be locked before drafting.', 'Planning must be created before drafting.'],
      governance_next_actions: [],
      recommended_surfaces: [
        {
          surface: 'blueprint',
          label: 'Finish Blueprint',
          reason: 'Blueprint work has started but still needs review and lock posture',
          priority: 1,
          params: {},
        },
      ],
      blockers: [],
      is_workflow_complete: false,
      is_export_ready: false,
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      {
        project: {
          ...DEFAULT_TEST_PROJECT,
          project_id: 'AUTO-001',
          title: 'Auto Blueprint Novel',
          workflow_mode: 'quick_draft',
          spec_id: 'SPEC-AUTO-001',
        },
      },
    );

    expect(await screen.findByRole('button', { name: 'Finish Blueprint' })).toBeInTheDocument();
    expect(screen.getByText(/Quick Draft mode:/i)).toBeInTheDocument();
    expect(screen.getByText(/Lock your Blueprint before drafting begins\./i)).toBeInTheDocument();
  });
});

describe('dashboard next-step guidance stage alignment', () => {
  const BASE_HANDOFF = {
    project_id: 'TEST-001',
    title: 'Test Project',
    status: 'active',
    workflow_mode: 'hybrid',
    run_id: 'RUN-001',
    spec_id: 'SPEC-1',
    workflow_status: 'active',
    spec_locked: true,
    qa_passed: false,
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
  };

  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({
      currentProjectId: 'TEST-001',
      currentProjectTitle: 'Test Project',
      currentProjectRecord: DEFAULT_TEST_PROJECT,
    });
    vi.mocked(getProject).mockResolvedValue(DEFAULT_TEST_PROJECT as never);
    vi.mocked(getRuns).mockResolvedValue({
      runs: [
        {
          checkpoint_id: 'RUN-001',
          status: 'completed',
          project_id: 'TEST-001',
          project_title: 'Test Project',
          created_at: '2026-01-01T00:00:00Z',
          token_total: 100,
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
    vi.mocked(getGovernanceSummary).mockResolvedValue({
      warning_count: 0,
      informational_count: 0,
      unresolved_reconcile_count: 0,
      open_impact_reports: 0,
      next_actions: [],
    } as never);
  });

  it('shows active drafting guidance when packets are partially drafted', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({ ...BASE_HANDOFF } as never);
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [
        { queue_state: 'drafted', packet_id: 'PKT-1', chapter_number: 1, title: 'Ch 1' },
        { queue_state: 'planned', packet_id: 'PKT-2', chapter_number: 2, title: 'Ch 2' },
        { queue_state: 'planned', packet_id: 'PKT-3', chapter_number: 3, title: 'Ch 3' },
      ],
      release_state: { ready: false, approved_count: 0, total_count: 3, blockers: [] },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(await screen.findByText(/Continue chapter drafting in Writing Studio \(1\/3 chapter drafts saved\)\./)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Continue Writing' })).toBeInTheDocument();
  });

  it('shows editorial review guidance when all chapter packets are drafted', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({ ...BASE_HANDOFF } as never);
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [
        { queue_state: 'drafted', packet_id: 'PKT-1', chapter_number: 1, title: 'Ch 1' },
        { queue_state: 'drafted', packet_id: 'PKT-2', chapter_number: 2, title: 'Ch 2' },
      ],
      release_state: { ready: false, approved_count: 0, total_count: 2, blockers: [] },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(await screen.findByText(/All chapter drafts are in place\. Run Editorial Review/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Run Editorial Review' })).toBeInTheDocument();
  });

  it('keeps dashboard guidance in Writing Studio when revision flags race ahead of real draft progress', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      ...BASE_HANDOFF,
      qa_passed: true,
      revision_applied: true,
      is_workflow_complete: true,
      is_export_ready: false,
    } as never);
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'MANU-000001',
          type: 'manuscript',
          lock_status: 'unlocked',
          project_id: 'TEST-001',
          checkpoint_id: 'RUN-001',
          producer_step: 'drafting',
          project_ids: ['TEST-001'],
          run_ids: ['RUN-001'],
          revision_id: 'MANU-000001',
          revision_count: 1,
          updated_at: '2026-01-02T00:00:00Z',
          updated_by: 'test',
        },
        {
          artifact_id: 'MANU-000002',
          type: 'manuscript',
          lock_status: 'unlocked',
          project_id: 'TEST-001',
          checkpoint_id: 'RUN-001',
          producer_step: 'drafting',
          project_ids: ['TEST-001'],
          run_ids: ['RUN-001'],
          revision_id: 'MANU-000002',
          revision_count: 1,
          updated_at: '2026-01-03T00:00:00Z',
          updated_by: 'test',
        },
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
      packets: [
        { queue_state: 'planned', packet_id: 'PKT-1', chapter_number: 1, title: 'Ch 1' },
        { queue_state: 'planned', packet_id: 'PKT-2', chapter_number: 2, title: 'Ch 2' },
        { queue_state: 'planned', packet_id: 'PKT-3', chapter_number: 3, title: 'Ch 3' },
      ],
      release_state: { ready: false, approved_count: 0, total_count: 3, blockers: ['still blocked'] },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(await screen.findByText(/Continue chapter drafting in Writing Studio \(0\/3 chapter drafts saved\)\./)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Continue Writing' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Open Export' })).not.toBeInTheDocument();
  });

  it('shows revision guidance when QA has passed and revision is not yet applied', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      ...BASE_HANDOFF,
      qa_passed: true,
      revision_applied: false,
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [
        { queue_state: 'approved', packet_id: 'PKT-1', chapter_number: 1, title: 'Ch 1' },
        { queue_state: 'approved', packet_id: 'PKT-2', chapter_number: 2, title: 'Ch 2' },
      ],
      release_state: { ready: false, approved_count: 2, total_count: 2, blockers: [] },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(await screen.findByText(/Editorial review passed\. Apply the revision plan to finalize your manuscript before export\./)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Apply Revision' })).toBeInTheDocument();
  });

  it('shows export prep guidance when revision is applied but project is not yet export-ready', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      ...BASE_HANDOFF,
      qa_passed: true,
      revision_applied: true,
      is_workflow_complete: true,
      is_export_ready: false,
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [
        { queue_state: 'approved', packet_id: 'PKT-1', chapter_number: 1, title: 'Ch 1' },
      ],
      release_state: { ready: false, approved_count: 1, total_count: 1, blockers: [] },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(await screen.findByText(/Revision is complete\. Resolve the remaining export blockers/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Export' })).toBeInTheDocument();
  });

  it('shows export guidance when project is export-ready — no regression', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      ...BASE_HANDOFF,
      qa_passed: true,
      revision_applied: true,
      is_workflow_complete: true,
      is_export_ready: true,
      export_ready: true,
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [],
      release_state: { ready: true, approved_count: 2, total_count: 2, blockers: [] },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(await screen.findByText(/Your manuscript has cleared readiness checks\. Open Export to package the latest approved draft\./)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Export' })).toBeInTheDocument();
  });
});

describe('dashboard truth hardening', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({
      currentProjectId: 'TEST-001',
      currentProjectTitle: 'Test Project',
      currentProjectRecord: DEFAULT_TEST_PROJECT,
    });
    vi.mocked(getProject).mockResolvedValue(DEFAULT_TEST_PROJECT as never);
    vi.mocked(getRuns).mockResolvedValue({ runs: [] } as never);
    vi.mocked(getArtifacts).mockResolvedValue({ artifacts: [] } as never);
    vi.mocked(getGovernanceSummary).mockResolvedValue({
      warning_count: 0,
      informational_count: 0,
      unresolved_reconcile_count: 0,
      open_impact_reports: 0,
      next_actions: [],
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValue({
      packets: [],
      release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] },
    } as never);
  });

  it('shows a critical failure gate when handoff truth cannot be loaded', async () => {
    vi.mocked(getProjectHandoffState).mockRejectedValue(new Error('handoff unavailable') as never);
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(await screen.findByTestId('dashboard-critical-failure', {}, { timeout: 4000 })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Retry' })).toBeInTheDocument();
  });

  it('renders actionable activity rows and unknown lock state as fail-closed', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'TEST-001',
      title: 'Test Project',
      status: 'active',
      workflow_mode: 'hybrid',
      spec_locked: true,
      qa_passed: false,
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
    } as never);
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        {
          artifact_id: 'SPEC-001',
          type: 'novel_spec',
          lock_status: 'mystery',
          project_id: 'TEST-001',
          checkpoint_id: null,
          producer_step: 'blueprint',
          project_ids: ['TEST-001'],
          run_ids: [],
          revision_id: 'SPEC-001',
          revision_count: 1,
          updated_at: '2026-01-03T00:00:00Z',
          updated_by: 'test',
        },
      ],
    } as never);
    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(await screen.findByText('Project activity snapshot')).toBeInTheDocument();
    expect(screen.getByText('Lock Unknown')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open' })).toBeInTheDocument();
  });
});
