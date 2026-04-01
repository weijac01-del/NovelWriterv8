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
import { PlanningHubBoardRow } from '../components/planning/PlanningHubBoardRow';
import '../styles/planning-board.css';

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
      <div className="page-header planning-hub-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Planning Board</h1>
            <ModeIndicator compact />
          </div>
          <p className="page-subtitle">
            {`${currentProjectTitle ?? currentProjectId} — Focused structural planning with binder, outliner, and corkboard views`}
          </p>
        </div>
        <div className="page-actions planning-hub-actions-top">
          <button className="btn btn-secondary" onClick={openWritingStudio}>Open Writing Studio</button>
        </div>
      </div>

      <section className="card planning-hub-intro">
        <div className="card-body planning-hub-intro-body">
          <p className="text-sm text-muted">
            Planning Board is the dedicated structural-planning surface. Use it for chapter order, outline shaping,
            and board-level planning, then return to Writing Studio for document governance, revision, and export work.
          </p>
          <div className="planning-hub-stats-grid">
            <div className="planning-hub-stat-box"><span>{boards.length}</span> Active boards</div>
            <div className="planning-hub-stat-box">Project scope: <strong>{currentProjectTitle ?? 'Untitled project'}</strong></div>
          </div>
          <ModeAwareGuidance />
        </div>
      </section>

      {boards.length === 0 ? (
        <div className="card planning-empty-state-card">
          <div className="card-body">
            <h3>No planning boards yet</h3>
            <p className="text-sm text-muted">
              Start a guided workflow to generate your first board, then come back to sequence chapters and refine structure.
            </p>
            <div className="flex gap-2" style={{ marginTop: 12 }}>
              <Link className="btn btn-primary" to={buildProjectPath('/new-run', currentProjectId)}>Start a Guided Workflow</Link>
              <button className="btn btn-secondary" onClick={openWritingStudio}>Open Writing Studio</button>
            </div>
          </div>
        </div>
      ) : (
        <section className="card planning-hub-board-list">
          <div className="card-header">
            <h3 className="card-title">Project Boards</h3>
          </div>
          <div className="card-body planning-hub-board-list-body">
            {boards.map((board) => (
              <PlanningHubBoardRow key={board.artifact_id} board={board} setCurrentProject={setCurrentProject} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
