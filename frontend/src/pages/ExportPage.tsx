import { useMemo } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import {
  exportWorkstationPackage,
  getGovernanceExportReadiness,
  getWorkstationGraph,
} from '../api/client';
import { Badge } from '../components/shared/Badge';
import { DetailsDisclosure } from '../components/shared/DetailsDisclosure';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import ModeIndicator from '../components/shared/ModeIndicator';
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

function blockerGroupTitle(category: ExportBlockerEntry['category']) {
  switch (category) {
    case 'blueprint':
      return 'Blueprint setup';
    case 'chapter_approval':
      return 'Chapter approvals';
    case 'editorial':
      return 'Editorial review';
    case 'provenance':
      return 'Source records';
    case 'revision':
      return 'Revisions';
    case 'governance':
      return 'Governance checks';
    default:
      return 'Other blockers';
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
    isWorkflowComplete,
    hasEditorialIssues,
    isSpecLocked,
    exportAllowed,
  } = useProjectHandoffState(currentProjectId);

  const graphQuery = useQuery({
    queryKey: ['export-workstation-graph', currentProjectId],
    queryFn: () => getWorkstationGraph(currentProjectId!),
    enabled: hasProject,
  });

  const governanceReadinessQuery = useQuery({
    queryKey: ['export-governance-readiness', currentProjectId],
    queryFn: () => getGovernanceExportReadiness(currentProjectId!),
    enabled: hasProject && !handoff?.release_state,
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
      handoff?.release_state || (handoff?.export_blockers?.length ?? 0) > 0
        ? []
        : governanceReadinessQuery.data && !governanceReadinessQuery.data.ready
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
  // exportAllowed comes from canonical hook (actions.export?.allowed ?? handoff?.is_export_ready)
  const effectiveExportReady = exportAllowed && !hasTrueBlockers;
  const blockersByCategory = useMemo(() => {
    const grouped = new Map<string, ExportBlockerEntry[]>();
    for (const blocker of structuredBlockers) {
      const key = blocker.category;
      grouped.set(key, [...(grouped.get(key) ?? []), blocker]);
    }
    return [...grouped.entries()];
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
            <ModeIndicator compact />
            <Badge
              label={effectiveExportReady ? 'Ready' : 'Not Ready'}
              variant={effectiveExportReady ? 'success' : 'error'}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            Confirm readiness, clear blockers, and export.
          </p>
        </div>
      </div>

      {/* Mode-aware guidance — shows mode-specific export expectations */}
      <ModeAwareGuidance showGuidance={false} showReadiness blockers={handoff?.export_blockers ?? []} />

      {structuredBlockers.length > 0 && (
        <div className="card mb-4" data-testid="export-unblock-primary">
          <div className="card-header">
            <h3 className="card-title">Unblock export</h3>
            <Badge label={`${structuredBlockers.length} blocker${structuredBlockers.length === 1 ? '' : 's'}`} variant="error" />
          </div>
          <div className="card-body">
            <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
              Resolve these first. Export actions unlock automatically.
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
                      {leadBlocker.actionHint}
                    </p>
                    <p className="text-sm" style={{ marginBottom: '0.5rem' }}>
                      {leadBlocker.message}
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
          <h3 className="card-title">Readiness</h3>
        </div>
        <div className="card-body">
          <div className="flex gap-2 flex-wrap" style={{ marginBottom: '0.75rem' }}>
            <Badge label={effectiveExportReady ? 'Ready to Export' : 'Blocked'} variant={effectiveExportReady ? 'success' : 'error'} />
            <Badge label={`Blueprint: ${formatSpecLockLabel(isSpecLocked)}`} variant={isSpecLocked ? 'success' : 'warning'} />
            <Badge label={isWorkflowComplete ? 'Workflow Complete' : 'Workflow In Progress'} variant={isWorkflowComplete ? 'success' : 'info'} />
            <Badge label={`Chapters Approved: ${releaseState?.approved_count ?? 0}/${releaseState?.total_count ?? 0}`} variant={(releaseState?.approved_count ?? 0) > 0 ? 'info' : 'neutral'} />
          </div>
          {effectiveExportReady && structuredBlockers.length === 0 && primaryExportAction !== null && (
            <div>
              <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>All required checks passed. You can export now.</p>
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
          {effectiveExportReady && structuredBlockers.length === 0 && graphQuery.isLoading && (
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
          {hasTrueBlockers && (
            <DetailsDisclosure title="Show blocked export actions">
              <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
                These stay disabled until blockers are resolved.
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
          )}
          {!hasTrueBlockers && exportActions.length > 0 ? (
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
                    exportMutation.isPending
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
          ) : !hasTrueBlockers ? (
              <EmptyState
              message="No export actions are available yet. Complete more workflow steps to enable export options."
            />
          ) : null}
        </div>
      </div>

      {/* Release State Detail */}
      {releaseState && (() => {
        const blockerCount = releaseState.blockers?.length ?? 0;
        return (
        <DetailsDisclosure title="Release details">
          <div className="card mb-4" data-testid="export-release-state">
            <div className="card-header">
              <h3 className="card-title">Release Details</h3>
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
                <div className="stat-card-label">Blueprint Version</div>
                <div className="stat-card-value" style={{ fontSize: '0.85rem' }}>{releaseState.governing_spec_revision_id ?? '—'}</div>
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Source Record</div>
                <div className="stat-card-value">
                  <Badge label={releaseState.provenance_complete ? 'Complete' : 'Incomplete'} variant={releaseState.provenance_complete ? 'success' : 'warning'} />
                </div>
              </div>
            </div>

            {releaseState.provenance_blockers?.length ? (
              <div style={{ marginBottom: 8 }}>
                <p className="text-sm" style={{ marginBottom: 4 }}><strong>Source record issues:</strong></p>
                {releaseState.provenance_blockers.map((blocker) => (
                  <p key={blocker} className="text-xs text-muted">{blocker}</p>
                ))}
              </div>
            ) : null}

            {Object.entries(releaseState.predraft_revision_ids ?? {}).length > 0 && (
              <div style={{ marginBottom: 8 }}>
                <p className="text-sm" style={{ marginBottom: 4 }}><strong>Planning document versions:</strong></p>
                {Object.entries(releaseState.predraft_revision_ids ?? {}).map(([key, value]) => (
                  <p key={key} className="text-xs text-muted">{formatArtifactType(key)}: {value ?? 'No saved version yet'}</p>
                ))}
              </div>
            )}

            {releaseState.chapter_clearance?.length ? (
              <DetailsDisclosure title="Chapter Approvals">
                {releaseState.chapter_clearance.map((chapter) => (
                  <div key={chapter.packet_id} style={{ borderTop: '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: 8, marginBottom: 8 }}>
                    <p className="text-sm">
                      Chapter {chapter.chapter_number}: {formatQueueState(chapter.queue_state)} | Source Document {chapter.provenance_complete ? 'Complete' : 'Blocked'}
                    </p>
                    {chapter.blockers.map((blocker) => (
                      <p key={`${chapter.packet_id}-${blocker}`} className="text-xs text-muted">{blocker}</p>
                    ))}
                  </div>
                ))}
              </DetailsDisclosure>
            ) : null}
            </div>
          </div>
        </DetailsDisclosure>
        );
      })()}

      {/* Governance Details */}
      {currentProjectId && (
        <DetailsDisclosure title="Governance Details">
          <GovernancePanel projectId={currentProjectId} />
        </DetailsDisclosure>
      )}
    </div>
  );
}
