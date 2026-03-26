import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { getDashboard, getRuns } from '../api/client';
import { Card } from '../components/shared/Card';
import { DataTable } from '../components/shared/DataTable';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import type { RunSummary } from '../types/api';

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

  const dashboardQuery = useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboard,
  });

  const runsQuery = useQuery({
    queryKey: ['runs'],
    queryFn: () => getRuns(),
  });

  if (dashboardQuery.isLoading) {
    return <LoadingSpinner message="Loading dashboard…" />;
  }

  if (dashboardQuery.isError) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Failed to load dashboard data.</p>
        <button className="btn btn-secondary" onClick={() => dashboardQuery.refetch()}>
          Retry
        </button>
      </div>
    );
  }

  const data = dashboardQuery.data;
  const recentRuns = runsQuery.data?.runs?.slice(0, 10) ?? data?.recent_runs?.slice(0, 10) ?? [];

  const runsColumns = [
    {
      key: 'checkpoint_id',
      label: 'Checkpoint',
      render: (row: RunSummary) => (
        <span className="text-mono text-sm truncate">{row.checkpoint_id}</span>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      render: (row: RunSummary) => (
        <Badge label={row.status ?? 'unknown'} variant={statusVariant(row.status)} />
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
  ];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Dashboard</h1>
          <p className="page-subtitle">Overview of your novel project</p>
        </div>
      </div>

      {/* Golden Path CTA */}
      <div className="gp-dashboard-cta" onClick={() => navigate('/new-run')}>
        <div className="gp-dashboard-cta-content">
          <h2 className="gp-dashboard-cta-title">✨ Ready to write a novel?</h2>
          <p className="gp-dashboard-cta-text">
            Start a new run and let NovelWriter generate concepts, build a spec,
            write chapters, and package your novel — all in one guided flow.
          </p>
          <button className="btn btn-primary">Start a New Run →</button>
        </div>
      </div>

      {/* Stats grid */}
      <div className="grid-stats">
        <div className="card stat-card">
          <div className="stat-card-label">Continuity Warnings</div>
          <div className="stat-card-value">{data?.continuity_warnings ?? 0}</div>
          <div className="stat-card-meta">Active issues to resolve</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Repair Queue</div>
          <div className="stat-card-value">{data?.repair_queue ?? 0}</div>
          <div className="stat-card-meta">Items pending repair</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Recent Artifacts</div>
          <div className="stat-card-value">{data?.recent_artifacts ?? 0}</div>
          <div className="stat-card-meta">Generated this session</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Benchmark Runs</div>
          <div className="stat-card-value">{data?.benchmark_summary?.runs ?? 0}</div>
          <div className="stat-card-meta">
            Latest: {data?.benchmark_summary?.latest ?? 'none'}
          </div>
        </div>
      </div>

      {/* Recent runs table */}
      <Card title="Recent Runs" subtitle="Latest pipeline executions">
        <DataTable<RunSummary>
          columns={runsColumns}
          data={recentRuns}
          onRowClick={(row) =>
            navigate(`/runs/${encodeURIComponent(row.checkpoint_id)}`)
          }
          emptyMessage="No runs yet"
        />
      </Card>

      {/* Quick actions */}
      <div className="mt-6">
        <Card title="Quick Actions">
          <div className="flex gap-3">
            <button className="btn btn-primary" onClick={() => navigate('/runs')}>
              🚀 View All Runs
            </button>
            <button className="btn btn-secondary" onClick={() => navigate('/artifacts')}>
              📦 Browse Artifacts
            </button>
            <button className="btn btn-secondary" onClick={() => navigate('/settings')}>
              ⚙️ Settings
            </button>
          </div>
        </Card>
      </div>
    </div>
  );
}
