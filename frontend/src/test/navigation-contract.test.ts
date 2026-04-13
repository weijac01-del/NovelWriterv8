import { describe, expect, it } from 'vitest';
import { GLOBAL_NAV_ITEMS, PROJECT_NAV_ITEMS } from '../components/layout/navigationContract';

describe('navigation contract', () => {
  it('keeps global rail limited to global actions', () => {
    expect(GLOBAL_NAV_ITEMS.map((item) => item.to)).toEqual(['/projects', '/new-project', '/search', '/settings']);
    expect(GLOBAL_NAV_ITEMS.every((item) => item.scope === 'global')).toBe(true);
    expect(GLOBAL_NAV_ITEMS.every((item) => item.ariaLabel.includes('global action'))).toBe(true);
    expect(GLOBAL_NAV_ITEMS.map((item) => item.tooltip)).toEqual([
      'Choose or switch project.',
      'Create a new project.',
      'Search across all projects.',
      'Manage workspace settings.',
    ]);
  });

  it('keeps project rail limited to project actions', () => {
    expect(PROJECT_NAV_ITEMS.map((item) => item.to)).toEqual([
      '/dashboard',
      '/blueprint',
      '/workstation',
      '/planning',
      '/export',
    ]);
    expect(PROJECT_NAV_ITEMS.every((item) => item.scope === 'project')).toBe(true);
    expect(PROJECT_NAV_ITEMS.every((item) => item.ariaLabel.includes('project action'))).toBe(true);
    expect(PROJECT_NAV_ITEMS.map((item) => item.tooltip)).toEqual([
      'Project overview — status, progress, next steps.',
      'Define the governing Blueprint Sections for the book.',
      'Write chapter prose with Blueprint and Planning references beside it.',
      'Operationalize chapter structure, scene cards, and chapter packets.',
      'Export readiness and packaging.',
    ]);
  });

  it('fails if global-only routes appear in project rail or vice versa', () => {
    const globalRoutes = new Set(GLOBAL_NAV_ITEMS.map((item) => item.to));
    const projectRoutes = new Set(PROJECT_NAV_ITEMS.map((item) => item.to));

    for (const route of globalRoutes) {
      expect(projectRoutes.has(route)).toBe(false);
    }

    for (const route of projectRoutes) {
      expect(globalRoutes.has(route)).toBe(false);
    }
  });
});
