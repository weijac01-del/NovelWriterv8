import { useState, useCallback } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { getRuns } from '../api/client';
import { DataTable } from '../components/shared/DataTable';
import { FilterBar } from '../components/shared/FilterBar';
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

export function RunsPage() {
  const navigate = useNavigate();
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['runs', statusFilter],
    queryFn: () => getRuns(statusFilter ? { status: statusFilter } : undefined),
  });

  const handleFilterChange = useCallback((_label: string, value: string) => {
    setStatusFilter(value);
  }, []);

  const handleClear = useCallback(() => {
    setSearch('');
    setStatusFilter('');
  }, []);

  const runs = (data?.runs ?? []).filter((r) => {
    if (!search) return true;
    const q = search.toLowerCase();
    return (
      r.checkpoint_id.toLowerCase().includes(q) ||
      r.project_id?.toLowerCase().includes(q) ||
      r.status?.toLowerCase().includes(q)
    );
  });

  const columns = [
    {
      key: 'checkpoint_id',
      label: 'Checkpoint ID',
      render: (row: RunSummary) => (
        <span className="text-mono text-sm">{row.checkpoint_id}</span>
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
      key: 'project_id',
      label: 'Project',
      render: (row: RunSummary) => (
        <span className="text-sm">{row.project_id ?? '—'}</span>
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
      key: 'cost_total',
      label: 'Cost',
      render: (row: RunSummary) => (
        <span className="text-sm">
          {row.cost_total != null ? `$${row.cost_total.toFixed(4)}` : '—'}
        </span>
      ),
    },
    {
      key: '_actions',
      label: 'Actions',
      render: (row: RunSummary) => (
        <button
          className="btn btn-ghost btn-sm"
          onClick={(e) => {
            e.stopPropagation();
            navigate(`/runs/${encodeURIComponent(row.checkpoint_id)}`);
          }}
        >
          Continue
        </button>
      ),
    },
  ];

  if (isLoading) return <LoadingSpinner message="Loading runs…" />;

  if (isError) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Failed to load runs.</p>
        <button className="btn btn-secondary" onClick={() => refetch()}>Retry</button>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Pipeline Runs</h1>
          <p className="page-subtitle">{runs.length} run{runs.length !== 1 ? 's' : ''}</p>
        </div>
      </div>

      <div className="mb-4">
        <FilterBar
          filters={[
            {
              label: 'Status',
              value: statusFilter,
              options: [
                { label: 'Completed', value: 'completed' },
                { label: 'Running', value: 'running' },
                { label: 'Failed', value: 'failed' },
                { label: 'Pending', value: 'pending' },
              ],
            },
          ]}
          searchValue={search}
          onSearchChange={setSearch}
          onFilterChange={handleFilterChange}
          onClear={handleClear}
        />
      </div>

      <div className="card">
        <DataTable<RunSummary>
          columns={columns}
          data={runs}
          onRowClick={(row) =>
            navigate(`/runs/${encodeURIComponent(row.checkpoint_id)}`)
          }
          emptyMessage="No runs found"
        />
      </div>
    </div>
  );
}
