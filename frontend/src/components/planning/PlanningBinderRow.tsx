import type { PlanningBoardChapter } from '../../types/api';

interface PlanningBinderRowProps {
  chapter: PlanningBoardChapter;
  selected: boolean;
  onSelect: () => void;
  disabled?: boolean;
}

export function PlanningBinderRow({ chapter, selected, onSelect, disabled }: PlanningBinderRowProps) {
  return (
    <button
      className={`planning-binder-row ${selected ? 'active' : ''}`}
      onClick={onSelect}
      disabled={disabled}
      aria-pressed={selected}
    >
      <div className="planning-binder-row-primary">
        <strong>Chapter {chapter.chapter_number}</strong>
        <h4>{chapter.title}</h4>
      </div>
      <div className="planning-binder-row-meta">
        <span>Arc: {chapter.emotional_arc}</span>
        <span>{chapter.word_count_target.toLocaleString()} words</span>
      </div>
      <span className="planning-binder-row-chevron" aria-hidden>→</span>
    </button>
  );
}
