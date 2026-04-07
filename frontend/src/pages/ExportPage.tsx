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
import { buildProjectPath } from '../utils/projectRoutes';
import {
  formatArtifactType,
  formatLockStatus,
  formatQueueState,
} from '../utils/displayLabels';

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
  const currentCheckpointId = graphData?.checkpoint_states?.[0]?.checkpoint_id ?? '';

  const exportBlockers = useMemo(() => {
    const items: string[] = [];
    if (blockers.length > 0) {
      items.push(...blockers.filter((b) => b.type === 'export').map((b) => b.message));
    }
    if (releaseState?.blockers?.length) {
      items.push(...releaseState.blockers);
    }
    if (handoff?.export_blockers?.length) {
      items.push(...handoff.export_blockers);
    }
    return [...new Set(items)];
  }, [blockers, releaseState?.blockers, handoff?.export_blockers]);

  const warnings = useMemo(() => {
    const items: string[] = [];
    if (hasEditorialIssues) {
      items.push('There are unresolved editorial findings that should be reviewed before export.');
    }
    if (governanceReadinessQuery.data && !governanceReadinessQuery.data.ready) {
      items.push(...governanceReadinessQuery.data.blocking_reasons);
    }
    return items;
  }, [hasEditorialIssues, governanceReadinessQuery.data]);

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
              label={isExportReady ? 'Ready' : 'Not Ready'}
              variant={isExportReady ? 'success' : 'error'}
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
                <Badge label={isExportReady ? 'Ready' : 'Not Ready'} variant={isExportReady ? 'success' : 'error'} />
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

              {isExportReady && exportBlockers.length === 0 && warnings.length === 0 && exportActions.length > 0 && (
            <div>
              <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>All readiness checks passed. Your project is ready for export.</p>
              <div className="flex gap-2 flex-wrap">
                <button
                  className="btn btn-primary"
                  disabled={exportMutation.isPending}
                  onClick={() => {
                    const releaseAction = exportActions.find(a => a.scope === 'release') ?? exportActions.find(a => a.scope === 'project') ?? exportActions[0];
                    if (releaseAction) {
                      exportMutation.mutate({
                        scope: releaseAction.scope,
                        artifactIdOverride: releaseAction.artifact_id ?? null,
                        checkpointIdOverride: releaseAction.checkpoint_id ?? (currentCheckpointId || null),
                      });
                    }
                  }}
                >
                  {exportMutation.isPending ? 'Exporting…' : 'Export Project'}
                </button>
              </div>
            </div>
          )}
              {isExportReady && exportBlockers.length === 0 && warnings.length === 0 && graphQuery.isLoading && (
            <p className="text-sm text-muted">Loading export actions…</p>
          )}
        </div>
      </div>

      {/* Blockers */}
      {exportBlockers.length > 0 && (
        <div className="card mb-4" data-testid="export-blockers">
          <div className="card-header">
            <h3 className="card-title">Blockers</h3>
            <Badge label={`${exportBlockers.length}`} variant="error" />
          </div>
          <div className="card-body">
            <p className="text-sm text-muted" style={{ marginBottom: '0.5rem' }}>
              These issues must be resolved before export.
            </p>
            {exportBlockers.map((blocker) => {
              // Route to the correct surface based on blocker content
              const isSpecBlocker = /blueprint|spec|lock/i.test(blocker);
              const isChapterBlocker = /chapter|draft|approv/i.test(blocker);
              const resolveHref = isSpecBlocker
                ? buildProjectPath('/blueprint', currentProjectId)
                : isChapterBlocker
                  ? buildProjectPath('/workstation', currentProjectId)
                  : null;

              return (
                <div key={blocker} className="dashboard-alert dashboard-alert--error mb-2" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                  <span>{blocker}</span>
                  {resolveHref && (
                    <Link
                      to={resolveHref}
                      className="btn btn-ghost btn-sm"
                      style={{ flexShrink: 0, fontSize: '0.7rem', padding: '2px 6px' }}
                    >
                      {isSpecBlocker ? 'Blueprint →' : 'Studio →'}
                    </Link>
                  )}
                </div>
              );
            })}
            {/* Fallback quick-navigate buttons */}
            {!handoff?.spec_locked && (
              <Link to={buildProjectPath('/blueprint', currentProjectId)} className="btn btn-secondary btn-sm" style={{ marginTop: 8, marginRight: 8 }}>
                Go to Blueprint
              </Link>
            )}
            <Link to={buildProjectPath('/workstation', currentProjectId)} className="btn btn-secondary btn-sm" style={{ marginTop: 8 }}>
              Open Writing Studio
            </Link>
          </div>
        </div>
      )}

      {/* Warnings */}
      {warnings.length > 0 && (
        <div className="card mb-4" data-testid="export-warnings">
          <div className="card-header">
            <h3 className="card-title">Warnings</h3>
          </div>
          <div className="card-body">
            {warnings.map((warning) => (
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
              {exportActions.map((action) => (
                <button
                  key={action.scope}
                  className={`btn ${action.scope === 'release' || action.scope === 'project' ? 'btn-primary' : 'btn-secondary'}`}
                  onClick={() => exportMutation.mutate({
                    scope: action.scope,
                    artifactIdOverride: action.artifact_id ?? null,
                    checkpointIdOverride: action.checkpoint_id ?? (currentCheckpointId || null),
                  })}
                  disabled={
                    exportMutation.isPending
                    || action.available === false
                    || (action.scope === 'artifact' && !action.artifact_id)
                    || (
                      (action.scope === 'checkpoint' || action.scope === 'release')
                      && !(action.checkpoint_id ?? currentCheckpointId)
                    )
                  }
                  title={action.blocked_reason ?? action.description}
                >
                  {action.label}
                </button>
              ))}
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
