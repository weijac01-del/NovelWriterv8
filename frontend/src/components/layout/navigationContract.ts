import type { NavigationIconKey } from '../../lib/icons/navigationIcons';

export type NavigationScope = 'global' | 'project';

export interface NavigationContractItem {
  to: string;
  icon: NavigationIconKey;
  label: string;
  scope: NavigationScope;
  tooltip: string;
  ariaLabel: string;
}

export const GLOBAL_NAV_ITEMS: ReadonlyArray<NavigationContractItem> = [
  {
    to: '/projects',
    icon: 'projectSelection',
    label: 'Project Selection',
    scope: 'global',
    tooltip: 'Choose or switch project.',
    ariaLabel: 'Project Selection (global action)',
  },
  {
    to: '/new-project',
    icon: 'newProject',
    label: 'New Project',
    scope: 'global',
    tooltip: 'Create a new project.',
    ariaLabel: 'New Project (global action)',
  },
  {
    to: '/search',
    icon: 'search',
    label: 'Search',
    scope: 'global',
    tooltip: 'Search across all projects.',
    ariaLabel: 'Search (global action)',
  },
  {
    to: '/settings',
    icon: 'settings',
    label: 'Settings',
    scope: 'global',
    tooltip: 'Manage workspace settings.',
    ariaLabel: 'Settings (global action)',
  },
] as const;

export const PROJECT_NAV_ITEMS: ReadonlyArray<NavigationContractItem> = [
  {
    to: '/dashboard',
    icon: 'projectOverview',
    label: 'Project Overview',
    scope: 'project',
    tooltip: 'View project status and next steps.',
    ariaLabel: 'Project Overview (project action)',
  },
  {
    to: '/runs',
    icon: 'workflowHistory',
    label: 'Workflow History',
    scope: 'project',
    tooltip: 'Review past writing sessions.',
    ariaLabel: 'Workflow History (project action)',
  },
  {
    to: '/artifacts',
    icon: 'documents',
    label: 'Documents',
    scope: 'project',
    tooltip: 'Browse project documents.',
    ariaLabel: 'Documents (project action)',
  },
  {
    to: '/workstation',
    icon: 'writingStudio',
    label: 'Writing Studio',
    scope: 'project',
    tooltip: 'Open the writing workspace.',
    ariaLabel: 'Writing Studio (project action)',
  },
  {
    to: '/planning',
    icon: 'planningBoard',
    label: 'Planning Board',
    scope: 'project',
    tooltip: 'Plan chapters and story structure.',
    ariaLabel: 'Planning Board (project action)',
  },
  {
    to: '/analytics',
    icon: 'progressQuality',
    label: 'Progress & Quality',
    scope: 'project',
    tooltip: 'Track progress and quality.',
    ariaLabel: 'Progress & Quality (project action)',
  },
] as const;
