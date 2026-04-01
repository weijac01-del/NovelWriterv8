import type { QueryClient } from '@tanstack/react-query';

/**
 * Query key prefixes that are project-scoped and should be invalidated
 * when the user switches to a different project.
 */
const PROJECT_SCOPED_PREFIXES = [
  'project-overview-runs',
  'project-overview-artifacts',
  'project-overview-governance-summary',
  'project-handoff-state',
  'project-record',
  'pipeline-analytics',
  'qa-trends',
  'planning-boards',
  'workstation',
  'artifacts',
  'governance',
  'runs',
  'run',
  'workflow-state',
  'chapter-packets',
  'workstation-graph',
  'artifact-workstation',
  'artifact-editor',
  'artifact-history',
  'artifact-lineage',
  'artifact-diff',
  'planning-grid',
];

/**
 * Invalidate all project-scoped query caches so that switching projects
 * never shows stale data from a previous project context.
 */
export function invalidateProjectScopedQueries(queryClient: QueryClient): void {
  queryClient.invalidateQueries({
    predicate: (query) => {
      const key = query.queryKey[0];
      if (typeof key !== 'string') return false;
      return PROJECT_SCOPED_PREFIXES.some(
        (prefix) => key === prefix || key.startsWith(`${prefix}-`),
      );
    },
  });
}
