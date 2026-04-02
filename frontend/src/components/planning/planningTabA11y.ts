import type { PlanningView } from './PlanningBoardTabs';

export function getPlanningTabId(view: PlanningView): string {
  return `planning-view-tab-${view}`;
}

export function getPlanningPanelId(view: PlanningView): string {
  return `planning-view-panel-${view}`;
}
