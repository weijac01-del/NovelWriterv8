import { useMemo } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import {
  exportWorkstationPackage,
  getChapterPackets,
  getGovernanceExportReadiness,
  getWorkstationGraph,
} from '../api/client';
import { Badge } from '../components/shared/Badge';
import { DetailsDisclosure } from '../components/shared/DetailsDisclosure';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';
import { GovernancePanel } from '../components/shared/GovernancePanel';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { useAppStore } from '../store/appStore';
import {
  formatArtifactType,
  formatQueueState,
  formatSpecLockLabel,
} from '../utils/displayLabels';
import {
  buildExportBlockerList,
  resolveExportCheckpointId,
} from '../utils/exportBlockerModel';
import type { ExportBlockerEntry } from '../utils/exportBlockerModel';

type ProgressState = 'meaningful' | 'not_ready' | 'loading' | 'unavailable';
type ExportReadinessStatus =
  | 'ready'
  | 'blocked'
  | 'not_ready'
  | 'awaiting_gate'
  | 'progress_loading'
  | 'progress_unavailable';

function blockerGroupTitle(category: ExportBlockerEntry['category']) {
  switch (category) {
    case 'blueprint':
      return 'Blueprint readiness';
    case 'chapter_approval':
      return 'Chapter progress';
    case 'editorial':
      return 'Editorial review';
    case 'provenance':
      return 'Source coverage';
    case 'revision':
      return 'Revisions';
    case 'governance':
      return 'Blueprint checks';
    default:
      return 'Other blockers';
  }
}

function blockerGroupSummary(category: ExportBlockerEntry['category'], count: number) {
  switch (category) {
    case 'blueprint':
      return `${count} Blueprint decision${count === 1 ? '' : 's'} still need${count === 1 ? 's' : ''} attention.`;
    case 'chapter_approval':
      return `${count} chapter${count === 1 ? '' : 's'} still need${count === 1 ? 's' : ''} drafting or approval.`;
    case 'editorial':
      return `${count} editorial issue${count === 1 ? '' : 's'} still need${count === 1 ? 's' : ''} resolution.`;
    case 'provenance':
      return `${count} chapter${count === 1 ? '' : 's'} still need${count === 1 ? 's' : ''} source confirmation.`;
    case 'revision':
      return `${count} revision task${count === 1 ? '' : 's'} remain${count === 1 ? 's' : ''} open.`;
    case 'governance':
      return `${count} Blueprint governance check${count === 1 ? ' is' : 's are'} still blocking export.`;
    default:
      return `${count} item${count === 1 ? '' : 's'} need${count === 1 ? 's' : ''} review before export.`;
  }
}

function nextStepSummary(entry: ExportBlockerEntry | null) {
  if (!entry) return 'Review the current project status before exporting.';
  switch (entry.category) {
    case 'blueprint':
    case 'governance':
      return 'Update Blueprint decisions before exporting.';
    case 'chapter_approval':
      return 'Finish chapter drafting and approvals before exporting.';
    case 'provenance':
      return 'Complete source coverage checks before exporting.';
    case 'editorial':
      return 'Resolve Editorial Review findings before exporting.';
    case 'revision':
      return 'Apply required revisions before exporting.';
    default:
      return 'Resolve the remaining readiness items before exporting.';
  }
}

