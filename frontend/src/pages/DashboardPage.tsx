import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link, useNavigate } from 'react-router-dom';
import { getArtifacts, getGovernanceSummary, getRuns, getProjectPipelineAnalytics, getChapterPackets } from '../api/client';
import { Card } from '../components/shared/Card';
import { DataTable } from '../components/shared/DataTable';
import { Badge } from '../components/shared/Badge';
import { DetailsDisclosure } from '../components/shared/DetailsDisclosure';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import ModeIndicator from '../components/shared/ModeIndicator';
import { GovernanceSummary } from '../components/shared/GovernanceSummary';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import type { RunSummary } from '../types/api';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import { useProjectHandoffState, surfaceToPath } from '../hooks/useProjectHandoffState';
import {
  surfaceIcon,
  formatProjectState,
  formatWorkflowStatus,
  formatArtifactType,
  workflowStatusVariant,
} from '../utils/displayLabels';

function getRecentDocumentLabel(type: string | null | undefined, artifactId: string): string {
  const writerLabel = formatArtifactType(type);
  const suffix = artifactId.split('-').slice(-1)[0] ?? artifactId;
  if (!type || type === 'unknown') return `Document ${suffix}`;
  if (type === 'novel_spec') return 'Blueprint';
  return `${writerLabel} · ${suffix}`;
}

function stageVariant(done: boolean, isCurrent: boolean): 'success' | 'info' | 'neutral' {
  if (done) return 'success';
  if (isCurrent) return 'info';
  return 'neutral';
}

