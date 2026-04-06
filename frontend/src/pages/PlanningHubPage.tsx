import { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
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
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
    setCurrentProject,
  } = useResolvedProject();

  const [showAllBoards, setShowAllBoards] = useState(false);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['planning-boards', currentProjectId],
    queryFn: () => getPlanningBoards(currentProjectId),
    enabled: hasProject,
  });

  const boards = data?.planning_boards ?? [];

  // Deterministic primary board: most recently updated.
  // PlanningBoardIndexEntry has `updated_at` (ISO timestamp).
  const primaryBoard = useMemo(() => {
    if (boards.length === 0) return null;
    return boards.reduce((best, b) =>
      (b.updated_at > best.updated_at) ? b : best,
    );
  }, [boards]);

  if (resolution === 'resolving' || isLoading) {
    return <LoadingSpinner message={`Loading planning boards\u2026`} />;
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
        title={`Couldn\u2019t load planning boards`}
        message="Planning Board is temporarily unavailable for this project."
        detail="Retry to load active planning boards and continue structural planning."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  return (
    <div className="planning-hub-page">
      <div className="page-header planning-hub-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Planning Board</h1>
            <ModeIndicator compact />
          </div>
          <p className="page-subtitle">
            {`${currentProjectTitle ?? currentProjectId} \u2014 Structural planning: chapter order, outline shaping, and corkboard views`}
          </p>
        </div>
      </div>

      {boards.length === 0 ? (
        <div className="card planning-empty-state-card">
          <div className="card-body">
            <h3>Start planning your novel</h3>
            <p className="text-sm text-muted" style={{ marginBottom: 8 }}>
              Planning Board is the dedicated structural-planning surface. Use it for chapter order,
              outline shaping, and board-level planning.
            </p>
            <p className="text-sm text-muted">
              Start a guided workflow to generate your first planning board, then come back to
              sequence chapters and refine your story structure.
            </p>
            <ModeAwareGuidance />
            <div className="flex gap-2" style={{ marginTop: 12 }}>
              <Link className="btn btn-primary" to={buildProjectPath('/new-run', currentProjectId)}>Start a Guided Workflow</Link>
            </div>
          </div>
        </div>
      ) : (
        <>
          {/* Primary board — open directly */}
          <div className="card mb-4">
            <div className="card-header">
              <h3 className="card-title">Active Planning Board</h3>
              {boards.length > 1 && (
                <span className="text-xs text-muted">{boards.length} boards available</span>
              )}
            </div>
            <div className="card-body">
              <p className="text-sm text-muted" style={{ marginBottom: 12 }}>
                Open your planning board to sequence chapters, rearrange story beats, and work in binder, outliner, or corkboard view.
              </p>
              <div className="flex gap-2 flex-wrap">
                <Link
                  className="btn btn-primary"
                  to={buildProjectPath(`/runs/${encodeURIComponent(primaryBoard!.run_id)}/planning`, currentProjectId)}
                >
                  Open Planning Board
                </Link>
                <Link
                  className="btn btn-secondary"
                  to={buildProjectPath('/workstation', currentProjectId)}
                >
                  Back to Writing Studio
                </Link>
              </div>
            </div>
          </div>

          {/* Board list — secondary, collapsible when multiple */}
          {boards.length > 1 && (
            <div className="card mb-4">
              <div
                className="card-header"
                style={{ cursor: 'pointer' }}
                role="button"
                tabIndex={0}
                onClick={() => setShowAllBoards((v) => !v)}
                onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setShowAllBoards((v) => !v); } }}
              >
                <h3 className="card-title">All Boards ({boards.length})</h3>
                <span style={{ transform: showAllBoards ? 'rotate(180deg)' : 'rotate(0)', transition: 'transform 0.15s' }}>{'\u25BE'}</span>
              </div>
              {showAllBoards && (
                <div className="card-body planning-hub-board-list-body">
                  {boards.map((board) => (
                    <PlanningHubBoardRow key={board.artifact_id} board={board} setCurrentProject={setCurrentProject} />
                  ))}
                </div>
              )}
            </div>
          )}

          <ModeAwareGuidance />
        </>
      )}
    </div>
  );
}
