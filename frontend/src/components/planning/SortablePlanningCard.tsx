import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import type { PlanningBoardChapter } from '../../types/api';

interface SortablePlanningCardProps {
  chapter: PlanningBoardChapter;
  selected: boolean;
  onSelect: () => void;
}

export function SortablePlanningCard({ chapter, selected, onSelect }: SortablePlanningCardProps) {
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
        <div className="cork-meta">POV: {chapter.pov_character} · Target: {chapter.word_count_target.toLocaleString()} words</div>
        <ul>
          {chapter.key_events.slice(0, 3).map((event) => <li key={event}>{event}</li>)}
        </ul>
      </button>
      <div className="cork-card-hint">Use handle to drag. Click card to focus.</div>
    </article>
  );
}
