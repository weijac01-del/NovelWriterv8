import { Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getPlanningBoards } from '../api/client';
import { useAppStore } from '../store/appStore';

export function PlanningHubPage() {
  const navigate = useNavigate();
  const currentProjectId = useAppStore((s) => s.currentProjectId);
  const currentProjectTitle = useAppStore((s) => s.currentProjectTitle);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['planning-boards'],
    queryFn: getPlanningBoards,
  });

  if (isLoading) {
    return <div>Loading planning boards…</div>;
  }

  if (isError) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Unable to load planning boards.</p>
        <button className="btn btn-secondary" onClick={() => refetch()}>Retry</button>
      </div>
    );
  }

  const allBoards = data?.planning_boards ?? [];
  // Filter to current project if selected
  const boards = currentProjectId
    ? allBoards.filter((b) => b.project_id === currentProjectId)
    : allBoards;

  const openWritingStudio = () => {
    if (currentProjectId) {
      navigate(`/workstation?project_id=${encodeURIComponent(currentProjectId)}`);
    } else {
      navigate('/projects');
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Planning Board</h1>
          <p className="page-subtitle">
            {currentProjectTitle
              ? `${currentProjectTitle} — Focused structural planning with binder, outliner, and corkboard views`
              : 'Focused structural planning reached from Workflow and Writing Studio — binder, outliner, and corkboard views'}
          </p>
        </div>
        <div className="page-actions">
          <button className="btn btn-secondary" onClick={openWritingStudio}>Open Writing Studio</button>
        </div>
      </div>

      <div className="card" style={{ marginBottom: 16 }}>
        <div className="card-body">
          <p className="text-sm text-muted">
            Planning Board is the dedicated structural-planning surface. Use it for chapter order, outline shaping,
            and board-level planning, then return to Writing Studio for document governance, revision, and export work.
          </p>
        </div>
      </div>

      {boards.length === 0 ? (
        <div className="card">
          <div className="card-body">
            <p className="text-sm text-muted">
              {currentProjectId
                ? 'No planning boards for this project yet. Start a guided workflow or create a new project to generate your first planning board.'
                : 'No planning boards yet. Start a guided workflow or create a new project to generate your first planning board.'}
            </p>
            <div className="flex gap-2" style={{ marginTop: 12 }}>
              <Link className="btn btn-primary" to="/new-run">Start a New Project</Link>
              <button className="btn btn-secondary" onClick={openWritingStudio}>Open Writing Studio</button>
            </div>
          </div>
        </div>
      ) : (
        <div className="card">
          <div className="card-body">
            {boards.map((board) => (
              <div className="binder-row" key={board.artifact_id}>
                <div>
                  <strong>{board.branch_label || 'Planning Board'}</strong>
                  <div className="text-sm text-muted">
                    {board.chapter_count} {board.chapter_count === 1 ? 'chapter' : 'chapters'}
                  </div>
                </div>
                <div className="mt-2">
                  <Link className="btn btn-secondary" to={`/runs/${encodeURIComponent(board.run_id)}/planning`}>
                    Open Planning Board
                  </Link>
                  {board.project_id && (
                    <button
                      className="btn btn-ghost"
                      style={{ marginLeft: 8 }}
                      onClick={() => {
                        if (board.project_id) {
                          setCurrentProject(board.project_id);
                        }
                        navigate(`/workstation?project_id=${encodeURIComponent(board.project_id)}&tab=planning`);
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
