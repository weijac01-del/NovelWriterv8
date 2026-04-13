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
    icon: 'home',
    label: 'Project Overview',
    scope: 'project',
    tooltip: 'Project overview — status, progress, next steps.',
    ariaLabel: 'Project Overview (project action)',
  },
  {
    to: '/blueprint',
    icon: 'blueprint',
    label: 'Blueprint',
    scope: 'project',
    tooltip: 'Define the governing Blueprint Sections for the book.',
    ariaLabel: 'Blueprint (project action)',
  },
  {
    to: '/workstation',
    icon: 'writingStudio',
    label: 'Writing Studio',
    scope: 'project',
    tooltip: 'Write chapter prose with Blueprint and Planning references beside it.',
    ariaLabel: 'Writing Studio (project action)',
  },
  {
    to: '/planning',
    icon: 'planningBoard',
    label: 'Planning Studio',
    scope: 'project',
    tooltip: 'Operationalize chapter structure, scene cards, and chapter packets.',
    ariaLabel: 'Planning Studio (project action)',
  },
  {
    to: '/export',
    icon: 'export',
    label: 'Export',
    scope: 'project',
    tooltip: 'Export readiness and packaging.',
    ariaLabel: 'Export (project action)',
  },
] as const;
