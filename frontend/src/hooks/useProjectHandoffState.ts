import { useQuery } from '@tanstack/react-query';
import { getProjectHandoffState } from '../api/client';
import type { ProjectHandoffState, RecommendedSurface } from '../types/api';
import { buildProjectPath } from '../utils/projectRoutes';

/**
 * Resolves a recommended surface into a navigable path with project context.
 */
export function surfaceToPath(
  surface: RecommendedSurface,
  projectId: string | null,
): string {
  const params = surface.params ?? {};
  switch (surface.surface) {
    case 'writing-studio':
      return buildProjectPath('/workstation', projectId, params);
    case 'planning-board':
      return buildProjectPath('/workstation', projectId, { tab: 'planning', ...params });
    case 'export':
      return buildProjectPath('/workstation', projectId, { tab: 'export', ...params });
    case 'workflow':
      return buildProjectPath('/new-run', projectId, params);
    case 'dashboard':
      return buildProjectPath('/dashboard', projectId, params);
    default:
      return buildProjectPath('/workstation', projectId, params);
  }
}

/**
 * Hook to fetch and expose project handoff state for cross-surface navigation.
 *
 * Provides the recommended next surfaces, blockers, readiness state,
 * and governance actions for a given project.
 */
export function useProjectHandoffState(projectId: string | null | undefined) {
  const query = useQuery<ProjectHandoffState>({
    queryKey: ['project-handoff-state', projectId],
    queryFn: () => getProjectHandoffState(projectId!),
    enabled: !!projectId,
    staleTime: 10_000,
    retry: 1,
  });

  const handoff = query.data ?? null;

  return {
    handoff,
    isLoading: query.isLoading,
    isError: query.isError,
    /** The primary recommended next surface (highest priority). */
    primarySurface: handoff?.recommended_surfaces?.[0] ?? null,
    /** All recommended surfaces sorted by priority. */
    surfaces: handoff?.recommended_surfaces ?? [],
    /** Whether the project is ready for export. */
    isExportReady: handoff?.is_export_ready ?? false,
    /** Whether the workflow has completed. */
    isWorkflowComplete: handoff?.is_workflow_complete ?? false,
    /** Active blockers preventing progress. */
    blockers: handoff?.blockers ?? [],
    /** Governance-derived next actions. */
    governanceActions: handoff?.governance_next_actions ?? [],
    /** Whether editorial issues exist. */
    hasEditorialIssues: handoff?.has_editorial_issues ?? false,
    /** Whether revision has been applied. */
    revisionApplied: handoff?.revision_applied ?? false,
    /** Resolve a recommended surface to a navigable path. */
    resolvePath: (surface: RecommendedSurface) => surfaceToPath(surface, projectId ?? null),
  };
}