export function ExportPage() {
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();

  const addToast = useAppStore((s) => s.addToast);

  const {
    handoff,
    blockers,
    hasEditorialIssues,
    isSpecLocked,
    exportAllowed,
    primarySurface,
    resolvePath,
  } = useProjectHandoffState(currentProjectId);

  const graphQuery = useQuery({
    queryKey: ['export-workstation-graph', currentProjectId],
    queryFn: () => getWorkstationGraph(currentProjectId!),
    enabled: hasProject,
  });

  const governanceReadinessQuery = useQuery({
    queryKey: ['export-governance-readiness', currentProjectId],
    queryFn: () => getGovernanceExportReadiness(currentProjectId!),
    enabled: hasProject,
  });

  const chapterPacketsQuery = useQuery({
    queryKey: ['export-chapter-packets', currentProjectId],
    queryFn: () => getChapterPackets({ projectId: currentProjectId! }),
    enabled: hasProject,
  });

  const exportMutation = useMutation({
    mutationFn: (payload: { scope: 'artifact' | 'checkpoint' | 'project' | 'release'; artifactIdOverride?: string | null; checkpointIdOverride?: string | null }) =>
      exportWorkstationPackage(
        { scope: payload.scope, artifactId: payload.artifactIdOverride, checkpointId: payload.checkpointIdOverride },
        currentProjectId!,
      ),
    onSuccess: () => addToast('Export started successfully.', 'success'),
    onError: () => addToast('Export failed. Please try again.', 'error'),
  });

  const graphData = graphQuery.data;
  const exportActions = useMemo(() => graphData?.export_actions ?? [], [graphData]);
  const releaseState = handoff?.release_state ?? graphData?.release_state ?? null;
  // Use the graph's explicit active checkpoint, never array position
  const activeCheckpointId = graphData?.active_checkpoint_id ?? null;

  // Compute the primary export action explicitly in one place.
  // Only 'release' and 'project' scopes qualify as primary CTA actions.
  // If neither exists, primaryExportAction is null and no primary CTA is rendered.
  const primaryExportAction = useMemo(
    () => exportActions.find(a => a.scope === 'release') ?? exportActions.find(a => a.scope === 'project') ?? null,
    [exportActions],
  );

  // --- Deterministic blocker model ---
  const { blockers: structuredBlockers } = useMemo(() => {
    const governanceBlockingReasons =
      governanceReadinessQuery.data && !governanceReadinessQuery.data.ready
        ? governanceReadinessQuery.data.blocking_reasons
        : [];
    return buildExportBlockerList({
      handoffBlockers: blockers,
      handoffExportBlockers: handoff?.export_blockers,
      releaseBlockers: releaseState?.blockers,
      governanceBlockingReasons,
      projectId: currentProjectId ?? null,
    });
  }, [blockers, handoff, releaseState, governanceReadinessQuery.data, currentProjectId]);

  // Advisory warnings (non-blocking) — editorial issues only
  const advisoryWarnings = useMemo(() => {
    const items: string[] = [];
    if (hasEditorialIssues) {
      items.push('There are unresolved editorial findings that should be reviewed before export.');
    }
    return items;
  }, [hasEditorialIssues]);

  // True blocked = has hard blockers OR governance not ready
  const hasTrueBlockers = structuredBlockers.length > 0;
  const progressState = useMemo<ProgressState>(() => {
    if ((releaseState?.approved_count ?? 0) > 0) return 'meaningful';
    const chapterClearance = releaseState?.chapter_clearance;
    if (Array.isArray(chapterClearance) && chapterClearance.length > 0) {
      return chapterClearance.some((chapter) => chapter.queue_state !== 'planned')
        ? 'meaningful'
        : 'not_ready';
    }

    const hasReleaseCoverageSignals =
      releaseState !== null
      && releaseState !== undefined
      && (typeof releaseState.total_count === 'number' || typeof releaseState.approved_count === 'number');
    if (hasReleaseCoverageSignals && (releaseState?.total_count ?? 0) === 0) {
      return 'not_ready';
    }

    const packetsData = chapterPacketsQuery.data;
    if (packetsData) {
      if (!packetsData.packets || !Array.isArray(packetsData.packets)) {
        return 'unavailable';
      }
      const packets = packetsData.packets;
      if (packets.length === 0) return 'not_ready';
      return packets.some((packet) => packet.queue_state !== 'planned' || (packet.manuscript_html ?? '').trim().length > 0)
        ? 'meaningful'
        : 'not_ready';
    }

    if (chapterPacketsQuery.isLoading || chapterPacketsQuery.isPending) return 'loading';
    if (chapterPacketsQuery.isError) return 'unavailable';
    return 'unavailable';
  }, [
    releaseState,
    chapterPacketsQuery.data,
    chapterPacketsQuery.isError,
    chapterPacketsQuery.isLoading,
    chapterPacketsQuery.isPending,
  ]);
  const hasMeaningfulChapterProgress = progressState === 'meaningful';
  const recommendedNextStep = useMemo(() => {
    if (!primarySurface || primarySurface.surface === 'export') return null;
    return {
      label: primarySurface.label,
      to: resolvePath(primarySurface),
    };
  }, [primarySurface, resolvePath]);
  const readinessModel = useMemo(() => {
    if (hasTrueBlockers) {
      return {
        status: 'blocked' as ExportReadinessStatus,
        badgeLabel: 'Blocked',
        badgeVariant: 'error' as const,
        canExport: false,
        summaryMessage: 'Export is currently blocked. Resolve the items below first.',
        actionsMessage: 'These stay disabled until blockers are resolved.',
        actionsMode: 'disabled' as const,
      };
    }
    if (progressState === 'loading') {
      return {
        status: 'progress_loading' as ExportReadinessStatus,
        badgeLabel: 'Checking Progress',
        badgeVariant: 'info' as const,
        canExport: false,
        summaryMessage: 'We’re still checking chapter readiness. Export stays paused until the latest chapter status finishes loading.',
        actionsMessage: 'Export actions stay paused while chapter readiness is still loading.',
        actionsMode: 'hidden' as const,
      };
    }
    if (progressState === 'unavailable') {
      return {
        status: 'progress_unavailable' as ExportReadinessStatus,
        badgeLabel: 'Progress Unavailable',
        badgeVariant: 'warning' as const,
        canExport: false,
        summaryMessage: 'We couldn’t load chapter readiness data, so export stays paused until that data is restored.',
        actionsMessage: 'Export actions are paused until chapter readiness data is available again.',
        actionsMode: 'hidden' as const,
      };
    }
    if (!hasMeaningfulChapterProgress) {
      return {
        status: 'not_ready' as ExportReadinessStatus,
        badgeLabel: 'Not Ready Yet',
        badgeVariant: 'info' as const,
        canExport: false,
        summaryMessage: 'Export becomes meaningful after at least one chapter draft is in progress and approved for release.',
        actionsMessage: 'Export actions will appear once chapter drafting moves beyond planning.',
        actionsMode: 'hidden' as const,
      };
    }
    if (!exportAllowed) {
      return {
        status: 'awaiting_gate' as ExportReadinessStatus,
        badgeLabel: 'Not Ready Yet',
        badgeVariant: 'info' as const,
        canExport: false,
        summaryMessage: 'Chapter progress exists, but final export checks are not complete yet.',
        actionsMessage: 'These export actions stay disabled until the remaining readiness checks clear.',
        actionsMode: 'disabled' as const,
      };
    }
      return {
        status: 'ready' as ExportReadinessStatus,
        badgeLabel: 'Ready',
      badgeVariant: 'success' as const,
      canExport: true,
      summaryMessage: 'All required checks passed. You can export now.',
      actionsMessage: 'Choose the export package you want to create.',
      actionsMode: 'enabled' as const,
    };
  }, [exportAllowed, hasMeaningfulChapterProgress, hasTrueBlockers, progressState]);
  const blockersByCategory = useMemo(() => {
    const grouped = new Map<string, ExportBlockerEntry[]>();
    for (const blocker of structuredBlockers) {
      const key = blocker.category;
      grouped.set(key, [...(grouped.get(key) ?? []), blocker]);
    }
    return [...grouped.entries()];
  }, [structuredBlockers]);
  const topBlockerSummary = useMemo(() => {
    if (blockersByCategory.length === 0) return 'No blockers are currently recorded.';
    return blockersByCategory
      .map(([_, group]) => {
        const leadBlocker = group[0];
        if (!leadBlocker) return null;
        return blockerGroupSummary(leadBlocker.category, group.length);
      })
      .filter((item): item is string => Boolean(item))
      .slice(0, 3)
      .join(' ');
  }, [blockersByCategory]);
  const approvedCount = releaseState?.approved_count ?? 0;
  const totalCount = releaseState?.total_count ?? 0;
  const hasLayeredStatusMismatch = Boolean(releaseState?.ready) && hasTrueBlockers;
  const showPrimaryExportAction =
    readinessModel.canExport
    && primaryExportAction !== null
    && readinessModel.status === 'ready';
  const releaseNextStepEntry = useMemo(() => {
    if (structuredBlockers.length === 0) return null;
    return (
      structuredBlockers.find((blocker) => blocker.owningSurface === 'blueprint')
      ?? structuredBlockers.find((blocker) => blocker.owningSurface === 'writing-studio')
      ?? structuredBlockers[0]
    );
  }, [structuredBlockers]);

  if (resolution === 'resolving') {
    return <LoadingSpinner message="Resolving project context…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Export"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (graphQuery.isLoading && !handoff) {
    return <LoadingSpinner message="Loading export readiness…" />;
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Export</h1>
            <Badge
              label={readinessModel.badgeLabel}
              variant={readinessModel.badgeVariant}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            Prepare a clean release package when your chapters are ready.
          </p>
        </div>
      </div>

      {/* Mode-aware guidance — shows mode-specific export expectations */}
      <ModeAwareGuidance
        showGuidance={false}
        showReadiness={structuredBlockers.length === 0 && !readinessModel.canExport}
        blockers={handoff?.export_blockers ?? []}
      />

      {structuredBlockers.length > 0 && (
        <div className="card mb-4" data-testid="export-unblock-primary">
          <div className="card-header">
            <h3 className="card-title">What is blocking export</h3>
            <Badge label={`${structuredBlockers.length} blocker${structuredBlockers.length === 1 ? '' : 's'}`} variant="error" />
          </div>
          <div className="card-body">
            <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
              {topBlockerSummary}
            </p>
            <div className="flex flex-col gap-2">
              {blockersByCategory.map(([category, group]) => {
                const leadBlocker = group[0];
                if (!leadBlocker) return null;
                return (
                  <div
                    key={category}
                    className="dashboard-alert dashboard-alert--error"
                    data-testid="export-blocker-item"
                    data-blocker-category={category}
                    data-blocker-surface={leadBlocker.owningSurface}
                  >
                    <div className="flex items-center justify-between gap-2" style={{ marginBottom: '0.35rem' }}>
                      <strong>{blockerGroupTitle(leadBlocker.category)}</strong>
                      <Badge label={`${group.length}`} variant="error" />
                    </div>
                    <p className="text-xs text-muted" style={{ marginBottom: '0.5rem' }}>
                      {blockerGroupSummary(leadBlocker.category, group.length)}
                    </p>
                    <Link
                      to={leadBlocker.resolveRoute}
                      className="btn btn-primary btn-sm"
                      data-testid={`blocker-resolve-${leadBlocker.category}`}
                    >
                      Resolve in {leadBlocker.surfaceLabel}
                    </Link>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* Readiness Summary */}
      <div className="card mb-4" data-testid="export-readiness-summary">
        <div className="card-header">
          <h3 className="card-title">Export verdict</h3>
        </div>
        <div className="card-body">
          <div className="flex gap-2 flex-wrap" style={{ marginBottom: '0.75rem' }}>
            <Badge
              label={readinessModel.status === 'ready' ? 'Ready to Export' : readinessModel.badgeLabel}
              variant={readinessModel.badgeVariant}
            />
            <Badge label={`Blueprint: ${formatSpecLockLabel(isSpecLocked)}`} variant={isSpecLocked ? 'success' : 'warning'} />
            <Badge label={`Chapters Approved: ${approvedCount}/${totalCount}`} variant={approvedCount > 0 ? 'info' : 'neutral'} />
          </div>
          {hasLayeredStatusMismatch ? (
            <DetailsDisclosure title="Why this verdict may differ from internal release signals">
              <p className="text-sm text-muted" data-testid="export-layered-status-note" style={{ margin: 0 }}>
                Internal release tracking can report ready while writer-facing blockers are still open. The blocker list above is the source of truth for when export can run.
              </p>
            </DetailsDisclosure>
          ) : null}
          {readinessModel.status === 'not_ready' && (
            <div className="dashboard-alert dashboard-alert--info" data-testid="export-not-meaningful">
              <p className="text-sm" style={{ marginBottom: '0.5rem' }}>
                {readinessModel.summaryMessage}
              </p>
              <Link to={`/workstation?project_id=${currentProjectId}`} className="btn btn-secondary btn-sm">
                Continue in Writing Studio
              </Link>
            </div>
          )}
          {readinessModel.status === 'progress_loading' && (
            <div className="dashboard-alert dashboard-alert--info" data-testid="export-progress-loading">
              <p className="text-sm">{readinessModel.summaryMessage}</p>
            </div>
          )}
          {readinessModel.status === 'progress_unavailable' && (
            <div className="dashboard-alert dashboard-alert--warning" data-testid="export-progress-unavailable">
              <p className="text-sm" style={{ marginBottom: '0.5rem' }}>{readinessModel.summaryMessage}</p>
              <button className="btn btn-secondary btn-sm" onClick={() => chapterPacketsQuery.refetch()}>
                Retry chapter readiness
              </button>
            </div>
          )}
          {readinessModel.status === 'awaiting_gate' && (
            <div className="dashboard-alert dashboard-alert--info" data-testid="export-awaiting-gate">
              <p className="text-sm" style={{ marginBottom: recommendedNextStep ? '0.5rem' : 0 }}>
                {readinessModel.summaryMessage}
              </p>
              {recommendedNextStep ? (
                <Link to={recommendedNextStep.to} className="btn btn-secondary btn-sm">
                  Open {recommendedNextStep.label}
                </Link>
              ) : null}
            </div>
          )}
          {showPrimaryExportAction && (
            <div>
              <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>{readinessModel.summaryMessage}</p>
              <div className="flex gap-2 flex-wrap">
                <button
                  className="btn btn-primary"
                  data-testid="export-primary-action"
                  disabled={exportMutation.isPending}
                  onClick={() => {
                    const checkpointId = resolveExportCheckpointId(
                      primaryExportAction.checkpoint_id,
                      activeCheckpointId,
                    );
                    exportMutation.mutate({
                      scope: primaryExportAction.scope,
                      artifactIdOverride: primaryExportAction.artifact_id ?? null,
                      checkpointIdOverride: checkpointId,
                    });
                  }}
                >
                  {exportMutation.isPending ? 'Exporting…' : 'Export Project'}
                </button>
              </div>
            </div>
          )}
          {readinessModel.status === 'ready' && graphQuery.isLoading && (
            <p className="text-sm text-muted">Loading export actions…</p>
          )}
        </div>
      </div>

      {/* Advisory Warnings — non-blocking */}
      {advisoryWarnings.length > 0 && (
        <div className="card mb-4" data-testid="export-warnings">
          <div className="card-header">
            <h3 className="card-title">Warnings</h3>
          </div>
          <div className="card-body">
            {advisoryWarnings.map((warning) => (
              <div key={warning} className="dashboard-alert dashboard-alert--warning mb-2">
                {warning}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Export Actions */}
      <div className="card mb-4" data-testid="export-actions">
        <div className="card-header">
          <h3 className="card-title">Export Actions</h3>
        </div>
        <div className="card-body">
          {readinessModel.actionsMode === 'hidden' && readinessModel.status === 'not_ready' ? (
            <EmptyState
              message={readinessModel.actionsMessage}
            />
          ) : readinessModel.actionsMode === 'hidden' && readinessModel.status === 'progress_loading' ? (
            <EmptyState
              variant="partial"
              title="Checking chapter readiness"
              message={readinessModel.actionsMessage}
            />
          ) : readinessModel.actionsMode === 'hidden' && readinessModel.status === 'progress_unavailable' ? (
            <EmptyState
              variant="error"
              title="Chapter readiness data is unavailable"
              message={readinessModel.actionsMessage}
              detail="Retry after chapter packet data is restored. Export stays paused until readiness can be confirmed."
              action={{ label: 'Retry chapter readiness', onClick: () => chapterPacketsQuery.refetch() }}
            />
          ) : (
            <>
          {readinessModel.actionsMode === 'disabled' ? (
            <DetailsDisclosure title={readinessModel.status === 'blocked' ? 'Show blocked export actions' : 'Show paused export actions'}>
              <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
                {readinessModel.actionsMessage}
              </p>
              {exportActions.length > 0 ? (
                <div className="flex flex-col gap-2">
                  {exportActions.map((action) => {
                    const resolvedCheckpoint = resolveExportCheckpointId(
                      action.checkpoint_id,
                      activeCheckpointId,
                    );
                    return (
                      <button
                        key={action.scope}
                        className={`btn ${action.scope === 'release' || action.scope === 'project' ? 'btn-primary' : 'btn-secondary'}`}
                        onClick={() => exportMutation.mutate({
                          scope: action.scope,
                          artifactIdOverride: action.artifact_id ?? null,
                          checkpointIdOverride: resolvedCheckpoint,
                        })}
                        disabled
                        title={action.blocked_reason ?? action.description}
                      >
                        {action.label}
                      </button>
                    );
                  })}
                </div>
              ) : (
                <EmptyState
                  message="No export actions are available yet. Complete more workflow steps to enable export options."
                />
              )}
            </DetailsDisclosure>
          ) : exportActions.length > 0 ? (
             <div className="flex flex-col gap-2">
               {exportActions.map((action) => {
                 const resolvedCheckpoint = resolveExportCheckpointId(
                  action.checkpoint_id,
                  activeCheckpointId,
                );
                return (
                <button
                  key={action.scope}
                  className={`btn ${action.scope === 'release' || action.scope === 'project' ? 'btn-primary' : 'btn-secondary'}`}
                  onClick={() => exportMutation.mutate({
                    scope: action.scope,
                    artifactIdOverride: action.artifact_id ?? null,
                    checkpointIdOverride: resolvedCheckpoint,
                   })}
                   disabled={
                     !readinessModel.canExport
                     || exportMutation.isPending
                     || action.available === false
                     || (action.scope === 'artifact' && !action.artifact_id)
                     || (
                       (action.scope === 'checkpoint' || action.scope === 'release')
                       && !resolvedCheckpoint
                     )
                   }
                  title={action.blocked_reason ?? action.description}
                >
                   {action.label}
                 </button>
                 );
               })}
             </div>
          ) : (
               <EmptyState
               message="No export actions are available yet. Complete more workflow steps to enable export options."
             />
          )}
            </>
          )}
        </div>
      </div>

      {/* Release Summary */}
      {releaseState && (() => {
        const blockerCount = releaseState.blockers?.length ?? 0;
        const blockedChapters = Math.max(totalCount - approvedCount, 0);
        return (
        <DetailsDisclosure title="Release readiness summary">
          <div className="card mb-4" data-testid="export-release-state">
            <div className="card-header">
              <h3 className="card-title">Release Readiness</h3>
              <Badge
                label={releaseState.ready ? 'Ready' : `${blockerCount} blocker${blockerCount !== 1 ? 's' : ''}`}
                variant={releaseState.ready ? 'success' : 'warning'}
              />
            </div>
            <div className="card-body">
            <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
              <div className="card stat-card">
                <div className="stat-card-label">Approved Chapters</div>
                <div className="stat-card-value">{releaseState.approved_count}/{releaseState.total_count}</div>
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Chapters needing attention</div>
                <div className="stat-card-value">{blockedChapters}</div>
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Source coverage</div>
                <div className="stat-card-value">
                  <Badge label={releaseState.provenance_complete ? 'Complete' : 'Needs review'} variant={releaseState.provenance_complete ? 'success' : 'warning'} />
                </div>
              </div>
            </div>

            {!releaseState.ready && blockerCount > 0 && (
              <div style={{ marginBottom: 8 }}>
                <p className="text-sm" style={{ marginBottom: 4 }}>
                  <strong>What to do next:</strong> {nextStepSummary(releaseNextStepEntry)}
                </p>
                <Link to={releaseNextStepEntry?.resolveRoute ?? `/workstation?project_id=${currentProjectId}`} className="btn btn-secondary btn-sm">
                  {releaseNextStepEntry ? `Open ${releaseNextStepEntry.surfaceLabel}` : 'Open Writing Studio'}
                </Link>
              </div>
            )}

            <DetailsDisclosure title="Advanced details (internal)">
              <div className="flex flex-col gap-1">
                <p className="text-xs text-muted">Blueprint revision reference: {releaseState.governing_spec_revision_id ?? 'Unavailable'}</p>
                {Object.entries(releaseState.predraft_revision_ids ?? {}).map(([key, value]) => (
                  <p key={key} className="text-xs text-muted">{formatArtifactType(key)}: {value ?? 'No saved version yet'}</p>
                ))}
                {releaseState.chapter_clearance?.length ? (
                  <p className="text-xs text-muted">
                    Chapter readiness records tracked: {releaseState.chapter_clearance.length}. Latest states include {releaseState.chapter_clearance.slice(0, 3).map((chapter) => `Chapter ${chapter.chapter_number} (${formatQueueState(chapter.queue_state)})`).join(', ')}.
                  </p>
                ) : null}
              </div>
            </DetailsDisclosure>
            </div>
          </div>
        </DetailsDisclosure>
        );
      })()}

      {/* Governance Details */}
      {currentProjectId && (
        <DetailsDisclosure title="Technical readiness details (internal)">
          <GovernancePanel projectId={currentProjectId} />
        </DetailsDisclosure>
      )}
    </div>
  );
}
