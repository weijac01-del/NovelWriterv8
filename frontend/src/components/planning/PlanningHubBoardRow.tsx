import { Link } from 'react-router-dom';
import type { PlanningBoardIndexEntry } from '../../types/api';
import { buildProjectPath } from '../../utils/projectRoutes';

interface PlanningHubBoardRowProps {
  board: PlanningBoardIndexEntry;
}

export function PlanningHubBoardRow({ board }: PlanningHubBoardRowProps) {
  return (
    <article className="planning-hub-board-row">
      <div className="planning-hub-board-row-main">
        <div className="planning-hub-board-title-wrap">
          <h3>{board.branch_label || 'Planning Studio'}</h3>
          <span className="planning-hub-board-run">Workflow {board.run_id.slice(0, 8)}</span>
        </div>
        <p className="planning-hub-board-summary">{board.summary || 'Structured chapter planning materials for this workflow.'}</p>
        <div className="planning-hub-board-meta">
          <span>{board.chapter_count} {board.chapter_count === 1 ? 'chapter' : 'chapters'}</span>
          <span>Updated {new Date(board.updated_at).toLocaleDateString()}</span>
        </div>
      </div>
      <div className="planning-hub-actions">
        <Link className="btn btn-secondary" to={buildProjectPath(`/runs/${encodeURIComponent(board.run_id)}/planning`, board.project_id)}>
          Open Planning Studio
        </Link>
      </div>
    </article>
  );
}