export function DashboardPage() {
  const navigate = useNavigate();
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
    setCurrentProject,
  } = useResolvedProject();

  const {
    handoff,
    surfaces,
    blockers,
    isExportReady,
    isWorkflowComplete,
    hasEditorialIssues,
    isSpecLocked,
    workflowStatus,
    draftAllowed,
  } = useProjectHandoffState(currentProjectId);

  const runsQuery = useQuery({
    queryKey: ['project-overview-runs', currentProjectId],
    queryFn: () => getRuns(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const artifactsQuery = useQuery({
    queryKey: ['project-overview-artifacts', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });
  const governanceSummaryQuery = useQuery({
    queryKey: ['project-overview-governance-summary', currentProjectId],
    queryFn: () => getGovernanceSummary(currentProjectId!),
    enabled: hasProject,
  });

  const analyticsQuery = useQuery({
    queryKey: ['home-pipeline-analytics', currentProjectId],
    queryFn: () => getProjectPipelineAnalytics(currentProjectId!),
    enabled: hasProject,
  });

  // Governed chapter-packet state — provides release-aware drafting truth
  const packetsQuery = useQuery({
    queryKey: ['dashboard-chapter-packets', currentProjectId],
    queryFn: () => getChapterPackets(currentProjectId ? { projectId: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const recentRuns = runsQuery.data?.runs?.slice(0, 10) ?? [];
  const allRuns = useMemo(() => runsQuery.data?.runs ?? [], [runsQuery.data?.runs]);
  const runStatusCounts = useMemo(() => {
    return allRuns.reduce<Record<string, number>>((acc, run) => {
      const key = run.status ?? 'unknown';
      acc[key] = (acc[key] ?? 0) + 1;
      return acc;
    }, {});
  }, [allRuns]);
  const analyticsData = analyticsQuery.data;
  const artifactTotals = useMemo(() => {
    const artifacts = artifactsQuery.data?.artifacts ?? [];
    const locked = artifacts.filter((a) => a.lock_status === 'locked').length;
    const revised = artifacts.filter((a) => (a.revision_count ?? 1) > 1).length;
    const types = new Set(artifacts.map((a) => a.type).filter(Boolean));
    return { total: artifacts.length, locked, revised, types: types.size };
  }, [artifactsQuery.data?.artifacts]);

  // Governed drafting progress: use chapter packets for accurate drafting/chapter state
  const chapterProgress = useMemo(() => {
    const packets = packetsQuery.data?.packets ?? [];
    const releaseState = packetsQuery.data?.release_state;
    const totalPackets = packets.length;
    // A chapter is considered "drafted" when it has advanced beyond planned/ready_to_draft
    const draftedPackets = packets.filter(
      (p) => !['planned', 'ready_to_draft'].includes(p.queue_state),
    ).length;
    const approvedPackets = releaseState?.approved_count ?? packets.filter(
      (p) => p.queue_state === 'approved',
    ).length;
    const hasDrafting = totalPackets > 0 ? draftedPackets > 0 : (
      // Fall back to artifact count only when no packets exist at all
      (artifactsQuery.data?.artifacts ?? []).filter((a) => a.type === 'chapter_draft').length > 0
    );
    return {
      totalPackets,
      draftedPackets,
      approvedPackets,
      hasDrafting,
      releaseReady: releaseState?.ready ?? false,
    };
  }, [packetsQuery.data, artifactsQuery.data?.artifacts]);

  const progressStages = useMemo(
    () =>
      handoff?.progress?.stages ?? [
        { key: 'blueprint', label: 'Blueprint', done: isSpecLocked },
        { key: 'planning', label: 'Planning', done: handoff?.planning_ready ?? false },
        { key: 'drafting', label: 'Drafting', done: chapterProgress.hasDrafting },
        { key: 'editorial_review', label: 'Editorial Review', done: handoff?.qa_passed ?? false },
        { key: 'revision', label: 'Revision', done: handoff?.revision_applied ?? false },
        { key: 'export', label: 'Export Ready', done: isExportReady },
      ],
    [handoff, chapterProgress.hasDrafting, isExportReady, isSpecLocked],
  );
  const completedStages = handoff?.progress?.completed ?? progressStages.filter((s) => s.done).length;
  const progressPercent = handoff?.progress?.percent ?? Math.round((completedStages / progressStages.length) * 100);
  const derivedCurrentStage = progressStages.find((s) => !s.done)?.label ?? 'Complete';
  const currentStage = derivedCurrentStage;

  const recentDocuments = useMemo(() => {
    const artifacts = artifactsQuery.data?.artifacts ?? [];
    const lowValueTypes = new Set(['export_package', 'execution_log', 'run_summary', 'brief']);
    return [...artifacts]
      .filter((a) => a.updated_at && !lowValueTypes.has(a.type ?? ''))
      .sort((a, b) => (b.updated_at ?? '').localeCompare(a.updated_at ?? ''))
      .slice(0, 6);
  }, [artifactsQuery.data?.artifacts]);

  const governanceSummary = governanceSummaryQuery.data;
  const advisoryCount = (governanceSummary?.warning_count ?? 0) + (governanceSummary?.informational_count ?? 0);
  const unresolvedReconcileCount = governanceSummary?.unresolved_reconcile_count ?? 0;
  const openImpactReports = governanceSummary?.open_impact_reports ?? 0;
  const reviewAttentionCount = unresolvedReconcileCount + openImpactReports;
  const primarySurface = surfaces[0] ?? null;
  const firstGovernanceAction = governanceSummary?.next_actions ? governanceSummary.next_actions[0] : undefined;
  const firstHandoffAction = handoff?.governance_next_actions ? handoff.governance_next_actions[0] : undefined;

  // Fresh project: no artifacts and no runs yet → show a "Get Started" state
  const isFreshProject = !artifactsQuery.isLoading && artifactTotals.total === 0 && !runsQuery.isLoading && allRuns.length === 0;

  const draftingBlocked = !draftAllowed;

  const runsColumns = [
    {
      key: 'checkpoint_id',
      label: 'Workflow',
      render: (row: RunSummary) => (
        <span className="text-sm text-mono truncate" title={row.checkpoint_id}>{row.checkpoint_id}</span>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      render: (row: RunSummary) => <Badge label={row.status ? formatWorkflowStatus(row.status) : '—'} variant={workflowStatusVariant(row.status)} />,
    },
    {
      key: '_actions',
      label: 'Open',
      render: (row: RunSummary) => (
        <div className="flex gap-2">
          {(() => {
            const targetProjectId = row.project_id ?? null;
            return (
              <>
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              if (row.project_id) setCurrentProject(row.project_id, row.project_title ?? row.project_id);
              navigate(targetProjectId ? buildProjectPath('/workstation', targetProjectId) : '/projects');
            }}
          >
            Writing Studio
          </button>
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              navigate(buildProjectPath('/new-run', targetProjectId, {
                run_id: row.checkpoint_id,
                resume: 1,
              }));
            }}
          >
            Open Workflow
          </button>
              </>
            );
          })()}
        </div>
      ),
    },
  ];

  if (resolution === 'resolving') {
    return <LoadingSpinner message="Resolving project context…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Project Overview"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (runsQuery.isLoading || artifactsQuery.isLoading || governanceSummaryQuery.isLoading) {
    return <LoadingSpinner message="Loading project overview…" />;
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Project Overview</h1>
            <ModeIndicator compact />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? `${currentProjectId} [loading]`}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            {currentStage === 'Complete'
              ? 'All stages complete — your novel is ready for export.'
              : `Currently in ${currentStage} — ${progressPercent}% of the way there.`}
          </p>
        </div>
      </div>

      {/* Fresh project: no documents or workflows yet — show a clear starting point */}
      {isFreshProject && (
        <div className="card mb-4" data-testid="dashboard-fresh-project">
          <div className="card-header">
            <h3 className="card-title">Get Started</h3>
            <Badge label="New Project" variant="info" />
          </div>
          <div className="card-body">
            <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
              Your project is ready. Head to Blueprint to define your novel's structure, genre, and premise —
              then plan your chapters and start writing.
            </p>
            {draftingBlocked && (
              <div className="dashboard-alert dashboard-alert--warning" style={{ marginBottom: '0.75rem' }}>
                <strong>Fast &amp; Focused mode:</strong> Lock your Blueprint before drafting begins.
              </div>
            )}
            <div className="flex gap-2 flex-wrap">
              <Link className="btn btn-primary" to={buildProjectPath('/blueprint', currentProjectId)}>
                Open Blueprint
              </Link>
              <Link className="btn btn-secondary" to={buildProjectPath('/new-run', currentProjectId)}>
                Generate with AI
              </Link>
            </div>
          </div>
        </div>
      )}

      {/* What Should I Do Next? — primary call-to-action, always first */}
      {!isFreshProject && (primarySurface || surfaces.length > 0) && (
        <div className="card mb-4" data-testid="dashboard-next-steps">
          <div className="card-header">
            <h3 className="card-title">What Should I Do Next?</h3>
          </div>
          <div className="card-body">
            {draftingBlocked && (
              <div className="dashboard-alert dashboard-alert--warning" style={{ marginBottom: '0.75rem' }}>
                <strong>Fast &amp; Focused mode:</strong> Blueprint must be locked before drafting can begin.{' '}
                <Link to={buildProjectPath('/blueprint', currentProjectId)} style={{ textDecoration: 'underline' }}>
                  Go to Blueprint
                </Link>
              </div>
            )}
            {primarySurface && (
              <div className="dashboard-next-primary mb-3">
                <Link
                  to={surfaceToPath(primarySurface, currentProjectId ?? null)}
                  className="btn btn-secondary"
                  data-testid={`dashboard-handoff-primary-${primarySurface.surface}`}
                >
                  {surfaceIcon(primarySurface.surface)} {primarySurface.label} · Recommended
                </Link>
                {primarySurface.reason && (
                  <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>{primarySurface.reason}</p>
                )}
              </div>
            )}
            <div className="flex gap-2 flex-wrap">
              {surfaces.slice(primarySurface ? 1 : 0, 3).map((s, i) => (
                <div key={`${s.surface}-${i}`} style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                  <Link
                    to={surfaceToPath(s, currentProjectId ?? null)}
                    className="btn btn-secondary btn-sm"
                    data-testid={`dashboard-handoff-${s.surface}`}
                  >
                    {surfaceIcon(s.surface)} {s.label}
                  </Link>
                  {s.reason && <span className="text-xs text-muted">{s.reason}</span>}
                </div>
              ))}
              <Link
                to={buildProjectPath('/export', currentProjectId)}
                className="btn btn-secondary btn-sm"
                data-testid="dashboard-export"
              >
                Export
              </Link>
            </div>
          </div>
        </div>
      )}

      {/* Novel Progress — stage-by-stage progress overview */}
      <div className="card mb-4" data-testid="novel-progress">
        <div className="card-header">
          <h3 className="card-title">Novel Progress</h3>
          <Badge
            label={currentStage === 'Complete' ? 'All Stages Complete' : `Stage: ${currentStage}`}
            variant={currentStage === 'Complete' ? 'success' : 'info'}
          />
        </div>
        <div className="card-body">
          <div style={{ marginBottom: '1rem' }}>
            <div className="flex items-center gap-2" style={{ marginBottom: '0.375rem' }}>
              <span className="text-sm text-muted">Progress</span>
              <span className="font-semibold" style={{ fontSize: '1.3rem' }}>{progressPercent}%</span>
              <span className="text-xs text-muted">({completedStages} of {progressStages.length} stages)</span>
            </div>
            <div
              style={{
                width: '100%',
                height: '0.5rem',
                backgroundColor: 'var(--color-border, #e2e8f0)',
                borderRadius: '9999px',
                overflow: 'hidden',
              }}
              role="progressbar"
              aria-valuenow={progressPercent}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label="Novel progress"
            >
              <div
                style={{
                  width: `${progressPercent}%`,
                  height: '100%',
                  backgroundColor: progressPercent === 100 ? 'var(--color-success, #22c55e)' : 'var(--color-primary, #3b82f6)',
                  borderRadius: '9999px',
                  transition: 'width 0.3s ease',
                }}
              />
            </div>
          </div>
          <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
            {progressStages.map((stage) => {
              const isCurrent = stage.label === currentStage;
              return (
                <li
                  key={stage.label}
                  className="flex items-center justify-between"
                  style={{ padding: '0.35rem 0', borderTop: '1px solid var(--color-border-subtle, #eef2f7)' }}
                >
                  <span className={`text-sm ${stage.done || isCurrent ? 'font-medium' : 'text-muted'}`}>
                    {stage.label}
                  </span>
                  <Badge
                    label={stage.done ? 'Done' : isCurrent ? 'Current' : 'Upcoming'}
                    variant={stageVariant(stage.done, isCurrent)}
                  />
                </li>
              );
            })}
          </ul>
          {blockers.length > 0 && (
            <div className="dashboard-alert dashboard-alert--error" style={{ marginTop: '0.75rem' }}>
              <strong>Blocked:</strong> {blockers.map((b) => b.message).join('; ')}
            </div>
          )}
        </div>
      </div>

      {/* Recent Writing Activity */}
      {recentDocuments.length > 0 && (
        <div className="card mb-4" data-testid="recent-document-activity">
          <div className="card-header">
            <h3 className="card-title">Recent Writing Activity</h3>
            <Link
              to={buildProjectPath('/workstation', currentProjectId)}
              className="btn btn-ghost btn-sm"
            >
              Open Writing Studio
            </Link>
          </div>
          <div className="card-body">
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Document</th>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Type</th>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Status</th>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Updated</th>
                </tr>
              </thead>
              <tbody>
                {recentDocuments.map((doc) => (
                  <tr key={doc.artifact_id}>
                    <td className="text-sm" style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>
                      <div className="font-medium">{getRecentDocumentLabel(doc.type, doc.artifact_id)}</div>
                      <div className="text-xs text-muted">ID: {doc.artifact_id}</div>
                    </td>
                    <td className="text-sm text-muted" style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>
                      {formatArtifactType(doc.type)}
                    </td>
                    <td style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>
                      <Badge
                        label={doc.lock_status === 'locked' ? 'Locked' : 'Unlocked'}
                        variant={doc.lock_status === 'locked' ? 'success' : 'neutral'}
                      />
                    </td>
                    <td className="text-sm text-muted" style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>
                      {doc.updated_at ? new Date(doc.updated_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Project Status — below the primary action */}
      {handoff && (
        <div className="card mb-4" data-testid="project-handoff-banner">
          <div className="card-header">
            <h3 className="card-title">Project Status</h3>
            <div className="flex gap-2 flex-wrap">
              <Badge label={formatProjectState(workflowStatus)} variant={workflowStatusVariant(workflowStatus)} />
              {isSpecLocked && <Badge label="Blueprint Locked" variant="success" />}
              {hasEditorialIssues && <Badge label="Editorial Issues" variant="warning" />}
              {isExportReady && <Badge label="Export Ready" variant="success" title="Export is ready: editorial checks passed, readiness gates cleared, and Blueprint is locked." />}
              {!isExportReady && isWorkflowComplete && <Badge label="Export Blocked" variant="error" title="Export is blocked: resolve editorial issues and pass all readiness gates before exporting." />}
            </div>
          </div>
          <div className="card-body">
            {handoff.workflow_substatus && (
              <p className="text-xs text-muted" style={{ marginBottom: '0.5rem' }}>
                {handoff.workflow_substatus}
              </p>
            )}
            {!isFreshProject && !isSpecLocked && (
              <div className="dashboard-alert dashboard-alert--warning" style={{ marginBottom: '0.75rem' }}>
                <strong>Blueprint is still editable.</strong> Lock Blueprint to unlock full drafting and export readiness checks.{' '}
                <Link to={buildProjectPath('/blueprint', currentProjectId)} style={{ textDecoration: 'underline' }}>
                  Open Blueprint
                </Link>
              </div>
            )}
            <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
              <div className="card stat-card">
                <div className="stat-card-label">Needs Attention</div>
                <div className={`stat-card-value ${blockers.length > 0 ? 'text-error' : ''}`}>{blockers.length}</div>
                <div className="stat-card-meta">Issues that must be resolved before continuing</div>
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Suggestions</div>
                <div className={`stat-card-value ${advisoryCount > 0 ? 'text-warning' : ''}`}>{advisoryCount}</div>
                <div className="stat-card-meta">Optional improvements and notes</div>
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Pending Reviews</div>
                <div className={`stat-card-value ${reviewAttentionCount > 0 ? 'text-warning' : ''}`}>{reviewAttentionCount}</div>
                <div className="stat-card-meta">
                  {unresolvedReconcileCount} review pending • {openImpactReports} document{openImpactReports !== 1 ? 's' : ''} affected
                </div>
              </div>
            </div>

            {blockers.length > 0 && (
              <div className="dashboard-alert dashboard-alert--error mb-2">
                <strong>Needs attention:</strong> {blockers.map((b) => b.message).join('; ')}
              </div>
            )}
            {advisoryCount > 0 && (
              <div className="dashboard-alert dashboard-alert--warning mb-2">
                <strong>Suggestions:</strong> {firstGovernanceAction ?? firstHandoffAction ?? 'Review details in Progress & Quality.'}
              </div>
            )}
            {reviewAttentionCount > 0 && (
              <div className="dashboard-alert dashboard-alert--warning">
                Review attention needed: {unresolvedReconcileCount} review item{unresolvedReconcileCount !== 1 ? 's' : ''} and {openImpactReports} document{openImpactReports !== 1 ? 's' : ''} affected.
              </div>
            )}

            <DetailsDisclosure title="Document Details">
              <GovernanceSummary
                workflowMode={handoff.workflow_mode}
                governingState={isSpecLocked ? 'locked' : 'unlocked'}
                compact
              />
            </DetailsDisclosure>
          </div>
        </div>
      )}

      {/* Manuscript Progress */}
      <div className="grid-stats">
        <div className="card stat-card">
          <div className="stat-card-label">Chapters Drafted</div>
          <div className="stat-card-value" data-testid="chapters-drafted-count">
            {chapterProgress.totalPackets > 0
              ? `${chapterProgress.draftedPackets}/${chapterProgress.totalPackets}`
              : '0'}
          </div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Chapters Approved</div>
          <div className="stat-card-value" data-testid="chapters-approved-count">
            {chapterProgress.approvedPackets}
          </div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Documents</div>
          <div className="stat-card-value">{artifactTotals.total}</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Locked Documents</div>
          <div className="stat-card-value">{artifactTotals.locked}</div>
        </div>
        <div className="card stat-card">
          <div className="stat-card-label">Workflows</div>
          <div className="stat-card-value">{runsQuery.data?.runs.length ?? 0}</div>
        </div>
      </div>

      <p className="text-xs text-muted" style={{ marginTop: '0.75rem', marginBottom: '0.25rem' }}>
        Need details? Expand <strong>Workflow History</strong> for run-by-run context and progress breakdowns.
      </p>
      <DetailsDisclosure title="Workflow History">
        <Card title="Recent Workflows" subtitle="Your latest workflows">
          <DataTable<RunSummary>
            columns={runsColumns}
            data={recentRuns}
            emptyMessage="Start a guided workflow to see your project history here."
          />
        </Card>

        {/* Workflow Status Summary — inline, no link to old /runs surface */}
        {allRuns.length > 0 && (
          <div className="card mb-4" data-testid="workflow-status-summary">
            <div className="card-header">
              <h3 className="card-title">Workflow Summary</h3>
            </div>
            <div className="card-body">
              <div className="grid-stats">
                <div className="card stat-card">
                  <div className="stat-card-label">Completed</div>
                  <div className="stat-card-value">{runStatusCounts.completed ?? 0}</div>
                </div>
                <div className="card stat-card">
                  <div className="stat-card-label">Running</div>
                  <div className="stat-card-value">{runStatusCounts.running ?? 0}</div>
                </div>
                <div className="card stat-card">
                  <div className="stat-card-label">Failed</div>
                  <div className={`stat-card-value ${(runStatusCounts.failed ?? 0) > 0 ? 'text-error' : ''}`}>{runStatusCounts.failed ?? 0}</div>
                </div>
                <div className="card stat-card">
                  <div className="stat-card-label">Pending</div>
                  <div className="stat-card-value">{runStatusCounts.pending ?? 0}</div>
                </div>
              </div>
            </div>
          </div>
        )}
      </DetailsDisclosure>

      {/* Progress & Quality Summary — fully absorbed, no link to old /analytics surface */}
      {analyticsData && analyticsData.total_runs > 0 && (
        <div className="card mb-4" data-testid="progress-quality-summary">
          <div className="card-header">
            <h3 className="card-title">Progress &amp; Quality</h3>
          </div>
          <div className="card-body">
            <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
              <div className="card stat-card">
                <div className="stat-card-label">Completion Rate</div>
                <div className="stat-card-value">{(analyticsData.success_rate * 100).toFixed(1)}%</div>
                <Badge label={analyticsData.success_rate >= 0.8 ? 'Healthy' : 'Needs Attention'} variant={analyticsData.success_rate >= 0.8 ? 'success' : 'warning'} />
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Editorial Quality</div>
                <div className="stat-card-value">{(analyticsData.qa_pass_rate * 100).toFixed(1)}%</div>
                <Badge label={analyticsData.qa_pass_rate >= 0.7 ? 'Good' : 'Low'} variant={analyticsData.qa_pass_rate >= 0.7 ? 'success' : 'warning'} />
              </div>
              <div className="card stat-card">
                <div className="stat-card-label">Export Ready</div>
                <div className="stat-card-value">
                  <Badge label={isExportReady ? 'Ready' : 'Not Ready'} variant={isExportReady ? 'success' : 'error'} />
                </div>
              </div>
            </div>
            {handoff?.draft_ready != null && (
              <div className="flex gap-2 flex-wrap" style={{ marginTop: 4 }}>
                <Badge label={handoff.draft_ready ? 'Draft Ready' : 'Draft Blocked'} variant={handoff.draft_ready ? 'success' : 'error'} />
                <Badge label={isWorkflowComplete ? 'Workflow Complete' : 'Workflow In Progress'} variant={isWorkflowComplete ? 'success' : 'info'} />
              </div>
            )}
          </div>
        </div>
      )}

    </div>
  );
}
