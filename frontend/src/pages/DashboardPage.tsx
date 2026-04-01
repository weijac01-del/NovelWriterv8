import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link, useNavigate } from 'react-router-dom';
import { getArtifacts, getGovernanceSummary, getRuns } from '../api/client';
import { Card } from '../components/shared/Card';
import { DataTable } from '../components/shared/DataTable';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import ModeIndicator from '../components/shared/ModeIndicator';
import { GovernanceSummary } from '../components/shared/GovernanceSummary';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import type { RunSummary } from '../types/api';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import { useProjectHandoffState, surfaceToPath } from '../hooks/useProjectHandoffState';
import { surfaceIcon, formatProjectState } from '../utils/displayLabels';

function statusVariant(status?: string) {
  switch (status) {
    case 'completed': return 'success' as const;
    case 'running': return 'info' as const;
    case 'failed': return 'error' as const;
    case 'pending': return 'warning' as const;
    default: return 'neutral' as const;
  }
}

export function DashboardPage() {
  const navigate = useNavigate();
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
    setCurrentProject,
  } = useResolvedProject();

  const { handoff, surfaces, blockers, isExportReady, isWorkflowComplete, hasEditorialIssues } = useProjectHandoffState(currentProjectId);

  const runsQuery = useQuery({
    queryKey: ['project-overview-runs', currentProjectId],
    queryFn: () => getRuns(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const artifactsQuery = useQuery({
    queryKey: ['project-overview-artifacts', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });
  const governanceSummaryQuery = useQuery({
    queryKey: ['project-overview-governance-summary', currentProjectId],
    queryFn: () => getGovernanceSummary(currentProjectId!),
    enabled: hasProject,
  });

  const recentRuns = runsQuery.data?.runs?.slice(0, 10) ?? [];
  const artifactTotals = useMemo(() => {
    const artifacts = artifactsQuery.data?.artifacts ?? [];
    const locked = artifacts.filter((a) => a.lock_status === 'locked').length;
    const revised = artifacts.filter((a) => (a.revision_count ?? 1) > 1).length;
    const types = new Set(artifacts.map((a) => a.type).filter(Boolean));
    return { total: artifacts.length, locked, revised, types: types.size };
  }, [artifactsQuery.data?.artifacts]);
  const governanceSummary = governanceSummaryQuery.data;
  const advisoryCount = (governanceSummary?.warning_count ?? 0) + (governanceSummary?.informational_count ?? 0);
  const unresolvedReconcileCount = governanceSummary?.unresolved_reconcile_count ?? 0;
  const openImpactReports = governanceSummary?.open_impact_reports ?? 0;
  const reviewAttentionCount = unresolvedReconcileCount + openImpactReports;
  const primarySurface = surfaces[0] ?? null;
  const firstGovernanceAction = governanceSummary?.next_actions ? governanceSummary.next_actions[0] : undefined;
  const firstHandoffAction = handoff?.governance_next_actions ? handoff.governance_next_actions[0] : undefined;

  const runsColumns = [
    {
      key: 'checkpoint_id',
      label: 'Workflow ID',
      render: (row: RunSummary) => <span className="text-mono text-sm truncate" title={row.checkpoint_id}>{row.checkpoint_id}</span>,
    },
    {
      key: 'status',
      label: 'Status',
      render: (row: RunSummary) => <Badge label={row.status ?? '—'} variant={statusVariant(row.status)} />,
    },
    {
      key: 'created_at',
      label: 'Created',
      render: (row: RunSummary) => (
        <span className="text-sm text-muted">
          {row.created_at ? new Date(row.created_at).toLocaleDateString() : '—'}
        </span>
      ),
    },
    {
      key: 'token_total',
      label: 'Tokens',
      render: (row: RunSummary) => <span className="text-sm">{row.token_total?.toLocaleString() ?? '—'}</span>,
    },
    {
      key: '_actions',
      label: 'Open',
      render: (row: RunSummary) => (
        <div className="flex gap-2">
          {(() => {
            const targetProjectId = row.project_id ?? currentProjectId;
            return (
              <>
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              if (row.project_id) setCurrentProject(row.project_id, row.project_title ?? row.project_id);
              navigate(targetProjectId ? buildProjectPath('/workstation', targetProjectId) : '/projects');
            }}
          >
            Writing Studio
          </button>
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              navigate(
                targetProjectId
                  ? buildProjectPath('/new-run', targetProjectId, {
                    run_id: row.checkpoint_id,
                    resume: 1,
                  })
                  : '/projects',
              );
            }}
          >
            Open Workflow
          </button>
              </>
            );
          })()}
        </div>
      ),
    },
  ];

  if (resolution === 'resolving') {
    return <LoadingSpinner message="Resolving project context…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Project Overview"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (runsQuery.isLoading || artifactsQuery.isLoading || governanceSummaryQuery.isLoading) {
    return <LoadingSpinner message="Loading project overview…" />;
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Project Overview</h1>
            <ModeIndicator compact />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
        </div>
      </div>

      {/* Stage & Status Summary — always visible at top */}
      {handoff && (
        <div className="card mb-4" data-testid="project-handoff-banner">
          <div className="card-header">
            <h3 className="card-title">Current Stage &amp; Status</h3>
            <div className="flex gap-2 flex-wrap">
              <Badge label={formatProjectState(handoff.workflow_status)} variant={handoff.workflow_status === 'completed' ? 'success' : handoff.workflow_status === 'failed' ? 'error' : 'info'} />
              {handoff.spec_locked && <Badge label="Blueprint Locked" variant="success" />}
              {hasEditorialIssues && <Badge label="Editorial Issues" variant="warning" />}
              {isExportReady && <Badge label="Export Ready" variant="success" title="Export is ready: QA checks passed, revision gates cleared, and Blueprint is locked." />}
              {!isExportReady && isWorkflowComplete && <Badge label="Export Blocked" variant="error" title="Export is blocked: resolve all QA issues and pass revision gates before exporting." />}
            </div>
          </div>
          <div className="card-body">
            <div className="flex gap-2 flex-wrap mb-2">
              <GovernanceSummary
                workflowMode={handoff.workflow_mode}
                governingState={handoff.spec_locked ? 'locked' : 'unlocked'}
                compact
              />
            </div>

            {/* Blockers vs Warnings */}
            <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
              <div className="card stat-card">
                <div className="stat-card-label">Blockers</div>
                <div className={`stat-card-value ${blockers.length > 0 ? 'text-error' : ''}`}>{blockers.length}</div>
                <div className="stat-card-meta">Hard stops for draft/export progression</div>
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Advisory Warnings</div>
                <div className={`stat-card-value ${advisoryCount > 0 ? 'text-warning' : ''}`}>{advisoryCount}</div>
                <div className="stat-card-meta">Warnings + informational governance signals</div>
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Review / Reconciliation</div>
                <div className={`stat-card-value ${reviewAttentionCount > 0 ? 'text-warning' : ''}`}>{reviewAttentionCount}</div>
                <div className="stat-card-meta">
                  {unresolvedReconcileCount} reconcile pending • {openImpactReports} impact report{openImpactReports !== 1 ? 's' : ''}
                </div>
              </div>
            </div>

            {blockers.length > 0 && (
              <div className="dashboard-alert dashboard-alert--error mb-2">
                <strong>Blockers:</strong> {blockers.map((b) => b.message).join('; ')}
              </div>
            )}
            {advisoryCount > 0 && (
              <div className="dashboard-alert dashboard-alert--warning mb-2">
                <strong>Advisory:</strong> {firstGovernanceAction ?? firstHandoffAction ?? 'Review governance details in Progress & Quality.'}
              </div>
            )}
            {reviewAttentionCount > 0 && (
              <div className="dashboard-alert dashboard-alert--warning">
                Review attention needed: {unresolvedReconcileCount} reconciliation item{unresolvedReconcileCount !== 1 ? 's' : ''} and {openImpactReports} open impact report{openImpactReports !== 1 ? 's' : ''}.
              </div>
            )}
          </div>
        </div>
      )}

      {/* What Should I Do Next? */}
      {(primarySurface || surfaces.length > 0) && (
        <div className="card mb-4" data-testid="dashboard-next-steps">
          <div className="card-header">
            <h3 className="card-title">What Should I Do Next?</h3>
          </div>
          <div className="card-body">
            {primarySurface && (
              <div className="dashboard-next-primary mb-3">
                <Link
                  to={surfaceToPath(primarySurface, currentProjectId ?? null)}
                  className="btn btn-primary"
                  data-testid={`dashboard-handoff-primary-${primarySurface.surface}`}
                >
                  {surfaceIcon(primarySurface.surface)} {primarySurface.label}
                </Link>
                {primarySurface.reason && (
                  <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>{primarySurface.reason}</p>
                )}
              </div>
            )}
            <div className="flex gap-2 flex-wrap">
              {surfaces.slice(primarySurface ? 1 : 0, 3).map((s, i) => (
                <div key={`${s.surface}-${i}`} style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                  <Link
                    to={surfaceToPath(s, currentProjectId ?? null)}
                    className="btn btn-secondary btn-sm"
                    data-testid={`dashboard-handoff-${s.surface}`}
                  >
                    {surfaceIcon(s.surface)} {s.label}
                  </Link>
                  {s.reason && <span className="text-xs text-muted">{s.reason}</span>}
                </div>
              ))}
              <Link
                to={buildProjectPath('/analytics', currentProjectId)}
                className="btn btn-secondary btn-sm"
                data-testid="dashboard-progress-quality"
              >
                📈 Progress &amp; Quality
              </Link>
            </div>
          </div>
        </div>
      )}

      {/* Key Outputs */}
      <div className="grid-stats">
        <div className="card stat-card">
          <div className="stat-card-label">Workflow Runs</div>
          <div className="stat-card-value">{runsQuery.data?.runs.length ?? 0}</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Documents</div>
          <div className="stat-card-value">{artifactTotals.total}</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Locked Documents</div>
          <div className="stat-card-value">{artifactTotals.locked}</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Documents with Versions</div>
          <div className="stat-card-value">{artifactTotals.revised}</div>
          <div className="stat-card-meta">Across {artifactTotals.types} document types</div>
        </div>
      </div>

      <Card title="Recent Workflows" subtitle="Most recent workflows for this project">
        <DataTable<RunSummary>
          columns={runsColumns}
          data={recentRuns}
          emptyMessage="No workflows found for this project."
        />
      </Card>

      <div className="mt-6">
        <Card title="Quick Actions">
          <div className="quick-actions">
            <button className="btn btn-primary" onClick={() => navigate(buildProjectPath('/workstation', currentProjectId))}>🖊️ Open Writing Studio</button>
            <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/planning', currentProjectId))}>📋 Planning Board</button>
            <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/runs', currentProjectId))}>🧭 Workflow History</button>
            <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/artifacts', currentProjectId))}>📁 Open Documents</button>
          </div>
        </Card>
      </div>
    </div>
  );
}
