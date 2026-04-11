import { useMemo, useState, useCallback } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link, useNavigate } from 'react-router-dom';
import { getRuns } from '../api/client';
import { DataTable } from '../components/shared/DataTable';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import ModeIndicator from '../components/shared/ModeIndicator';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import type { RunSummary } from '../types/api';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import { formatWorkflowStatus } from '../utils/displayLabels';

function statusVariant(status?: string) {
  switch (status) {
    case 'completed': return 'success' as const;
    case 'running': return 'info' as const;
    case 'failed': return 'error' as const;
    case 'pending': return 'warning' as const;
    default: return 'neutral' as const;
  }
}

function formatRunDate(iso?: string) {
  if (!iso) return '—';
  const date = new Date(iso);
  return date.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
}

function formatRelativeTime(iso?: string) {
  if (!iso) return '';
  const date = new Date(iso).getTime();
  const diffSeconds = Math.round((Date.now() - date) / 1000);
  const absSeconds = Math.abs(diffSeconds);

  const units = [
    { label: 'day', seconds: 86_400 },
    { label: 'hour', seconds: 3_600 },
    { label: 'minute', seconds: 60 },
  ];

  for (const unit of units) {
    if (absSeconds >= unit.seconds) {
      const value = Math.round(diffSeconds / unit.seconds);
      return new Intl.RelativeTimeFormat(undefined, { numeric: 'auto' }).format(-value, unit.label as Intl.RelativeTimeFormatUnit);
    }
  }

  return 'just now';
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

  const handleClear = useCallback(() => {
    setSearch('');
    setStatusFilter('');
  }, []);

  const runs = useMemo(() => {
    return (data?.runs ?? []).filter((r) => {
      if (!search) return true;
      const q = search.toLowerCase();
      return (
        r.checkpoint_id.toLowerCase().includes(q) ||
        r.project_id?.toLowerCase().includes(q) ||
        r.project_title?.toLowerCase().includes(q) ||
        r.status?.toLowerCase().includes(q)
      );
    });
  }, [data?.runs, search]);

  const statusCounts = useMemo(() => {
    return runs.reduce<Record<string, number>>((acc, run) => {
      const key = run.status ?? 'unknown';
      acc[key] = (acc[key] ?? 0) + 1;
      return acc;
    }, {});
  }, [runs]);

  const columns = [
    {
      key: 'workflow',
      label: 'Workflow',
      render: (row: RunSummary) => (
        <div className="runs-history-workflow-cell">
          <span className="runs-history-workflow-id">{row.checkpoint_id}</span>
          <span className="runs-history-workflow-time">{formatRelativeTime(row.created_at)}</span>
        </div>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      render: (row: RunSummary) => (
        <Badge label={formatWorkflowStatus(row.status ?? 'unknown')} variant={statusVariant(row.status)} />
      ),
    },
    {
      key: 'project_id',
      label: 'Project',
      render: (row: RunSummary) => (
        <div className="runs-history-project-cell">
          <span className="runs-history-project-title">{row.project_title ?? row.project_id ?? '—'}</span>
          {row.project_title && row.project_id && (
            <span className="runs-history-project-id">{row.project_id}</span>
          )}
        </div>
      ),
    },
    {
      key: 'created_at',
      label: 'Started',
      render: (row: RunSummary) => (
        <span className="runs-history-date">{formatRunDate(row.created_at)}</span>
      ),
    },
    {
      key: '_actions',
      label: 'Actions',
      render: (row: RunSummary) => (
        <div className="runs-history-actions">
          {(() => {
            const targetProjectId = row.project_id ?? null;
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
                    navigate(buildProjectPath('/new-run', targetProjectId, {
                      run_id: row.checkpoint_id,
                      resume: 1,
                    }));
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
      <EmptyState
        variant="error"
        title="Couldn’t load workflow history"
        message="Workflow History is unavailable right now."
        detail="Retry to restore workflow status, timing, and handoff links."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  return (
    <div className="runs-history-page">
      {/* Secondary-view notice: Workflow History is summarized on Project Overview */}
      <div
        className="card"
        style={{
          marginBottom: 'var(--space-4)',
          padding: 'var(--space-3) var(--space-4)',
          background: 'var(--color-surface-raised, #f9fafb)',
          borderLeft: '3px solid var(--color-primary, #3b82f6)',
        }}
        data-testid="runs-page-secondary-notice"
      >
        <p className="text-sm" style={{ margin: 0 }}>
          <strong>Workflow history is summarized on Project Overview.</strong>{' '}
          This page is a detail view for workflows —{' '}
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
      <div className="page-header runs-history-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Workflow History</h1>
            <ModeIndicator compact />
          </div>
          <p className="page-subtitle">
            {currentProjectTitle
              ? `${currentProjectTitle} — Review past and current workflows`
              : 'Workflow History — Review past and current workflows'}
          </p>
        </div>
        <div className="runs-history-meta">
          <span>{runs.length} workflow{runs.length === 1 ? '' : 's'}</span>
        </div>
      </div>

      <section className="runs-history-toolbar" aria-label="Workflow history filters">
        <label className="runs-history-search">
          <span className="runs-history-control-label">Search</span>
          <input
            type="text"
            className="input"
            placeholder="Search by workflow, project, or status"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </label>

        <label className="runs-history-filter">
          <span className="runs-history-control-label">Status</span>
          <select
            className="select"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="">All statuses</option>
            <option value="completed">Completed</option>
            <option value="running">Running</option>
            <option value="failed">Failed</option>
            <option value="pending">Pending</option>
          </select>
        </label>

        <button
          className="btn btn-ghost btn-sm runs-history-clear"
          onClick={handleClear}
          disabled={!search && !statusFilter}
        >
          Clear filters
        </button>
      </section>

      <section className="runs-history-status-strip" aria-label="Workflow status summary">
        <span className="runs-history-status-item">Completed: <strong>{statusCounts.completed ?? 0}</strong></span>
        <span className="runs-history-status-item">Running: <strong>{statusCounts.running ?? 0}</strong></span>
        <span className="runs-history-status-item">Failed: <strong>{statusCounts.failed ?? 0}</strong></span>
        <span className="runs-history-status-item">Pending: <strong>{statusCounts.pending ?? 0}</strong></span>
      </section>

      <div className="card runs-history-table-card">
        <DataTable<RunSummary>
          columns={columns}
          data={runs}
          onRowClick={(row) => {
            if (row.project_id) {
              setCurrentProject(row.project_id, row.project_title ?? row.project_id);
            }
            navigate(buildProjectPath('/new-run', row.project_id ?? null, {
              run_id: row.checkpoint_id,
              resume: 1,
            }));
          }}
          emptyMessage="Try a different search term or adjust the status filter to find matching workflows."
        />
      </div>
    </div>
  );
}
