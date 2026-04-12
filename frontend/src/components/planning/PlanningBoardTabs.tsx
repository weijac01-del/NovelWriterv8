import { useRef, type KeyboardEvent } from 'react';
import { getPlanningPanelId, getPlanningTabId } from './planningTabA11y';

export type PlanningView = 'binder' | 'outliner' | 'corkboard';

interface PlanningBoardTabsProps {
  view: PlanningView;
  onChange: (view: PlanningView) => void;
}

const VIEW_META: Array<{ key: PlanningView; label: string; description: string; icon: string }> = [
  { key: 'binder', label: 'Binder', description: 'Chapter list and quick metadata scan', icon: '📚' },
  { key: 'outliner', label: 'Outliner', description: 'Story-flow detail and chapter summaries', icon: '🧭' },
  { key: 'corkboard', label: 'Corkboard', description: 'Drag and reorder chapter cards', icon: '🗂️' },
];

export function PlanningBoardTabs({ view, onChange }: PlanningBoardTabsProps) {
  const tabRefs = useRef<Record<PlanningView, HTMLButtonElement | null>>({
    binder: null,
    outliner: null,
    corkboard: null,
  });

  const moveFocus = (nextView: PlanningView): void => {
    onChange(nextView);
    tabRefs.current[nextView]?.focus();
  };

  const handleTabKeyDown = (event: KeyboardEvent<HTMLButtonElement>, currentView: PlanningView): void => {
    const currentIndex = VIEW_META.findIndex((candidate) => candidate.key === currentView);

    if (event.key === 'ArrowRight') {
      event.preventDefault();
      const nextIndex = (currentIndex + 1) % VIEW_META.length;
      moveFocus(VIEW_META[nextIndex].key);
      return;
    }

    if (event.key === 'ArrowLeft') {
      event.preventDefault();
      const previousIndex = (currentIndex - 1 + VIEW_META.length) % VIEW_META.length;
      moveFocus(VIEW_META[previousIndex].key);
      return;
    }

    if (event.key === 'Home') {
      event.preventDefault();
      moveFocus(VIEW_META[0].key);
      return;
    }

    if (event.key === 'End') {
      event.preventDefault();
      moveFocus(VIEW_META[VIEW_META.length - 1].key);
    }
  };

  return (
    <div className="planning-view-tabs" role="tablist" aria-label="planning views">
      {VIEW_META.map((candidate) => (
        <button
          key={candidate.key}
          ref={(element) => {
            tabRefs.current[candidate.key] = element;
          }}
          className={`planning-view-tab ${view === candidate.key ? 'active' : ''}`}
          onClick={() => onChange(candidate.key)}
          onKeyDown={(event) => handleTabKeyDown(event, candidate.key)}
          role="tab"
          id={getPlanningTabId(candidate.key)}
          aria-controls={getPlanningPanelId(candidate.key)}
          aria-selected={view === candidate.key}
          tabIndex={view === candidate.key ? 0 : -1}
          aria-label={`${candidate.label}: ${candidate.description}`}
        >
          <span className="planning-view-tab-icon" aria-hidden>{candidate.icon}</span>
          <span className="planning-view-tab-label">{candidate.label}</span>
          <span className="planning-view-tab-description">{candidate.description}</span>
          {view === candidate.key ? <span className="planning-view-tab-active-pill">Current view</span> : null}
        </button>
      ))}
    </div>
  );
}
