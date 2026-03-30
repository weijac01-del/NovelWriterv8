import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getPlanningBoards } from '../api/client';

export function PlanningHubPage() {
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

  const boards = data?.planning_boards ?? [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Planning Board</h1>
          <p className="page-subtitle">
            Focused structural planning reached from Workflow and Writing Studio — binder, outliner, and corkboard views
          </p>
        </div>
        <div className="page-actions">
          <Link className="btn btn-secondary" to="/workstation">Open Writing Studio</Link>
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
              No planning boards yet. Start a guided workflow or create a new project to generate your first planning board.
            </p>
            <div className="flex gap-2" style={{ marginTop: 12 }}>
              <Link className="btn btn-primary" to="/new-run">Start a New Project</Link>
              <Link className="btn btn-secondary" to="/workstation">Open Writing Studio</Link>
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
                    <Link
                      className="btn btn-ghost"
                      style={{ marginLeft: 8 }}
                      to={`/workstation?project_id=${encodeURIComponent(board.project_id)}&tab=planning`}
                    >
                      Writing Studio
                    </Link>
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
