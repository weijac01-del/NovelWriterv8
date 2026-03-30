import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { getDashboard, getRuns } from '../api/client';
import { Card } from '../components/shared/Card';
import { DataTable } from '../components/shared/DataTable';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import type { RunSummary } from '../types/api';
import { useAppStore } from '../store/appStore';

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
  const lastSurface = useAppStore((s) => s.lastSurface);
  const currentProjectId = useAppStore((s) => s.currentProjectId);
  const currentProjectTitle = useAppStore((s) => s.currentProjectTitle);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);

  const dashboardQuery = useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboard,
  });

  const runsQuery = useQuery({
    queryKey: ['runs', currentProjectId],
    queryFn: () => getRuns(currentProjectId ? { project_id: currentProjectId } : undefined),
  });

  const data = dashboardQuery.data;
  const recentRuns = runsQuery.data?.runs?.slice(0, 10) ?? data?.recent_runs?.slice(0, 10) ?? [];
  const hasExistingWork = recentRuns.length > 0;

  const openWritingStudio = () => {
    if (currentProjectId) {
      navigate(`/workstation?project_id=${encodeURIComponent(currentProjectId)}`);
      return;
    }
    navigate('/projects');
  };
  const openPlanningBoard = () => {
    if (currentProjectId) {
      navigate(`/workstation?project_id=${encodeURIComponent(currentProjectId)}&tab=planning`);
      return;
    }
    navigate('/projects');
  };

  const runsColumns = [
    {
      key: 'checkpoint_id',
      label: 'Workflow ID',
      render: (row: RunSummary) => (
        <span className="text-mono text-sm truncate">{row.checkpoint_id}</span>
      ),
    },
    {
      key: 'project_title',
      label: 'Project',
      render: (row: RunSummary) => (
        <span className="text-sm">{row.project_title ?? row.project_id ?? '—'}</span>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      render: (row: RunSummary) => (
        <Badge label={row.status ?? '—'} variant={statusVariant(row.status)} />
      ),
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
      render: (row: RunSummary) => (
        <span className="text-sm">{row.token_total?.toLocaleString() ?? '—'}</span>
      ),
    },
    {
      key: '_actions',
      label: 'Open',
      render: (row: RunSummary) => (
        <div className="flex gap-2">
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              if (row.project_id) {
                setCurrentProject(row.project_id, row.project_title ?? row.project_id);
              }
              navigate(
                row.project_id
                  ? `/workstation?project_id=${encodeURIComponent(row.project_id)}`
                  : '/projects',
              );
            }}
          >
            Writing Studio
          </button>
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              if (row.project_id) {
                setCurrentProject(row.project_id, row.project_title ?? row.project_id);
              }
              navigate(`/new-run?run_id=${encodeURIComponent(row.checkpoint_id)}&resume=1`);
            }}
          >
            Open Workflow
          </button>
        </div>
      ),
    },
  ];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Project Overview</h1>
          <p className="page-subtitle">
            {currentProjectTitle
              ? `${currentProjectTitle} — continue where you left off or start something new`
              : 'Your projects — continue where you left off or start something new'}
          </p>
        </div>
      </div>

      {/* Reentry Surface Chooser — shown when user has existing work */}
      {hasExistingWork && (
        <div className="grid-stats" style={{ marginBottom: '1.5rem' }}>
          <div
            className={`card stat-card ${lastSurface === 'workflow' ? 'stat-card--highlighted' : ''}`}
            style={{ cursor: 'pointer' }}
            onClick={() => navigate('/new-run')}
          >
            <div className="stat-card-label">✨ Guided Workflow</div>
            <div className="stat-card-meta">Step-by-step guided project creation with built-in checkpoints</div>
          </div>
          <div
            className={`card stat-card ${lastSurface === 'writing-studio' || lastSurface === 'planning-board' ? 'stat-card--highlighted' : ''}`}
            style={{ cursor: 'pointer' }}
            onClick={openWritingStudio}
          >
            <div className="stat-card-label">🖊️ Writing Studio</div>
            <div className="stat-card-meta">Full-control workspace for document governance, review, versions, and export readiness</div>
          </div>
          <div
            className={`card stat-card ${lastSurface === 'planning-board' ? 'stat-card--highlighted' : ''}`}
            style={{ cursor: 'pointer' }}
            onClick={openPlanningBoard}
          >
            <div className="stat-card-label">📋 Planning Board</div>
            <div className="stat-card-meta">Focused structural planning with direct board access and Writing Studio handoff</div>
          </div>
        </div>
      )}

      {/* New Project CTA — always visible but not dominant when work exists */}
      {!hasExistingWork && (
        <div className="gp-dashboard-cta" onClick={() => navigate('/new-run')}>
          <div className="gp-dashboard-cta-content">
            <h2 className="gp-dashboard-cta-title">✨ Ready to start a new novel project?</h2>
            <p className="gp-dashboard-cta-text">
              Start a guided workflow and let NovelWriter develop your concept, build your blueprint,
              plan your chapters, draft your manuscript, and assemble your export package.
            </p>
            <button className="btn btn-primary">Start a New Project →</button>
          </div>
        </div>
      )}

      {/* Stats grid — writer-relevant metrics first */}
      <div className="grid-stats">
        <div className="card stat-card">
          <div className="stat-card-label">Revision Queue</div>
          <div className="stat-card-value">
            {dashboardQuery.isLoading ? '…' : (data?.repair_queue ?? 0)}
          </div>
          <div className="stat-card-meta">Items awaiting revision</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Recent Documents</div>
          <div className="stat-card-value">
            {dashboardQuery.isLoading ? '…' : (data?.recent_artifacts ?? 0)}
          </div>
          <div className="stat-card-meta">Generated this session</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Total Projects</div>
          <div className="stat-card-value">
            {dashboardQuery.isLoading ? '…' : (data?.benchmark_summary?.runs ?? 0)}
          </div>
          <div className="stat-card-meta">
            Latest: {data?.benchmark_summary?.latest ?? '—'}
          </div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Continuity Alerts</div>
          <div className="stat-card-value">
            {dashboardQuery.isLoading ? '…' : (data?.continuity_warnings ?? 0)}
          </div>
          <div className="stat-card-meta">Active issues to resolve</div>
        </div>
      </div>

      {/* Recent projects table */}
      <Card title="Recent Workflows" subtitle="Resume an existing workflow or start a new one">
        {runsQuery.isLoading ? (
          <LoadingSpinner message="Loading recent workflows…" />
        ) : (
          <DataTable<RunSummary>
            columns={runsColumns}
            data={recentRuns}
            emptyMessage="No workflows found for this project — start a new project above"
          />
        )}
      </Card>

      {/* Quick actions */}
      <div className="mt-6">
        <Card title="Quick Actions">
          <div className="flex gap-3">
            <button className="btn btn-primary" onClick={openWritingStudio}>
              🖊️ Open Writing Studio
            </button>
            <button className="btn btn-secondary" onClick={openPlanningBoard}>
              📋 Planning Board
            </button>
            <button className="btn btn-secondary" onClick={() => navigate('/runs')}>
              🧭 Workflow History
            </button>
            <button className="btn btn-secondary" onClick={() => navigate('/artifacts')}>
              📁 Browse Documents
            </button>
          </div>
        </Card>
      </div>

      {dashboardQuery.isError && (
        <p className="text-sm text-muted mt-4">
          Could not load some dashboard data.{' '}
          <button className="btn btn-ghost btn-sm" onClick={() => dashboardQuery.refetch()}>Retry</button>
        </p>
      )}
    </div>
  );
}
