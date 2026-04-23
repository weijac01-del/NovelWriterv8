import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AnalyticsPage } from '../pages/AnalyticsPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';

vi.mock('../api/client', () => ({
  getProjectPipelineAnalytics: vi.fn(),
  getProjectQATrends: vi.fn(),
}));

import { getProjectPipelineAnalytics, getProjectQATrends } from '../api/client';

describe('analytics page truth', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('does not show "No Data Yet" when trends data exists even if analytics summary has zero runs', async () => {
    vi.mocked(getProjectPipelineAnalytics).mockResolvedValue({
      total_runs: 0,
      successful_runs: 0,
      failed_runs: 0,
      success_rate: 0,
      avg_word_count: 0,
      avg_chapter_count: 0,
      avg_total_duration_ms: 0,
      qa_pass_rate: 0,
      revision_rate: 0,
      stage_aggregates: [],
      qa_trends: [],
      genre_distribution: {},
      most_common_failure_stage: null,
      last_updated: '',
    } as never);

    vi.mocked(getProjectQATrends).mockResolvedValue({
      trends: [
        {
          run_id: 'GPRUN-001',
          recorded_at: '2026-01-15',
          overall_status: 'pass',
          checks_passed: 5,
          checks_total: 5,
          pass_rate: 1.0,
          narrative_score: 0.85,
          revision_applied: false,
        },
      ],
      overall_pass_rate: 1.0,
      revision_rate: 0,
    } as never);

    renderWithProviders(<AnalyticsPage />, ['/analytics'], { project: DEFAULT_TEST_PROJECT });

    // Should NOT show "No Data Yet" because trends exist
    await waitFor(() => {
      expect(screen.queryByText('No Data Yet')).not.toBeInTheDocument();
    });
    // Should show the QA trends data
    expect(await screen.findByText('GPRUN-001')).toBeInTheDocument();
  });

  it('shows "No Data Yet" when both analytics and trends are empty', async () => {
    vi.mocked(getProjectPipelineAnalytics).mockResolvedValue({
      total_runs: 0,
      successful_runs: 0,
      failed_runs: 0,
      success_rate: 0,
      avg_word_count: 0,
      avg_chapter_count: 0,
      avg_total_duration_ms: 0,
      qa_pass_rate: 0,
      revision_rate: 0,
      stage_aggregates: [],
      qa_trends: [],
      genre_distribution: {},
      most_common_failure_stage: null,
      last_updated: '',
    } as never);

    vi.mocked(getProjectQATrends).mockResolvedValue({
      trends: [],
      overall_pass_rate: 0,
      revision_rate: 0,
    } as never);

    renderWithProviders(<AnalyticsPage />, ['/analytics'], { project: DEFAULT_TEST_PROJECT });

    expect(await screen.findByText('No project data yet')).toBeInTheDocument();
  });

  it('renders analytics summary without crashing when stage_aggregates is present', async () => {
    vi.mocked(getProjectPipelineAnalytics).mockResolvedValue({
      total_runs: 2,
      successful_runs: 1,
      failed_runs: 1,
      success_rate: 0.5,
      avg_word_count: 25000,
      avg_chapter_count: 5,
      avg_total_duration_ms: 30000,
      qa_pass_rate: 0.5,
      revision_rate: 0.5,
      stage_aggregates: [
        { stage: 'drafting', total_runs: 2, pass_count: 1, fail_count: 1, pass_rate: 0.5, avg_duration_ms: 1500, min_duration_ms: 1000, max_duration_ms: 2000, p95_duration_ms: 1900 },
      ],
      qa_trends: [],
      genre_distribution: { 'Thriller': 2 },
      most_common_failure_stage: 'drafting',
      last_updated: '2026-01-15',
    } as never);

    vi.mocked(getProjectQATrends).mockResolvedValue({
      trends: [],
      overall_pass_rate: 0.5,
      revision_rate: 0.5,
    } as never);

    renderWithProviders(<AnalyticsPage />, ['/analytics'], { project: DEFAULT_TEST_PROJECT });

    // Should render the analytics page title (not "No Data Yet")
    expect(await screen.findByText('Total Workflows')).toBeInTheDocument();
    expect(screen.queryByText('No Data Yet')).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: 'Show Stage Details' }));
    expect(screen.getByText('Stage Progress')).toBeInTheDocument();
  });

  it('shows one partial-state callout when one analytics source fails', async () => {
    vi.mocked(getProjectPipelineAnalytics).mockRejectedValue(new Error('analytics unavailable'));
    vi.mocked(getProjectQATrends).mockResolvedValue({
      trends: [
        {
          run_id: 'GPRUN-007',
          recorded_at: '2026-01-20',
          overall_status: 'pass',
          checks_passed: 4,
          checks_total: 5,
          pass_rate: 0.8,
          narrative_score: 0.7,
          revision_applied: false,
        },
      ],
      overall_pass_rate: 0.8,
      revision_rate: 0.2,
    } as never);

    renderWithProviders(<AnalyticsPage />, ['/analytics'], { project: DEFAULT_TEST_PROJECT });

    expect(await screen.findByText('Some progress panels are unavailable')).toBeInTheDocument();
    expect(screen.queryByText('Some sections could not be refreshed. Showing the latest available results.')).not.toBeInTheDocument();
  });
});
