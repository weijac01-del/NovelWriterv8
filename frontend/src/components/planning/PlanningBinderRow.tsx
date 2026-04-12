import type { PlanningBoardChapter } from '../../types/api';
import { Link } from 'react-router-dom';
import { buildProjectPath } from '../../utils/projectRoutes';

interface PlanningBinderRowProps {
  chapter: PlanningBoardChapter;
  selected: boolean;
  onSelect: () => void;
  disabled?: boolean;
  projectId?: string;
}

export function PlanningBinderRow({ chapter, selected, onSelect, disabled, projectId }: PlanningBinderRowProps) {
  return (
    <div className={`planning-binder-row ${selected ? 'active' : ''}`}>
      <button
        className="planning-binder-row-main"
        onClick={onSelect}
        disabled={disabled}
        aria-pressed={selected}
      >
        <div className="planning-binder-row-primary">
          <strong>Chapter {chapter.chapter_number}</strong>
          <h4>{chapter.title}</h4>
        </div>
        <div className="planning-binder-row-meta">
          <span>POV: {chapter.pov_character}</span>
          <span>Beat: {chapter.emotional_arc}</span>
          <span>{chapter.word_count_target.toLocaleString()} words</span>
        </div>
      </button>
      <div className="planning-binder-row-actions">
        {projectId ? (
          <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/workstation', projectId)}>
            Open chapter work
          </Link>
        ) : null}
        <span className="planning-binder-row-chevron" aria-hidden>→</span>
      </div>
    </div>
  );
}
