interface PlanningBoardTabsProps {
  view: 'binder' | 'outliner' | 'corkboard';
  onChange: (view: 'binder' | 'outliner' | 'corkboard') => void;
}

const VIEW_META: Array<{ key: 'binder' | 'outliner' | 'corkboard'; label: string; description: string }> = [
  { key: 'binder', label: 'Binder', description: 'Chapter list and quick metadata scan' },
  { key: 'outliner', label: 'Outliner', description: 'Story-flow detail and chapter summaries' },
  { key: 'corkboard', label: 'Corkboard', description: 'Drag and reorder chapter cards' },
];

export function PlanningBoardTabs({ view, onChange }: PlanningBoardTabsProps) {
  return (
    <div className="planning-view-tabs" role="tablist" aria-label="planning views">
      {VIEW_META.map((candidate) => (
        <button
          key={candidate.key}
          className={`planning-view-tab ${view === candidate.key ? 'active' : ''}`}
          onClick={() => onChange(candidate.key)}
          role="tab"
          aria-selected={view === candidate.key}
          aria-label={`${candidate.label}: ${candidate.description}`}
        >
          <span className="planning-view-tab-label">{candidate.label}</span>
          <span className="planning-view-tab-description">{candidate.description}</span>
        </button>
      ))}
    </div>
  );
}
