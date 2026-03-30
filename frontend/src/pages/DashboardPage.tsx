import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { getArtifacts, getPlanningBoards, getRuns } from '../api/client';
import { Card } from '../components/shared/Card';
import { DataTable } from '../components/shared/DataTable';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import type { RunSummary } from '../types/api';
import { useAppStore } from '../store/appStore';
import { useProjectPageContext } from '../hooks/useProjectPageContext';
import { buildProjectRoute } from '../utils/projectRoutes';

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
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const { projectId: currentProjectId, projectTitle: currentProjectTitle, projectQuery } = useProjectPageContext();

  const runsQuery = useQuery({
    queryKey: ['dashboard-runs', currentProjectId],
    queryFn: () => getRuns({ project_id: currentProjectId! }),
    enabled: !!currentProjectId,
  });

  const artifactsQuery = useQuery({
    queryKey: ['dashboard-artifacts', currentProjectId],
    queryFn: () => getArtifacts({ project_id: currentProjectId! }),
    enabled: !!currentProjectId,
  });

  const planningBoardsQuery = useQuery({
    queryKey: ['dashboard-planning-boards', currentProjectId],
    queryFn: () => getPlanningBoards({ project_id: currentProjectId! }),
    enabled: !!currentProjectId,
  });

  const recentRuns = runsQuery.data?.runs?.slice(0, 10) ?? [];
  const artifacts = artifactsQuery.data?.artifacts ?? [];
  const planningBoards = planningBoardsQuery.data?.planning_boards ?? [];
  const hasExistingWork = recentRuns.length > 0 || artifacts.length > 0 || planningBoards.length > 0;
  const latestWorkflowDate = recentRuns[0]?.created_at ?? projectQuery.data?.updated_at ?? null;

  const workflowCount = runsQuery.data?.runs.length ?? 0;
  const completedCount = runsQuery.data?.runs.filter((run) => run.status === 'completed').length ?? 0;
  const failedCount = runsQuery.data?.runs.filter((run) => run.status === 'failed').length ?? 0;
  const lockedDocuments = artifacts.filter((artifact) => artifact.lock_status === 'locked').length;

  const openWritingStudio = () => {
    if (currentProjectId) {
      navigate(buildProjectRoute('/workstation', currentProjectId));
      return;
    }
    navigate('/projects');
  };

  const openPlanningBoard = () => {
    if (currentProjectId) {
      navigate(buildProjectRoute('/planning', currentProjectId));
      return;
    }
    navigate('/projects');
  };

  const runsColumns = useMemo(() => [
    {
      key: 'checkpoint_id',
      label: 'Workflow ID',
      render: (row: RunSummary) => (
        <span className="text-mono text-sm truncate">{row.checkpoint_id}</span>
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
                  ? buildProjectRoute('/workstation', row.project_id)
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
  ], [navigate, setCurrentProject]);

  if (runsQuery.isLoading || artifactsQuery.isLoading || planningBoardsQuery.isLoading || projectQuery.isLoading) {
    return <LoadingSpinner message="Loading project overview…" />;
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Project Overview</h1>
          <p className="page-subtitle">
            {currentProjectTitle} — the current project’s workflows, documents, and planning status
          </p>
        </div>
      </div>

      {hasExistingWork && (
        <div className="grid-stats" style={{ marginBottom: '1.5rem' }}>
          <div
            className={`card stat-card ${lastSurface === 'workflow' ? 'stat-card--highlighted' : ''}`}
            style={{ cursor: 'pointer' }}
            onClick={() => navigate('/new-run')}
          >
            <div className="stat-card-label">✨ Guided Workflow</div>
            <div className="stat-card-meta">Continue the guided workflow from this project’s latest checkpoint</div>
          </div>
          <div
            className={`card stat-card ${lastSurface === 'writing-studio' || lastSurface === 'planning-board' ? 'stat-card--highlighted' : ''}`}
            style={{ cursor: 'pointer' }}
            onClick={openWritingStudio}
          >
            <div className="stat-card-label">🖊️ Writing Studio</div>
            <div className="stat-card-meta">Open this project’s governed document workspace</div>
          </div>
          <div
            className={`card stat-card ${lastSurface === 'planning-board' ? 'stat-card--highlighted' : ''}`}
            style={{ cursor: 'pointer' }}
            onClick={openPlanningBoard}
          >
            <div className="stat-card-label">📋 Planning Board</div>
            <div className="stat-card-meta">Work on the current project’s chapter structure and board state</div>
          </div>
        </div>
      )}

      {!hasExistingWork && (
        <div className="gp-dashboard-cta" onClick={() => navigate('/new-run')}>
          <div className="gp-dashboard-cta-content">
            <h2 className="gp-dashboard-cta-title">✨ Ready to start work in {currentProjectTitle}?</h2>
            <p className="gp-dashboard-cta-text">
              Start a guided workflow to create a new workflow history entry, planning board, and governed document set for this project.
            </p>
            <button className="btn btn-primary">Start a New Project →</button>
          </div>
        </div>
      )}

      <div className="grid-stats">
        <div className="card stat-card">
          <div className="stat-card-label">Workflow History</div>
          <div className="stat-card-value">{workflowCount}</div>
          <div className="stat-card-meta">{completedCount} completed • {failedCount} failed</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Documents</div>
          <div className="stat-card-value">{artifacts.length}</div>
          <div className="stat-card-meta">{lockedDocuments} locked governing documents</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Planning Boards</div>
          <div className="stat-card-value">{planningBoards.length}</div>
          <div className="stat-card-meta">
            {planningBoards[0]?.chapter_count ?? 0} chapters in the latest board
          </div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Project Status</div>
          <div className="stat-card-value">{projectQuery.data?.status ?? '—'}</div>
          <div className="stat-card-meta">
            {latestWorkflowDate ? `Updated ${new Date(latestWorkflowDate).toLocaleDateString()}` : 'No workflow activity yet'}
          </div>
        </div>
      </div>

      <Card title="Recent Workflows" subtitle="Resume or review this project’s workflow history">
        <DataTable<RunSummary>
          columns={runsColumns}
          data={recentRuns}
          emptyMessage="No workflows found for this project — start a new workflow above"
        />
      </Card>

      <div className="mt-6">
        <Card title="Quick Actions">
          <div className="flex gap-3">
            <button className="btn btn-primary" onClick={openWritingStudio}>
              🖊️ Open Writing Studio
            </button>
            <button className="btn btn-secondary" onClick={openPlanningBoard}>
              📋 Planning Board
            </button>
            <button className="btn btn-secondary" onClick={() => navigate(buildProjectRoute('/runs', currentProjectId!))}>
              🧭 Workflow History
            </button>
            <button className="btn btn-secondary" onClick={() => navigate(buildProjectRoute('/artifacts', currentProjectId!))}>
              📁 Documents
            </button>
          </div>
        </Card>
      </div>

      {(runsQuery.isError || artifactsQuery.isError || planningBoardsQuery.isError || projectQuery.isError) && (
        <p className="text-sm text-muted mt-4">
          Could not load some project overview data.{' '}
          <button className="btn btn-ghost btn-sm" onClick={() => {
            runsQuery.refetch();
            artifactsQuery.refetch();
            planningBoardsQuery.refetch();
            projectQuery.refetch();
          }}
          >
            Retry
          </button>
        </p>
      )}
    </div>
  );
}
