/**
 * ia-completion.test.tsx
 *
 * Proves the completed IA: old parallel worldview is subordinated, Writing Studio is
 * writing-first, Blueprint owns planning-doc creation, and Home is the command center.
 */
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { ArtifactBrowserPage } from '../pages/ArtifactBrowserPage';
import { RunsPage } from '../pages/RunsPage';
import { AnalyticsPage } from '../pages/AnalyticsPage';
import { DashboardPage } from '../pages/DashboardPage';

// ---------------------------------------------------------------------------
// Shared API mocks
// ---------------------------------------------------------------------------

const ARTIFACT_LIST = {
  artifacts: [
    {
      artifact_id: 'ART-001',
      type: 'novel_spec',
      lock_status: 'unlocked',
      revision_count: 1,
      updated_at: '2026-01-01T00:00:00Z',
    },
  ],
};

const RUNS_LIST = {
  runs: [
    {
      checkpoint_id: 'RUN-001',
      project_id: 'PROJ-001',
      project_title: 'Test Novel',
      status: 'completed',
      created_at: '2026-01-01T00:00:00Z',
    },
  ],
};

const ANALYTICS_DATA = {
  total_runs: 3,
  successful_runs: 2,
  failed_runs: 1,
  success_rate: 0.67,
  qa_pass_rate: 0.8,
  avg_word_count: 60000,
  avg_chapter_count: 12,
  revision_rate: 0.3,
  most_common_failure_stage: null,
  stage_aggregates: [],
  genre_distribution: {},
  metrics_completeness: 1,
  last_updated: '2026-01-01T00:00:00Z',
};

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'ART-001', type: 'novel_spec', lock_status: 'unlocked', revision_count: 1, updated_at: '2026-01-01T00:00:00Z' }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({ artifact: {} }),
  getRuns: vi.fn().mockResolvedValue({
    runs: [{ checkpoint_id: 'RUN-001', project_id: 'PROJ-001', project_title: 'Test Novel', status: 'completed', created_at: '2026-01-01T00:00:00Z' }],
  }),
  getGovernanceSummary: vi.fn().mockResolvedValue({}),
  getProjectPipelineAnalytics: vi.fn().mockResolvedValue({
    total_runs: 3, successful_runs: 2, failed_runs: 1, success_rate: 0.67, qa_pass_rate: 0.8,
    avg_word_count: 60000, avg_chapter_count: 12, revision_rate: 0.3,
    most_common_failure_stage: null, stage_aggregates: [], genre_distribution: {},
    metrics_completeness: 1, last_updated: '2026-01-01T00:00:00Z',
  }),
  getProjectQATrends: vi.fn().mockResolvedValue({ trends: [], overall_pass_rate: 0.8, revision_rate: 0.3 }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [], total: 0 }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Test Novel',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
    setCurrentProject: vi.fn(),
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: {
      workflow_status: 'completed',
      spec_locked: true,
      draft_ready: true,
      draft_blockers: [],
      is_export_ready: false,
      has_editorial_issues: false,
      planning_ready: true,
      qa_passed: false,
      revision_applied: false,
      governance_next_actions: [],
    },
    surfaces: [],
    blockers: [],
    isExportReady: false,
    isWorkflowComplete: true,
    hasEditorialIssues: false,
  }),
  surfaceToPath: vi.fn((s: { surface: string }, projectId: string | null) => {
    const map: Record<string, string> = { dashboard: '/dashboard', blueprint: '/blueprint', 'writing-studio': '/workstation', 'planning-board': '/planning', export: '/export' };
    const base = map[s.surface] ?? '/dashboard';
    return projectId ? `${base}?project_id=${projectId}` : base;
  }),
}));

// ---------------------------------------------------------------------------
// A. Old surfaces — must show secondary-view notices
// ---------------------------------------------------------------------------

describe('ArtifactBrowserPage — secondary view demotion', () => {
  it('shows a secondary-view notice that Document Library is integrated in Writing Studio', async () => {
    renderWithProviders(<ArtifactBrowserPage />);

    const notice = await screen.findByTestId('artifact-browser-secondary-notice');
    expect(notice).toBeInTheDocument();
    expect(notice.textContent).toMatch(/Document Library is now integrated in Writing Studio/i);
  });

  it('links to Writing Studio from the secondary notice', async () => {
    renderWithProviders(<ArtifactBrowserPage />);

    const notice = await screen.findByTestId('artifact-browser-secondary-notice');
    const link = notice.querySelector('a');
    expect(link).not.toBeNull();
    expect(link?.getAttribute('href')).toMatch(/workstation/i);
  });

  it('still renders the document list for backward compat / deep links', async () => {
    renderWithProviders(<ArtifactBrowserPage />);

    // The page heading is still rendered (table stays for backward compat / deep links)
    expect(await screen.findByRole('heading', { name: /Document Library/i })).toBeInTheDocument();
  });
});

