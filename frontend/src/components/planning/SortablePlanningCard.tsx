import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { Link } from 'react-router-dom';
import type { PlanningBoardChapter } from '../../types/api';
import { buildProjectPath } from '../../utils/projectRoutes';

interface SortablePlanningCardProps {
  chapter: PlanningBoardChapter;
  selected: boolean;
  onSelect: () => void;
  projectId?: string;
}

export function SortablePlanningCard({ chapter, selected, onSelect, projectId }: SortablePlanningCardProps) {
  const { attributes, listeners, setNodeRef, setActivatorNodeRef, transform, transition, isDragging } = useSortable({
    id: chapter.chapter_id,
  });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.84 : 1,
  };

  return (
    <article ref={setNodeRef} style={style} className={`cork-card ${selected ? 'selected' : ''} ${isDragging ? 'dragging' : ''}`}>
      <header className="cork-card-header">
        <div>
          <div className="cork-card-kicker">Chapter {chapter.chapter_number}</div>
          <h4>{chapter.title}</h4>
        </div>
        <button
          ref={setActivatorNodeRef}
          type="button"
          className="cork-card-drag-handle"
          aria-label={`Reorder chapter ${chapter.chapter_number}`}
          {...attributes}
          {...listeners}
        >
          ⋮⋮
        </button>
      </header>
      <button className="cork-card-select" onClick={onSelect}>
        <p>{chapter.summary}</p>
        <div className="cork-meta">POV: {chapter.pov_character} · Beat: {chapter.emotional_arc} · Target: {chapter.word_count_target.toLocaleString()} words</div>
        <ul>
          {chapter.key_events.slice(0, 3).map((event) => <li key={event}>{event}</li>)}
        </ul>
      </button>
      {projectId ? (
        <div className="cork-card-actions">
          <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/workstation', projectId)}>
            Open chapter work
          </Link>
        </div>
      ) : null}
    </article>
  );
}
