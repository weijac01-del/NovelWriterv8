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
    tooltip: 'Global action: choose or switch project context.',
    ariaLabel: 'Project Selection (global action)',
  },
  {
    to: '/new-project',
    icon: 'newProject',
    label: 'New Project',
    scope: 'global',
    tooltip: 'Global action: create a new project.',
    ariaLabel: 'New Project (global action)',
  },
  {
    to: '/search',
    icon: 'search',
    label: 'Search',
    scope: 'global',
    tooltip: 'Global action: search across all projects.',
    ariaLabel: 'Search (global action)',
  },
  {
    to: '/settings',
    icon: 'settings',
    label: 'Settings',
    scope: 'global',
    tooltip: 'Global action: manage workspace settings.',
    ariaLabel: 'Settings (global action)',
  },
] as const;

export const PROJECT_NAV_ITEMS: ReadonlyArray<NavigationContractItem> = [
  {
    to: '/dashboard',
    icon: 'projectOverview',
    label: 'Project Overview',
    scope: 'project',
    tooltip: 'Project action: view current project status.',
    ariaLabel: 'Project Overview (project action)',
  },
  {
    to: '/runs',
    icon: 'workflowHistory',
    label: 'Workflow History',
    scope: 'project',
    tooltip: 'Project action: review workflow runs for this project.',
    ariaLabel: 'Workflow History (project action)',
  },
  {
    to: '/artifacts',
    icon: 'documents',
    label: 'Documents',
    scope: 'project',
    tooltip: 'Project action: browse this project\'s documents.',
    ariaLabel: 'Documents (project action)',
  },
  {
    to: '/workstation',
    icon: 'writingStudio',
    label: 'Writing Studio',
    scope: 'project',
    tooltip: 'Project action: edit and manage writing for this project.',
    ariaLabel: 'Writing Studio (project action)',
  },
  {
    to: '/planning',
    icon: 'planningBoard',
    label: 'Planning Board',
    scope: 'project',
    tooltip: 'Project action: plan project work and milestones.',
    ariaLabel: 'Planning Board (project action)',
  },
  {
    to: '/analytics',
    icon: 'progressQuality',
    label: 'Progress & Quality',
    scope: 'project',
    tooltip: 'Project action: monitor quality and progress metrics.',
    ariaLabel: 'Progress & Quality (project action)',
  },
] as const;
