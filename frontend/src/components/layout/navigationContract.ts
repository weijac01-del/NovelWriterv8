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
    label: 'Projects',
    scope: 'global',
    tooltip: 'Browse or switch projects.',
    ariaLabel: 'Projects (global action)',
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
    tooltip: 'Search across your projects.',
    ariaLabel: 'Search (global action)',
  },
  {
    to: '/settings',
    icon: 'settings',
    label: 'Settings',
    scope: 'global',
    tooltip: 'Adjust app settings.',
    ariaLabel: 'Settings (global action)',
  },
] as const;

export const PROJECT_NAV_ITEMS: ReadonlyArray<NavigationContractItem> = [
  {
    to: '/dashboard',
    icon: 'home',
    label: 'Project Overview',
    scope: 'project',
    tooltip: 'Overview, progress, and next steps.',
    ariaLabel: 'Project Overview (project action)',
  },
  {
    to: '/blueprint',
    icon: 'blueprint',
    label: 'Blueprint',
    scope: 'project',
    tooltip: 'Shape the book in Blueprint.',
    ariaLabel: 'Blueprint (project action)',
  },
  {
    to: '/workstation',
    icon: 'writingStudio',
    label: 'Writing Studio',
    scope: 'project',
    tooltip: 'Draft chapter prose with Blueprint and Planning beside it.',
    ariaLabel: 'Writing Studio (project action)',
  },
  {
    to: '/planning',
    icon: 'planningBoard',
    label: 'Planning Studio',
    scope: 'project',
    tooltip: 'Build chapter packets and planning documents.',
    ariaLabel: 'Planning Studio (project action)',
  },
  {
    to: '/export',
    icon: 'export',
    label: 'Export',
    scope: 'project',
    tooltip: 'Prepare the final export package.',
    ariaLabel: 'Export (project action)',
  },
] as const;
