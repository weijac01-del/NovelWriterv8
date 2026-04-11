import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getProjectPipelineAnalytics, getProjectQATrends } from '../api/client';
import { Card } from '../components/shared/Card';
import { Badge } from '../components/shared/Badge';
import { DetailsDisclosure } from '../components/shared/DetailsDisclosure';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import ModeIndicator from '../components/shared/ModeIndicator';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { formatStageLabel, formatQAStatus } from '../utils/displayLabels';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { GovernancePanel } from '../components/shared/GovernancePanel';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';

function formatDuration(ms: number | null): string {
  if (ms == null) return '—';
  if (ms < 1000) return `${Math.round(ms)}ms`;
  if (ms < 60_000) return `${(ms / 1000).toFixed(1)}s`;
  return `${(ms / 60_000).toFixed(1)}m`;
}

function formatPercent(rate: number): string {
  return `${(rate * 100).toFixed(1)}%`;
}

function passRateVariant(rate: number) {
  if (rate >= 0.9) return 'success' as const;
  if (rate >= 0.7) return 'warning' as const;
  return 'error' as const;
}

export function AnalyticsPage() {
  const {
    currentProjectTitle,
    currentProjectId,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();

  const { blockers, isExportReady, isWorkflowComplete, hasEditorialIssues, handoff } = useProjectHandoffState(currentProjectId);

  const [showStageDetails, setShowStageDetails] = useState(false);

  const analyticsQuery = useQuery({
    queryKey: ['pipeline-analytics', currentProjectId],
    queryFn: () => getProjectPipelineAnalytics(currentProjectId!),
    enabled: hasProject,
  });

  const trendsQuery = useQuery({
    queryKey: ['qa-trends', currentProjectId],
    queryFn: () => getProjectQATrends(currentProjectId!),
    enabled: hasProject,
  });

  if (resolution === 'resolving' || (analyticsQuery.isLoading && trendsQuery.isLoading)) {
    return <LoadingSpinner message="Loading progress data…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Progress & Quality"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (analyticsQuery.isError && trendsQuery.isError) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load progress data"
        message="Progress & Quality metrics are temporarily unavailable."
        detail="Retry to restore workflow analytics, editorial trends, and governance readiness signals."
        action={{ label: 'Retry', onClick: () => { analyticsQuery.refetch(); trendsQuery.refetch(); } }}
      />
    );
  }

  const data = analyticsQuery.data;
  const trends = trendsQuery.data;

  const hasTrends = !!(trends && trends.trends && trends.trends.length > 0);
  const bothSettled = !analyticsQuery.isLoading && !trendsQuery.isLoading;
  const partialError = bothSettled && (analyticsQuery.isError || trendsQuery.isError);

  if (bothSettled && (!data || data.total_runs === 0) && !hasTrends) {
    return (
      <div className="analytics-page">
        <div className="page-header">
          <h1 className="page-title">Progress &amp; Quality</h1>
          <p className="page-subtitle">{`${currentProjectTitle ?? currentProjectId} — No progress metrics recorded yet`}</p>
        </div>
        <Card title="No project data yet">
          <EmptyState
            message="Complete a guided workflow to start collecting progress and editorial data. Metrics are recorded automatically for each workflow."
          />
        </Card>
      </div>
    );
  }

  return (
    <div className="analytics-page">
      {/* Secondary-view notice: Progress & Quality is summarized on Project Overview */}
      <div
        className="card"
        style={{
          marginBottom: 'var(--space-4)',
          padding: 'var(--space-3) var(--space-4)',
          background: 'var(--color-surface-raised, #f9fafb)',
          borderLeft: '3px solid var(--color-primary, #3b82f6)',
        }}
        data-testid="analytics-page-secondary-notice"
      >
        <p className="text-sm" style={{ margin: 0 }}>
          <strong>Progress &amp; Quality is now summarized on Project Overview.</strong>{' '}
          This page provides the full analytics detail view —{' '}
          <Link
            to={currentProjectId ? `/dashboard?project_id=${encodeURIComponent(currentProjectId)}` : '/dashboard'}
            className="text-sm"
            style={{ textDecoration: 'underline' }}
          >
            Go to Project Overview
          </Link>{' '}
          for your project command center.
        </p>
      </div>
      <div className="page-header">
        <div className="flex items-center gap-2 flex-wrap">
          <h1 className="page-title">Progress &amp; Quality</h1>
          <ModeIndicator compact />
          <p className="page-subtitle">
            {data
              ? `${currentProjectTitle ?? currentProjectId} • ${data.total_runs} workflow${data.total_runs !== 1 ? 's' : ''} recorded${data.last_updated ? ` • Last updated ${new Date(data.last_updated).toLocaleDateString()}` : ''}`
              : `${currentProjectTitle ?? currentProjectId} — Progress & Quality`}
          </p>
        </div>
      </div>
      {partialError && (
        <div className="mb-4">
          <EmptyState
            variant="partial"
            title="Some progress panels are unavailable"
            message="Some Progress & Quality panels may be missing because one data source failed to load."
            action={{ label: 'Retry Missing Data', onClick: () => { analyticsQuery.refetch(); trendsQuery.refetch(); } }}
          />
        </div>
      )}

      {/* Phase 3 — Governance overview */}
      {currentProjectId && (
        <>
          {/* Readiness Signals */}
          {handoff && (
            <div className="card mb-4" data-testid="readiness-signals">
              <div className="card-header">
                <h3 className="card-title">Readiness Signals</h3>
              </div>
              <div className="card-body">
                <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
                  <div className="card stat-card">
                    <div className="stat-card-label">Draft Ready</div>
                    <div className="stat-card-value"><Badge label={handoff.draft_ready ? 'Ready' : 'Not Ready'} variant={handoff.draft_ready ? 'success' : 'error'} /></div>
                    <div className="stat-card-meta">{handoff.draft_ready ? 'Ready for drafting' : 'Blocked'}</div>
                  </div>
                  <div className="card stat-card">
                    <div className="stat-card-label">Export Ready</div>
                    <div className="stat-card-value"><Badge label={isExportReady ? 'Ready' : 'Not Ready'} variant={isExportReady ? 'success' : 'error'} /></div>
                    <div className="stat-card-meta">{isExportReady ? 'Ready for export' : 'Not ready'}</div>
                  </div>
                  <div className="card stat-card">
                    <div className="stat-card-label">Workflow</div>
                    <div className="stat-card-value"><Badge label={isWorkflowComplete ? 'Complete' : 'In Progress'} variant={isWorkflowComplete ? 'success' : 'info'} /></div>
                    <div className="stat-card-meta">{isWorkflowComplete ? 'Complete' : 'In progress'}</div>
                  </div>
                </div>

                {/* Blockers — hard stops */}
                {blockers.length > 0 && (
                  <div className="dashboard-alert dashboard-alert--error mb-2">
                    <strong>Blockers ({blockers.length}):</strong>{' '}
                    {blockers.map((b) => b.message).join('; ')}
                  </div>
                )}

                {/* Editorial issues — warnings */}
                {hasEditorialIssues && (
                  <div className="dashboard-alert dashboard-alert--warning mb-2">
                    <strong>Editorial Issues:</strong> There are unresolved editorial findings that need attention before export.
                  </div>
                )}

                {blockers.length === 0 && !hasEditorialIssues && (
                  <p className="text-sm text-muted">No blockers or outstanding issues. Project is in good standing.</p>
                )}
              </div>
            </div>
          )}

          <DetailsDisclosure title="Governance Details">
            <GovernancePanel projectId={currentProjectId} />
          </DetailsDisclosure>
        </>
      )}

      {partialError && (
        <div className="analytics-inline-alert" role="status">
          Some sections could not be refreshed. Showing the latest available results.
        </div>
      )}

      {/* Summary Cards */}
      {data && data.total_runs > 0 && (
        <>
          <div className="analytics-kpi-grid">
            <div className="analytics-kpi-card analytics-kpi-card--emphasis">
              <div className="stat-card-label">Total Workflows</div>
              <div className="stat-card-value">{data.total_runs}</div>
              <div className="stat-card-meta">
                {data.successful_runs} completed • {data.failed_runs} failed
              </div>
            </div>
            <div className="analytics-kpi-card analytics-kpi-card--emphasis">
              <div className="stat-card-label">Completion Rate</div>
              <div className="stat-card-value">{formatPercent(data.success_rate)}</div>
              <Badge label={data.success_rate >= 0.8 ? 'Healthy' : 'Needs Attention'} variant={passRateVariant(data.success_rate)} />
            </div>
            <div className="analytics-kpi-card analytics-kpi-card--emphasis">
              <div className="stat-card-label">Editorial Quality</div>
              <div className="stat-card-value">{formatPercent(data.qa_pass_rate)}</div>
              <Badge label={data.qa_pass_rate >= 0.7 ? 'Good' : 'Low'} variant={passRateVariant(data.qa_pass_rate)} />
            </div>
          </div>
          <div className="analytics-summary-grid">
            <div className="analytics-kpi-card">
              <div className="stat-card-label">Avg Word Count</div>
              <div className="stat-card-value">{Math.round(data.avg_word_count).toLocaleString()}</div>
              <div className="stat-card-meta">
                Avg {Math.round(data.avg_chapter_count)} chapters
              </div>
            </div>
            <div className="analytics-kpi-card">
              <div className="stat-card-label">Revision Rate</div>
              <div className="stat-card-value">{formatPercent(data.revision_rate)}</div>
              <div className="stat-card-meta">Workflows requiring a revision plan</div>
            </div>
            {data.most_common_failure_stage ? (
              <div className="analytics-kpi-card">
                <div className="stat-card-label">Most Common Blocker</div>
                <div className="stat-card-value analytics-failure-stage">
                  {formatStageLabel(data.most_common_failure_stage)}
                </div>
                <Badge label="Attention" variant="warning" />
              </div>
            ) : null}
          </div>
        </>
      )}
      {data && data.total_runs > 0 && data.total_runs < 3 && (
        <p className="text-xs text-muted" style={{ marginTop: 4, marginBottom: 8 }}>
          Metrics are based on a small number of workflows and may not be fully representative.
        </p>
      )}
      {data && (
        <p className="text-xs text-muted" style={{ marginTop: 4, marginBottom: 8 }}>
          Some progress data is missing: {data.metrics_completeness == null ? '—' : `${(data.metrics_completeness * 100).toFixed(1)}%`} complete (missing values render as — in stage and workflow views).
        </p>
      )}

      {/* Stage Progress Table */}
      {data && data.stage_aggregates && data.stage_aggregates.length > 0 && (
        <div>
          <button className="btn btn-ghost btn-sm" style={{ marginBottom: '0.5rem' }} onClick={() => setShowStageDetails(v => !v)}>
            {showStageDetails ? 'Hide Stage Details' : 'Show Stage Details'}
          </button>
          {showStageDetails && (
            <Card title="Stage Progress" subtitle="Completion rate and timing by stage" className="analytics-surface-card">
              <div className="analytics-table-wrapper">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Stage</th>
                      <th>Workflows</th>
                      <th>Success Rate</th>
                      <th>Avg Duration</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.stage_aggregates.map((stage) => (
                      <tr key={stage.stage}>
                        <td className="analytics-stage-name">{formatStageLabel(stage.stage)}</td>
                        <td>{stage.total_runs}</td>
                        <td>{formatPercent(stage.pass_rate)}</td>
                        <td>{formatDuration(stage.avg_duration_ms)}</td>
                        <td>
                          <Badge
                            label={stage.pass_rate >= 0.9 ? 'Healthy' : stage.pass_rate >= 0.7 ? 'Warning' : 'Critical'}
                            variant={passRateVariant(stage.pass_rate)}
                          />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          )}
        </div>
      )}

      {/* Editorial Trends */}
      {trends && trends.trends.length > 0 && (
        <Card
          title="Editorial Trends"
          subtitle={`Overall pass rate: ${formatPercent(trends.overall_pass_rate)} • Revision rate: ${formatPercent(trends.revision_rate)}`}
          className="analytics-surface-card"
        >
          <div className="analytics-trends">
            {trends.trends.map((trend) => (
              <div key={trend.run_id} className="analytics-trend-item">
                <div className="analytics-trend-header">
                  <span className="analytics-trend-run truncate" title={trend.run_id}>{trend.run_id}</span>
                  <Badge
                    label={formatQAStatus(trend.overall_status)}
                    variant={trend.overall_status === 'pass' ? 'success' : 'error'}
                  />
                </div>
                <div className="analytics-trend-bar-container">
                  <div
                    className={`analytics-trend-bar ${trend.overall_status === 'pass' ? 'analytics-trend-bar--pass' : 'analytics-trend-bar--fail'}`}
                    style={{ width: `${trend.pass_rate * 100}%` }}
                  />
                </div>
                <div className="analytics-trend-meta">
                  {trend.checks_passed}/{trend.checks_total} checks
                  {trend.narrative_score != null ? ` • Narrative: ${(trend.narrative_score * 100).toFixed(0)}%` : ''}
                  {trend.revision_applied ? ' • 🔄 Revision pass applied' : ''}
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Genre Distribution */}
      {data && data.genre_distribution && Object.keys(data.genre_distribution).length > 0 && (
        <Card title="Genre Distribution" className="analytics-surface-card">
          <div className="analytics-genre-grid">
            {Object.entries(data.genre_distribution)
              .sort(([, a], [, b]) => b - a)
              .map(([genre, count]) => (
                <div key={genre} className="analytics-genre-item">
                  <span className="analytics-genre-name">{genre}</span>
                  <span className="analytics-genre-count">{count}</span>
                </div>
              ))}
          </div>
        </Card>
      )}
    </div>
  );
}
