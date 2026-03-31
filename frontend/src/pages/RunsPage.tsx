import { useState, useCallback } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { getRuns } from '../api/client';
import { DataTable } from '../components/shared/DataTable';
import { FilterBar } from '../components/shared/FilterBar';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import type { RunSummary } from '../types/api';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';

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
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
    setCurrentProject,
  } = useResolvedProject();
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['runs', statusFilter, currentProjectId],
    queryFn: () => {
      const params: { status?: string; project_id?: string } = {};
      if (statusFilter) params.status = statusFilter;
      if (currentProjectId) params.project_id = currentProjectId;
      return getRuns(Object.keys(params).length > 0 ? params : undefined);
    },
    enabled: hasProject,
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
        r.project_title?.toLowerCase().includes(q) ||
        r.status?.toLowerCase().includes(q)
      );
  });

  const columns = [
    {
      key: 'checkpoint_id',
      label: 'Workflow ID',
      render: (row: RunSummary) => (
        <span className="text-mono text-sm">{row.checkpoint_id}</span>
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
      key: 'project_id',
      label: 'Project',
      render: (row: RunSummary) => (
        <span className="text-sm">{row.project_title ?? row.project_id ?? '—'}</span>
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
          {(() => {
            const targetProjectId = row.project_id ?? currentProjectId;
            return (
              <>
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              if (row.project_id) {
                setCurrentProject(row.project_id, row.project_title ?? row.project_id);
              }
              navigate(
                targetProjectId
                  ? buildProjectPath('/workstation', targetProjectId)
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

  if (resolution === 'resolving') return <LoadingSpinner message="Resolving project context…" />;

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Workflow History"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (isLoading) return <LoadingSpinner message="Loading workflow history…" />;

  if (isError) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Failed to load workflow history.</p>
        <button className="btn btn-secondary" onClick={() => refetch()}>Retry</button>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Workflow History</h1>
          <p className="page-subtitle">
            {currentProjectTitle
              ? `${currentProjectTitle} — Review past and current writing sessions`
              : 'Workflow History — Review past and current writing sessions'}
          </p>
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
          onRowClick={(row) => {
            if (row.project_id) {
              setCurrentProject(row.project_id, row.project_title ?? row.project_id);
            }
            const targetProjectId = row.project_id ?? currentProjectId;
            navigate(
              targetProjectId
                ? buildProjectPath('/new-run', targetProjectId, {
                  run_id: row.checkpoint_id,
                  resume: 1,
                })
                : '/projects',
            );
          }}
          emptyMessage="No workflows found"
        />
      </div>
    </div>
  );
}
