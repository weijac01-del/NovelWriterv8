import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getPlanningBoards } from '../api/client';

export function PlanningHubPage() {
  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['planning-boards'],
    queryFn: getPlanningBoards,
  });

  if (isLoading) {
    return <div>Loading planning workspaces…</div>;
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
          <h1 className="page-title">Planning Workspaces</h1>
          <p className="text-sm text-muted">Canonical binder/outliner/corkboard boards backed by artifact state.</p>
        </div>
      </div>

      {boards.length === 0 ? (
        <div className="card">
          <div className="card-body">
            <p className="text-sm text-muted">No planning board artifacts yet. Complete a Golden Path run through planning first.</p>
          </div>
        </div>
      ) : (
        <div className="card">
          <div className="card-body">
            {boards.map((board) => (
              <div className="binder-row" key={board.artifact_id}>
                <div>
                  <strong>{board.artifact_id}</strong>
                  <div className="text-sm text-muted">
                    Spec: {board.spec_id} · Variant: {board.variant_key} ({board.branch_label}) · Chapters: {board.chapter_count}
                  </div>
                </div>
                <div className="mt-2">
                  <Link className="btn btn-secondary" to={`/runs/${encodeURIComponent(board.run_id)}/planning`}>
                    Open Workspace
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
