import { useMemo } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import {
  exportWorkstationPackage,
  getGovernanceExportReadiness,
  getWorkstationGraph,
  getChapterPackets,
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
  formatLockStatus,
  formatQueueState,
} from '../utils/displayLabels';
import {
  buildExportBlockerList,
  resolveExportCheckpointId,
} from '../utils/exportBlockerModel';
import type { ExportBlockerEntry } from '../utils/exportBlockerModel';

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
    isExportReady,
    isWorkflowComplete,
    hasEditorialIssues,
  } = useProjectHandoffState(currentProjectId);

  const graphQuery = useQuery({
    queryKey: ['export-workstation-graph', currentProjectId],
    queryFn: () => getWorkstationGraph(currentProjectId!),
    enabled: hasProject,
  });

  const packetsQuery = useQuery({
    queryKey: ['export-chapter-packets', currentProjectId],
    queryFn: () => getChapterPackets(currentProjectId ? { projectId: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const governanceReadinessQuery = useQuery({
    queryKey: ['export-governance-readiness', currentProjectId],
    queryFn: () => getGovernanceExportReadiness(currentProjectId!),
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
  const exportActions = graphData?.export_actions ?? [];
  const releaseState = packetsQuery.data?.release_state ?? graphData?.release_state;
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
  const governanceData = governanceReadinessQuery.data;
  const { blockers: structuredBlockers } = useMemo(() => {
    // Governance blocking_reasons are ALWAYS hard blockers when governance is not ready
    const governanceBlockingReasons =
      governanceData && !governanceData.ready ? governanceData.blocking_reasons : [];
    return buildExportBlockerList({
      handoffBlockers: blockers,
      handoffExportBlockers: handoff?.export_blockers,
      releaseBlockers: releaseState?.blockers,
      governanceBlockingReasons,
      projectId: currentProjectId ?? null,
    });
  }, [blockers, releaseState, handoff, governanceData, currentProjectId]);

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
  // Override isExportReady: if there are hard blockers, export is NOT ready
  const effectiveExportReady = isExportReady && !hasTrueBlockers;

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

  if (graphQuery.isLoading && packetsQuery.isLoading) {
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
            Review readiness, resolve blockers, and export your project.
          </p>
        </div>
      </div>

      {/* Mode-aware guidance — shows mode-specific export expectations */}
      <ModeAwareGuidance showGuidance={false} showReadiness blockers={handoff?.export_blockers ?? []} />

      {/* Readiness Summary */}
      <div className="card mb-4" data-testid="export-readiness-summary">
        <div className="card-header">
          <h3 className="card-title">Readiness Summary</h3>
        </div>
        <div className="card-body">
          <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
            <div className="card stat-card">
              <div className="stat-card-label">Export Ready</div>
              <div className="stat-card-value">
                <Badge label={effectiveExportReady ? 'Ready' : 'Not Ready'} variant={effectiveExportReady ? 'success' : 'error'} />
              </div>
            </div>
            <div className="card stat-card">
              <div className="stat-card-label">Blueprint</div>
              <div className="stat-card-value">
                <Badge label={formatLockStatus(handoff?.spec_locked ? 'locked' : 'unlocked')} variant={handoff?.spec_locked ? 'success' : 'warning'} />
              </div>
            </div>
            <div className="card stat-card">
              <div className="stat-card-label">Workflow</div>
              <div className="stat-card-value">
                <Badge label={isWorkflowComplete ? 'Complete' : 'In Progress'} variant={isWorkflowComplete ? 'success' : 'info'} />
              </div>
            </div>
            {releaseState && (
              <div className="card stat-card">
                <div className="stat-card-label">Chapters Approved</div>
                <div className="stat-card-value">{releaseState.approved_count}/{releaseState.total_count}</div>
              </div>
            )}
          </div>

          {effectiveExportReady && structuredBlockers.length === 0 && primaryExportAction !== null && (
            <div>
              <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>All readiness checks passed. Your project is ready for export.</p>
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

      {/* Hard Blockers — must be resolved before export */}
      {structuredBlockers.length > 0 && (
        <div className="card mb-4" data-testid="export-blockers">
          <div className="card-header">
            <h3 className="card-title">Blockers</h3>
            <Badge label={`${structuredBlockers.length}`} variant="error" />
          </div>
          <div className="card-body">
            <p className="text-sm text-muted" style={{ marginBottom: '0.5rem' }}>
              These issues must be resolved before export.
            </p>
            {structuredBlockers.map((blocker: ExportBlockerEntry) => (
              <div
                key={blocker.message}
                className="dashboard-alert dashboard-alert--error mb-2"
                data-testid="export-blocker-item"
                data-blocker-category={blocker.category}
                data-blocker-surface={blocker.owningSurface}
                style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}
              >
                <div>
                  <span>{blocker.message}</span>
                  <span className="text-xs text-muted" style={{ display: 'block', marginTop: 2 }}>
                    {blocker.actionHint}
                  </span>
                </div>
                <Link
                  to={blocker.resolveRoute}
                  className="btn btn-ghost btn-sm"
                  data-testid={`blocker-resolve-${blocker.category}`}
                  style={{ flexShrink: 0, fontSize: '0.7rem', padding: '2px 6px' }}
                >
                  {blocker.surfaceLabel} →
                </Link>
              </div>
            ))}
          </div>
        </div>
      )}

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
                  disabled={
                    exportMutation.isPending
                    || hasTrueBlockers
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
              message="No export actions are available yet. Complete a guided workflow to enable export options."
            />
          )}
        </div>
      </div>

      {/* Release State Detail */}
      {releaseState && (() => {
        const blockerCount = releaseState.blockers?.length ?? 0;
        return (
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
