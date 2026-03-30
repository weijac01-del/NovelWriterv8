import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { getArtifacts, getRuns } from '../api/client';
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
  const currentProjectId = useAppStore((s) => s.currentProjectId);
  const currentProjectTitle = useAppStore((s) => s.currentProjectTitle);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);

  const runsQuery = useQuery({
    queryKey: ['project-overview-runs', currentProjectId],
    queryFn: () => getRuns(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: !!currentProjectId,
  });

  const artifactsQuery = useQuery({
    queryKey: ['project-overview-artifacts', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: !!currentProjectId,
  });

  const recentRuns = runsQuery.data?.runs?.slice(0, 10) ?? [];
  const artifactTotals = useMemo(() => {
    const artifacts = artifactsQuery.data?.artifacts ?? [];
    const locked = artifacts.filter((a) => a.lock_status === 'locked').length;
    const revised = artifacts.filter((a) => (a.revision_count ?? 1) > 1).length;
    const types = new Set(artifacts.map((a) => a.type).filter(Boolean));
    return { total: artifacts.length, locked, revised, types: types.size };
  }, [artifactsQuery.data?.artifacts]);

  const runsColumns = [
    {
      key: 'checkpoint_id',
      label: 'Workflow ID',
      render: (row: RunSummary) => <span className="text-mono text-sm truncate">{row.checkpoint_id}</span>,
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
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              if (row.project_id) setCurrentProject(row.project_id, row.project_title ?? row.project_id);
              navigate('/workstation');
            }}
          >
            Writing Studio
          </button>
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              navigate(`/new-run?run_id=${encodeURIComponent(row.checkpoint_id)}&resume=1`);
            }}
          >
            Open Workflow
          </button>
        </div>
      ),
    },
  ];

  if (!currentProjectId) {
    return (
      <div className="card">
        <div className="card-body">
          <h2>Select a project to open Project Overview.</h2>
          <button className="btn btn-primary" onClick={() => navigate('/projects')}>Go to Project Selection</button>
        </div>
      </div>
    );
  }

  if (runsQuery.isLoading || artifactsQuery.isLoading) {
    return <LoadingSpinner message="Loading project overview…" />;
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Project Overview</h1>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId} — Overview of this project's workflows and documents</p>
        </div>
      </div>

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
          <div className="flex gap-3">
            <button className="btn btn-primary" onClick={() => navigate('/workstation')}>🖊️ Open Writing Studio</button>
            <button className="btn btn-secondary" onClick={() => navigate('/planning')}>📋 Planning Board</button>
            <button className="btn btn-secondary" onClick={() => navigate('/runs')}>🧭 Workflow History</button>
            <button className="btn btn-secondary" onClick={() => navigate('/artifacts')}>📁 Open Documents</button>
          </div>
        </Card>
      </div>
    </div>
  );
}
