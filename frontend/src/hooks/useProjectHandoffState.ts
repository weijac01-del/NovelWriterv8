import { useQuery } from '@tanstack/react-query';
import { getProjectHandoffState } from '../api/client';
import type { ProjectHandoffState, RecommendedSurface } from '../types/api';
import { buildProjectPath } from '../utils/projectRoutes';

function normalizeSurfaceParams(surface: RecommendedSurface): Record<string, string | number | boolean> {
  const params = { ...(surface.params ?? {}) };
  if (surface.surface === 'planning-board' || surface.surface === 'planning-studio') {
    delete params.tab;
    return params;
  }
  if (surface.surface === 'export') {
    delete params.tab;
    return {
      ...params,
      focus: params.focus ?? 'export',
      inspector: params.inspector ?? 'export',
    };
  }
  if (surface.surface === 'writing-studio') {
    if (params.tab === 'planning') {
      delete params.tab;
      return params;
    }
    if (params.tab === 'editorial') {
      delete params.tab;
      return { ...params, focus: 'editorial' };
    }
    if (params.tab === 'revision') {
      delete params.tab;
      return { ...params, focus: 'revision' };
    }
    if (params.tab === 'export') {
      delete params.tab;
      return { ...params, focus: 'export', inspector: 'export' };
    }
  }
  return params;
}

/**
 * Resolves a recommended surface into a navigable path with project context.
 */
export function surfaceToPath(
  surface: RecommendedSurface,
  projectId: string | null,
): string {
  const params = normalizeSurfaceParams(surface);
  if (!projectId && surface.surface !== 'workflow') {
    return '/projects';
  }
  switch (surface.surface) {
    case 'writing-studio':
      return buildProjectPath('/workstation', projectId, params);
    case 'planning-studio':
    case 'planning-board':
      return buildProjectPath('/planning', projectId, params);
    case 'blueprint':
      return buildProjectPath('/blueprint', projectId, params);
    case 'export':
      return buildProjectPath('/export', projectId, params);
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
  const actions = handoff?.actions ?? {};
  const persistence = handoff?.persistence ?? {};
  const isSpecLocked = handoff?.spec_locked ?? false;
  const workflowStatus = handoff?.workflow_status ?? 'unknown';
  const exportAllowed = actions.export?.allowed ?? handoff?.is_export_ready ?? false;
  const draftAllowed = actions.draft?.allowed ?? handoff?.draft_ready ?? false;
  const blueprintPersistence = persistence.blueprint;
  const planningPersistence = persistence.planning;
  const exportPersistence = persistence.export;
  const draftReasons = actions.draft?.reasons ?? handoff?.draft_blockers ?? [];
  const draftReasonText = draftReasons.join(' ').toLowerCase();
  const hasBlueprintDraftDependency =
    !isSpecLocked
    || /blueprint|spec|lock/.test(draftReasonText)
    || ['setup', 'blueprint_in_progress'].includes(handoff?.project_lifecycle ?? '');
  const hasPlanningDraftDependency =
    !(handoff?.planning_ready ?? true)
    || /planning|chapter packet|chapter packets|bootstrapped|bootstrap/.test(draftReasonText)
    || (handoff?.recommended_surfaces ?? []).some((surface) => surface.surface === 'planning-studio' || surface.surface === 'planning-board');
  const draftDependencySurface = hasBlueprintDraftDependency
    ? ({
      surface: 'blueprint',
      label: 'Blueprint',
      reason: 'Blueprint decisions are still required before drafting.',
      priority: 1,
      params: {},
    } as RecommendedSurface)
    : hasPlanningDraftDependency
      ? ({
        surface: 'planning-studio',
        label: 'Planning Studio',
        reason: 'Planning and chapter packets are required before drafting.',
        priority: 1,
        params: {},
      } as RecommendedSurface)
      : ({
        surface: 'writing-studio',
        label: 'Writing Studio',
        reason: 'Drafting can continue in Writing Studio.',
        priority: 1,
        params: {},
      } as RecommendedSurface);

  return {
    handoff,
    isLoading: query.isLoading,
    isError: query.isError,
    /** The primary recommended next surface (highest priority). */
    primarySurface: handoff?.recommended_surfaces?.[0] ?? null,
    /** All recommended surfaces sorted by priority. */
    surfaces: handoff?.recommended_surfaces ?? [],
    /** Canonical lifecycle state derived by the backend. */
    projectLifecycle: handoff?.project_lifecycle ?? null,
    /** Canonical progress summary derived by the backend. */
    progress: handoff?.progress ?? null,
    /** Canonical action gates derived by the backend. */
    actions,
    /** Canonical persistence posture for editable surfaces. */
    persistence,
    /** Canonical Blueprint lock state. */
    isSpecLocked,
    /** Canonical workflow status. */
    workflowStatus,
    /** Whether the project is ready for export. */
    isExportReady: handoff?.is_export_ready ?? false,
    /** Whether export is currently permitted by canonical action gates. */
    exportAllowed,
    /** Whether drafting is currently permitted by canonical action gates. */
    draftAllowed,
    /** Canonical dependency owner to unblock drafting when Writing Studio is gated. */
    draftDependencySurface,
    /** Whether the workflow has completed. */
    isWorkflowComplete: handoff?.is_workflow_complete ?? false,
    /** Surface-specific persistence postures. */
    blueprintPersistence,
    planningPersistence,
    exportPersistence,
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
