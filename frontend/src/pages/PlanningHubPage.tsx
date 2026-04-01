import { Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getPlanningBoards } from '../api/client';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import ModeIndicator from '../components/shared/ModeIndicator';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';

export function PlanningHubPage() {
  const navigate = useNavigate();
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
    setCurrentProject,
  } = useResolvedProject();

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['planning-boards', currentProjectId],
    queryFn: () => getPlanningBoards(currentProjectId),
    enabled: hasProject,
  });

  if (resolution === 'resolving' || isLoading) {
    return <LoadingSpinner message="Loading planning boards…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Planning Board"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (isError) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load planning boards"
        message="Planning Board is temporarily unavailable for this project."
        detail="Retry to load active planning boards and continue structural planning."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  const boards = data?.planning_boards ?? [];

  const openWritingStudio = () => {
    if (currentProjectId) {
      navigate(buildProjectPath('/workstation', currentProjectId));
    } else {
      navigate('/projects');
    }
  };

  return (
    <div className="planning-hub-page">
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Planning Board</h1>
            <ModeIndicator compact />
          </div>
          <p className="page-subtitle">
            {`${currentProjectTitle ?? currentProjectId} — Focused structural planning with binder, outliner, and corkboard views`}
          </p>
        </div>
        <div className="page-actions">
          <button className="btn btn-secondary" onClick={openWritingStudio}>Open Writing Studio</button>
        </div>
      </div>

      <div className="card planning-hub-intro">
        <div className="card-body">
          <p className="text-sm text-muted">
            Planning Board is the dedicated structural-planning surface. Use it for chapter order, outline shaping,
            and board-level planning, then return to Writing Studio for document governance, revision, and export work.
          </p>
          <div className="planning-hub-stats">
            <div><span>{boards.length}</span> active board{boards.length === 1 ? '' : 's'}</div>
          </div>
          <div style={{ marginTop: 10 }}>
            <ModeAwareGuidance />
          </div>
        </div>
      </div>

      {boards.length === 0 ? (
        <div className="card">
          <div className="card-body">
            <p className="text-sm text-muted">
              No planning boards for this project yet. Start a guided workflow or create a new project to generate your first planning board.
            </p>
            <div className="flex gap-2" style={{ marginTop: 12 }}>
              <Link className="btn btn-primary" to={buildProjectPath('/new-run', currentProjectId)}>Start a Guided Workflow</Link>
              <button className="btn btn-secondary" onClick={openWritingStudio}>Open Writing Studio</button>
            </div>
          </div>
        </div>
      ) : (
        <div className="card">
          <div className="card-body">
            {boards.map((board) => (
              <div className="binder-row planning-hub-row" key={board.artifact_id}>
                <div className="planning-hub-row-main">
                  <strong>{board.branch_label || 'Planning Board'}</strong>
                  <div className="text-sm text-muted planning-hub-row-meta">
                    {board.chapter_count} {board.chapter_count === 1 ? 'chapter' : 'chapters'}
                  </div>
                </div>
                <div className="planning-hub-actions">
                  <Link className="btn btn-secondary" to={buildProjectPath(`/runs/${encodeURIComponent(board.run_id)}/planning`, board.project_id)}>
                    Open Planning Board
                  </Link>
                  {board.project_id && (
                    <button
                      className="btn btn-ghost"
                      onClick={() => {
                        if (board.project_id) {
                          setCurrentProject(board.project_id);
                        }
                        navigate(buildProjectPath('/workstation', board.project_id, { tab: 'planning' }));
                      }}
                    >
                      Writing Studio
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