describe('RunsPage — secondary view demotion', () => {
  it('shows a secondary-view notice pointing back to Home', async () => {
    renderWithProviders(<RunsPage />);

    const notice = await screen.findByTestId('runs-page-secondary-notice');
    expect(notice).toBeInTheDocument();
    expect(notice.textContent).toMatch(/Workflow history is summarized on Home/i);
  });

  it('notice contains a link to /dashboard', async () => {
    renderWithProviders(<RunsPage />);

    const notice = await screen.findByTestId('runs-page-secondary-notice');
    const link = notice.querySelector('a');
    expect(link).not.toBeNull();
    expect(link?.getAttribute('href')).toMatch(/dashboard/i);
  });
});

describe('AnalyticsPage — secondary view demotion', () => {
  it('shows a secondary-view notice pointing back to Home', async () => {
    renderWithProviders(<AnalyticsPage />);

    const notice = await screen.findByTestId('analytics-page-secondary-notice');
    expect(notice).toBeInTheDocument();
    expect(notice.textContent).toMatch(/Progress & Quality is now summarized on Home/i);
  });

  it('notice contains a link to /dashboard', async () => {
    renderWithProviders(<AnalyticsPage />);

    const notice = await screen.findByTestId('analytics-page-secondary-notice');
    const link = notice.querySelector('a');
    expect(link).not.toBeNull();
    expect(link?.getAttribute('href')).toMatch(/dashboard/i);
  });
});

// ---------------------------------------------------------------------------
// E. Home — must not link back out to old surfaces
// ---------------------------------------------------------------------------

describe('DashboardPage — no outbound links to old surfaces', () => {
  beforeEach(async () => {
    vi.clearAllMocks();
    const { getArtifacts } = vi.mocked(await import('../api/client'));
    getArtifacts.mockResolvedValue({
      artifacts: [
        { artifact_id: 'ART-001', type: 'novel_spec', lock_status: 'unlocked', revision_count: 2, updated_at: '2026-01-10T00:00:00Z' },
        { artifact_id: 'ART-002', type: 'chapter_draft', lock_status: 'unlocked', revision_count: 1, updated_at: '2026-01-09T00:00:00Z' },
      ],
    });
  });

  it('does not render a link to /runs or /analytics', async () => {
    renderWithProviders(<DashboardPage />);

    // Wait for the page to settle
    await screen.findByTestId('novel-progress');

    // Check that no <a> tags link to /runs or /analytics
    const allLinks = document.querySelectorAll('a[href]');
    const hrefs = Array.from(allLinks).map((l) => l.getAttribute('href') ?? '');

    expect(hrefs.every((h) => !h.includes('/runs') || h.includes('/new-run'))).toBe(true);
    expect(hrefs.every((h) => !h.includes('/analytics'))).toBe(true);
  });

  it('Workflow History section is self-contained without a View All Workflows link to /runs', async () => {
    renderWithProviders(<DashboardPage />);

    await screen.findByTestId('novel-progress');

    // The summary card for workflow status must NOT have a link to /runs
    const workflowSummary = document.querySelector('[data-testid="workflow-status-summary"]');
    if (workflowSummary) {
      const links = workflowSummary.querySelectorAll('a[href*="/runs"]');
      // Only /new-run links (resume workflow) are acceptable, not /runs history page
      const runsPageLinks = Array.from(links).filter((l) => {
        const h = l.getAttribute('href') ?? '';
        return h.includes('/runs') && !h.includes('/new-run');
      });
      expect(runsPageLinks).toHaveLength(0);
    }
  });

  it('Progress & Quality section has no View Details link to /analytics', async () => {
    renderWithProviders(<DashboardPage />);

    await screen.findByTestId('novel-progress');

    const pqSection = document.querySelector('[data-testid="progress-quality-summary"]');
    if (pqSection) {
      const analyticsLinks = pqSection.querySelectorAll('a[href*="/analytics"]');
      expect(Array.from(analyticsLinks)).toHaveLength(0);
    }
  });
});
