import { Link } from 'react-router-dom';
import type { GoldenPathPlanningSummary } from '../../types/api';
import { buildProjectPath } from '../../utils/projectRoutes';

interface PlanningViewProps {
  planningSummary: GoldenPathPlanningSummary;
  projectId?: string | null;
  compact?: boolean;
}

export function PlanningView({ planningSummary, projectId, compact = false }: PlanningViewProps) {
  const planningLink = buildProjectPath(
    projectId ? '/workstation' : '/planning',
    projectId,
    projectId ? { tab: 'planning' } : {},
  );

  const chapters = compact ? planningSummary.chapters.slice(0, 4) : planningSummary.chapters;

  return (
    <div className="gp-planning-view">
      {planningSummary.arc_summary && (
        <p className="text-sm text-muted">{planningSummary.arc_summary}</p>
      )}
      <p className="text-sm text-muted">
        {planningSummary.chapter_count} chapter{planningSummary.chapter_count === 1 ? '' : 's'} planned ·{' '}
        {(planningSummary.total_planned_words ?? 0).toLocaleString()} words targeted
      </p>

      <div className="table-responsive">
        <table className="table">
          <thead>
            <tr>
              <th>Chapter</th>
              <th>Title</th>
              <th>Summary</th>
              <th>POV</th>
              <th>Word Target</th>
            </tr>
          </thead>
          <tbody>
            {chapters.map((chapter) => (
              <tr key={chapter.chapter_id}>
                <td>{chapter.chapter_number}</td>
                <td>{chapter.title}</td>
                <td>{chapter.summary}</td>
                <td>{chapter.pov_character}</td>
                <td>{chapter.word_count_target.toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {planningSummary.narrative_beats.length > 0 && (
        <p className="text-sm text-muted">
          Beats: {planningSummary.narrative_beats.slice(0, compact ? 3 : 6).join(' · ')}
        </p>
      )}

      <div className="mt-4">
        <Link className="btn btn-secondary" to={planningLink}>
          Open Planning Board in Writing Studio
        </Link>
      </div>
    </div>
  );
}
