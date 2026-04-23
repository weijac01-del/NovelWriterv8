import { useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getArtifacts, getGovernanceSummary, getRuns, getChapterPackets } from '../api/client';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { buildProjectPath } from '../utils/projectRoutes';
import { formatArtifactType } from '../utils/displayLabels';
import { STATUS_ICONS } from '../lib/icons/uiIcons';
import { useModeStore } from '../store/modeStore';

const CHAPTER_DOC_TYPES = new Set(['chapter_draft', 'chapter_packet', 'chapter_outline', 'chapter_plan', 'manuscript']);
const RECENT_ACTIVITY_PRIORITY: Record<string, number> = {
  manuscript: 0,
  chapter_draft: 0,
  chapter_packet: 1,
  novel_spec: 2,
  scene_plan: 3,
  planning_notes: 4,
  qa_results: 5,
  continuity_ledger: 6,
  revision_log: 7,
};

function extractChapterNumber(value: string | null | undefined): number | null {
  if (!value) return null;
  const chapterMatch = value.match(/(?:chapter|ch)[-_ ]*0*(\d{1,3})/i);
  if (chapterMatch?.[1]) return Number(chapterMatch[1]);
  return null;
}

function getRecentDocumentLabel(doc: {
  type: string | null | undefined;
  artifact_id: string;
  producer_step?: string | null;
  revision_count?: number;
}): string {
  const type = doc.type ?? 'unknown';
  const chapterNumber = CHAPTER_DOC_TYPES.has(type)
    ? extractChapterNumber(doc.artifact_id) ?? extractChapterNumber(doc.producer_step)
    : null;
  const producerStepLabel = doc.producer_step
    ? doc.producer_step.replace(/[_-]+/g, ' ').replace(/\b\w/g, (match) => match.toUpperCase())
    : null;

  let baseLabel: string;
  switch (type) {
    case 'novel_spec':
      baseLabel = 'Blueprint';
      break;
    case 'manuscript':
    case 'chapter_draft':
      baseLabel = chapterNumber ? `Chapter ${chapterNumber} Draft` : 'Chapter Draft';
      break;
    case 'chapter_packet':
      baseLabel = chapterNumber ? `Chapter ${chapterNumber} Packet` : 'Chapter Packet';
      break;
    case 'scene_plan':
      baseLabel = 'Chapter Spine';
      break;
    case 'planning_notes':
      baseLabel = 'Planning Notes';
      break;
    case 'qa_results':
      baseLabel = 'Editorial Assessment';
      break;
    case 'revision_log':
      baseLabel = 'Revision Log';
      break;
    default:
      baseLabel = formatArtifactType(type) === 'Document'
        ? (producerStepLabel ? `${producerStepLabel} Notes` : 'Project Notes')
        : formatArtifactType(type);
      break;
  }

  if ((doc.revision_count ?? 1) > 1) {
    return `${baseLabel} • Version ${doc.revision_count}`;
  }
  return baseLabel;
}

function getRecentDocumentTypeLabel(type: string | null | undefined): string {
  switch (type) {
    case 'novel_spec':
      return 'Blueprint';
    case 'manuscript':
    case 'chapter_draft':
      return 'Chapter Draft';
    case 'scene_plan':
      return 'Chapter Spine';
    case 'planning_notes':
      return 'Planning Notes';
    case 'qa_results':
      return 'Editorial Assessment';
    case 'revision_log':
      return 'Revision Log';
    default:
      return formatArtifactType(type ?? '');
  }
}

function getArtifactRoute(type: string | null | undefined, projectId: string | null): string | null {
  if (!projectId) return null;
  if (type === 'novel_spec' || type === 'structure_model' || type === 'character_map' || type === 'relationship_map' || type === 'world_rules') {
    return buildProjectPath('/blueprint', projectId);
  }
  if (type === 'chapter_packet' || type === 'scene_plan' || type === 'planning_notes' || type === 'chapter_outline' || type === 'chapter_plan') {
    return buildProjectPath('/planning', projectId);
  }
  if (type === 'chapter_draft' || type === 'manuscript') {
    return buildProjectPath('/workstation', projectId);
  }
  return null;
}

function getLockBadge(lockStatus: string | null | undefined): { label: string; variant: 'success' | 'neutral' | 'warning' } {
  if (lockStatus === 'locked') return { label: 'Locked', variant: 'success' };
  if (lockStatus === 'unlocked') return { label: 'Unlocked', variant: 'neutral' };
  return { label: 'Lock Unknown', variant: 'warning' };
}

export function DashboardPage() {
  const navigate = useNavigate();
  const modePolicy = useModeStore((s) => s.policy);
  const { currentProjectId, currentProjectTitle, requestedProjectId, resolution, hasProject } = useResolvedProject();

  const {
    handoff,
    blockers,
    isExportReady,
    isWorkflowComplete,
    hasEditorialIssues,
    isSpecLocked,
    draftAllowed,
    primarySurface,
    projectLifecycle,
    resolvePath,
    isLoading: handoffLoading,
    isError: handoffError,
    refetch: refetchHandoff,
    specLockKnown,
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

  const packetsQuery = useQuery({
    queryKey: ['dashboard-chapter-packets', currentProjectId],
    queryFn: () => getChapterPackets(currentProjectId ? { projectId: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const artifactTotals = useMemo(() => {
    const artifacts = artifactsQuery.data?.artifacts ?? [];
    const locked = artifacts.filter((a) => a.lock_status === 'locked').length;
    const revised = artifacts.filter((a) => (a.revision_count ?? 1) > 1).length;
    const types = new Set(artifacts.map((a) => a.type).filter(Boolean));
    return { total: artifacts.length, locked, revised, types: types.size };
  }, [artifactsQuery.data?.artifacts]);

  const chapterProgress = useMemo(() => {
    const packets = packetsQuery.data?.packets ?? [];
    const releaseState = packetsQuery.data?.release_state;
    const totalPackets = packets.length;
    const draftedPackets = packets.filter((p) => !['planned', 'ready_to_draft'].includes(p.queue_state)).length;
    const approvedPackets = releaseState?.approved_count ?? packets.filter((p) => p.queue_state === 'approved').length;
    return {
      totalPackets,
      draftedPackets,
      approvedPackets,
      hasDrafting: draftedPackets > 0,
      releaseReady: releaseState?.ready ?? false,
    };
  }, [packetsQuery.data]);

  const allPacketsDrafted = chapterProgress.totalPackets > 0 && chapterProgress.draftedPackets >= chapterProgress.totalPackets;

  const progressStages = useMemo(() => {
    const canonicalStages = handoff?.progress?.stages ?? [];
    if (canonicalStages.length === 0) {
      return [
        { key: 'blueprint', label: 'Blueprint', done: isSpecLocked },
        { key: 'planning', label: 'Planning', done: handoff?.planning_ready ?? false },
        { key: 'drafting', label: 'Drafting', done: chapterProgress.hasDrafting },
        { key: 'editorial_review', label: 'Editorial Review', done: (handoff?.qa_passed ?? false) && chapterProgress.approvedPackets > 0 },
        { key: 'revision', label: 'Revision', done: handoff?.revision_applied ?? false },
        { key: 'export', label: 'Export Ready', done: isExportReady },
      ];
    }

    let blockedByPriorStage = false;
    return canonicalStages.map((stage) => {
      const normalizedDone = !blockedByPriorStage && stage.done;
      if (!normalizedDone) blockedByPriorStage = true;
      return {
        key: stage.key,
        label: stage.label,
        done: normalizedDone,
      };
    });
  }, [handoff, chapterProgress.hasDrafting, chapterProgress.approvedPackets, isExportReady, isSpecLocked]);

  const completedStages = progressStages.filter((s) => s.done).length;
  const progressPercent = Math.round((completedStages / progressStages.length) * 100);
  const derivedCurrentStage = progressStages.find((s) => !s.done)?.label ?? 'Complete';
  const canonicalCurrentStage = handoff?.progress?.current_stage?.trim();
  const currentStage = canonicalCurrentStage && ((canonicalCurrentStage === 'Complete' && derivedCurrentStage === 'Complete') || canonicalCurrentStage === derivedCurrentStage)
    ? canonicalCurrentStage
    : derivedCurrentStage;

  const activityRows = useMemo(() => {
    const artifacts = artifactsQuery.data?.artifacts ?? [];
    const lowValueTypes = new Set([
      'export_package',
      'execution_log',
      'run_summary',
      'brief',
      'seed_packet',
      'research_packet',
      'concept_packet',
      'greenlight_record',
      'lock_record',
      'normalized_brief',
    ]);
    return [...artifacts]
      .filter((a) => a.updated_at && !lowValueTypes.has(a.type ?? ''))
      .sort((a, b) => {
        const dateDelta = (b.updated_at ?? '').localeCompare(a.updated_at ?? '');
        if (dateDelta !== 0) return dateDelta;
        return (RECENT_ACTIVITY_PRIORITY[a.type ?? ''] ?? 99) - (RECENT_ACTIVITY_PRIORITY[b.type ?? ''] ?? 99);
      })
      .slice(0, 6)
      .map((doc) => ({
        ...doc,
        writerLabel: getRecentDocumentLabel(doc),
        route: getArtifactRoute(doc.type, currentProjectId),
      }));
  }, [artifactsQuery.data?.artifacts, currentProjectId]);

  const governanceSummary = governanceSummaryQuery.data;
  const advisoryCount = (governanceSummary?.warning_count ?? 0) + (governanceSummary?.informational_count ?? 0);
  const firstGovernanceAction = governanceSummary?.next_actions?.[0];
  const firstHandoffAction = handoff?.governance_next_actions?.[0];
  const suggestion = firstHandoffAction ?? firstGovernanceAction;
  const latestRun = runsQuery.data?.runs?.[0] ?? null;
  const artifacts = artifactsQuery.data?.artifacts ?? [];
  const hasBlueprintArtifact = artifacts.some((a) => a.type === 'novel_spec');
  const hasOnlyUnlockedBlueprintShell = artifacts.length === 1
    && artifacts[0]?.type === 'novel_spec'
    && artifacts[0]?.lock_status === 'unlocked'
    && (runsQuery.data?.runs.length ?? 0) === 0;
  const isFreshProject = (runsQuery.data?.runs.length ?? 0) === 0 && artifactTotals.total === 0;
  const isBlueprintStartState = (runsQuery.data?.runs.length ?? 0) === 0 && (hasOnlyUnlockedBlueprintShell || (!hasBlueprintArtifact && artifactTotals.total === 0));
  const isBlueprintInProgress = projectLifecycle === 'blueprint_in_progress' && !isSpecLocked;
  const showStartState = isBlueprintStartState || (isBlueprintInProgress && chapterProgress.totalPackets === 0);

  const WarningIcon = STATUS_ICONS.warning;
  const ErrorIcon = STATUS_ICONS.error;
  const InfoIcon = STATUS_ICONS.info;

  const draftingBlocked = !draftAllowed;
  const quickDraftBlueprintGate = modePolicy?.blueprint_approval_required || handoff?.workflow_mode === 'quick_draft';
  const canonicalPrimaryAction = primarySurface
    ? {
      label: primarySurface.label,
      destination: resolvePath(primarySurface),
      variant: 'btn-primary',
    }
    : null;

  const qaAlreadyPassed = handoff?.qa_passed ?? false;
  const revisionAlreadyApplied = handoff?.revision_applied ?? false;

  const nextStepGuidance = (() => {
    if (projectLifecycle === 'setup' && !hasBlueprintArtifact) {
      return 'This project has no Blueprint yet. Create Blueprint before planning or drafting.';
    }
    if (projectLifecycle === 'blueprint_in_progress') {
      return hasOnlyUnlockedBlueprintShell
        ? 'Your Blueprint shell is ready. Continue in Blueprint to define and lock governing story decisions.'
        : 'Continue in Blueprint to finish the governing story decisions, then lock it before Planning and drafting.';
    }
    if (isExportReady) return 'Your manuscript has cleared readiness checks. Open Export to package the latest approved draft.';
    if (!isSpecLocked) return 'Lock Blueprint to confirm your story direction before drafting and release checks.';
    if (!(handoff?.planning_ready ?? false)) return 'Complete Planning so every chapter packet is ready before drafting.';
    if (!allPacketsDrafted) {
      return chapterProgress.totalPackets > 0
        ? `Continue chapter drafting in Writing Studio (${chapterProgress.draftedPackets}/${chapterProgress.totalPackets} chapter drafts saved).`
        : 'Start drafting in Writing Studio once chapter packets are ready.';
    }
    if (qaAlreadyPassed) {
      if (revisionAlreadyApplied) {
        return 'Revision is complete. Resolve the remaining export blockers, then package the approved manuscript.';
      }
      return 'Editorial review passed. Apply the revision plan to finalize your manuscript before export.';
    }
    return 'All chapter drafts are in place. Run Editorial Review to assess the manuscript before revision and export.';
  })();

  const primaryAction = (() => {
    if (canonicalPrimaryAction) return canonicalPrimaryAction;
    if (isExportReady) return { label: 'Open Export', destination: buildProjectPath('/export', currentProjectId), variant: 'btn-primary' };
    if (!isSpecLocked) return { label: 'Open Blueprint', destination: buildProjectPath('/blueprint', currentProjectId), variant: 'btn-primary' };
    if (!(handoff?.planning_ready ?? false)) return { label: 'Complete Planning', destination: buildProjectPath('/planning', currentProjectId), variant: 'btn-primary' };
    if (!allPacketsDrafted) return { label: 'Continue Writing', destination: buildProjectPath('/workstation', currentProjectId), variant: 'btn-primary' };
    if (qaAlreadyPassed) {
      if (revisionAlreadyApplied) return { label: 'Open Export', destination: buildProjectPath('/export', currentProjectId), variant: 'btn-primary' };
      return { label: 'Apply Revision', destination: buildProjectPath('/new-run', currentProjectId), variant: 'btn-primary' };
    }
    return { label: 'Run Editorial Review', destination: buildProjectPath('/new-run', currentProjectId), variant: 'btn-primary' };
  })();

  const blockerRows = blockers.map((blocker) => {
    const lowerType = blocker.type.toLowerCase();
    const lowerMessage = blocker.message.toLowerCase();
    const routingSignal = `${lowerType} ${lowerMessage}`;
    if (routingSignal.includes('blueprint') || routingSignal.includes('spec')) {
      return { ...blocker, owner: 'Blueprint', destination: buildProjectPath('/blueprint', currentProjectId), actionLabel: 'Open Blueprint' };
    }
    if (routingSignal.includes('plan') || routingSignal.includes('packet')) {
      return { ...blocker, owner: 'Planning Studio', destination: buildProjectPath('/planning', currentProjectId), actionLabel: 'Open Planning Studio' };
    }
    if (routingSignal.includes('draft') || routingSignal.includes('writing')) {
      return { ...blocker, owner: 'Writing Studio', destination: buildProjectPath('/workstation', currentProjectId), actionLabel: 'Open Writing Studio' };
    }
    if (routingSignal.includes('export') || routingSignal.includes('release')) {
      return { ...blocker, owner: 'Export', destination: buildProjectPath('/export', currentProjectId), actionLabel: 'Open Export' };
    }
    return { ...blocker, owner: 'Workflow', destination: buildProjectPath('/new-run', currentProjectId), actionLabel: 'Review in Workflow' };
  });

  const isCriticalLoading = handoffLoading || runsQuery.isLoading || artifactsQuery.isLoading || packetsQuery.isLoading || governanceSummaryQuery.isLoading;
  const hasCriticalError = handoffError || runsQuery.isError || artifactsQuery.isError || packetsQuery.isError || governanceSummaryQuery.isError || !handoff || !specLockKnown;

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

  if (isCriticalLoading) {
    return <LoadingSpinner message="Loading project overview…" />;
  }

  if (hasCriticalError) {
    return (
      <div className="card mb-4" data-testid="dashboard-critical-failure">
        <div className="card-header">
          <h3 className="card-title">Project overview is temporarily unavailable</h3>
        </div>
        <div className="card-body">
          <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
            Dashboard requires confirmed handoff and chapter-packet truth before showing routing guidance.
            Retry loading this project context.
          </p>
          <div className="flex gap-2 flex-wrap">
            <button type="button" className="btn btn-primary" onClick={() => {
              void Promise.allSettled([
                refetchHandoff(),
                runsQuery.refetch(),
                artifactsQuery.refetch(),
                packetsQuery.refetch(),
                governanceSummaryQuery.refetch(),
              ]);
            }}>
              Retry
            </button>
            <button type="button" className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/projects'))}>
              Choose a project
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Project Overview</h1>
          <p className="page-subtitle">{currentProjectTitle ?? `${currentProjectId} [loading]`}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            {currentStage === 'Complete'
              ? 'All major stages are complete.'
              : `Current stage: ${currentStage}. ${completedStages} of ${progressStages.length} stages are complete.`}
          </p>
        </div>
      </div>

      {showStartState && (
        <div className="card mb-4" data-testid="dashboard-fresh-project">
          <div className="card-header">
            <h3 className="card-title">Get Started</h3>
            <Badge label="Start State" variant="info" />
          </div>
          <div className="card-body">
            <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
              {!hasBlueprintArtifact
                ? 'This project does not have a Blueprint yet. Create Blueprint to establish governing story decisions first.'
                : hasOnlyUnlockedBlueprintShell
                  ? 'Your Blueprint shell is ready. Continue in Blueprint to define your story decisions and lock them before planning.'
                  : 'Blueprint work is in progress. Continue in Blueprint to complete and lock governing story decisions.'}
            </p>
            {draftingBlocked && quickDraftBlueprintGate && (
              <div className="dashboard-alert dashboard-alert--warning" style={{ marginBottom: '0.75rem' }}>
                <WarningIcon size={14} aria-hidden="true" style={{ marginRight: 6, verticalAlign: 'text-bottom' }} />
                <strong>Quick Draft mode:</strong> Lock your Blueprint before drafting begins.
              </div>
            )}
            <button type="button" className={`btn ${primaryAction.variant}`} onClick={() => navigate(primaryAction.destination)}>
              {primaryAction.label}
            </button>
          </div>
        </div>
      )}

      {!showStartState && (
        <div className="card mb-4" data-testid="dashboard-next-action">
          <div className="card-header">
            <h3 className="card-title">Next step</h3>
          </div>
          <div className="card-body">
            <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
              {nextStepGuidance}
            </p>
            <div className="flex gap-2 flex-wrap">
              <button type="button" className={`btn ${primaryAction.variant}`} onClick={() => navigate(primaryAction.destination)}>
                {primaryAction.label}
              </button>
              {latestRun && (
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => {
                    navigate(buildProjectPath('/new-run', latestRun.project_id ?? null, { run_id: latestRun.checkpoint_id, resume: '1' }));
                  }}
                >
                  Resume Workflow
                </button>
              )}
            </div>
            {suggestion && (
              <p className="text-xs text-muted" style={{ marginTop: '0.75rem' }}>
                Helpful next step: {suggestion}
              </p>
            )}
          </div>
        </div>
      )}

      <div className="card mb-4" data-testid="novel-progress">
        <div className="card-header">
          <h3 className="card-title">Novel Progress</h3>
        </div>
        <div className="card-body">
          <div style={{ marginBottom: '1rem' }}>
            <div className="flex items-center gap-2" style={{ marginBottom: '0.375rem' }}>
              <span className="text-sm text-muted">Progress</span>
              <span className="font-semibold" style={{ fontSize: '1.3rem' }}>{progressPercent}%</span>
              <span className="text-xs text-muted">({completedStages} of {progressStages.length} stages)</span>
            </div>
            <div style={{ width: '100%', height: '0.5rem', backgroundColor: 'var(--color-border, #e2e8f0)', borderRadius: '9999px', overflow: 'hidden' }} role="progressbar" aria-valuenow={progressPercent} aria-valuemin={0} aria-valuemax={100} aria-label="Novel progress">
              <div style={{ width: `${progressPercent}%`, height: '100%', backgroundColor: progressPercent === 100 ? 'var(--color-success, #22c55e)' : 'var(--color-primary, #3b82f6)', borderRadius: '9999px', transition: 'width 0.3s ease' }} />
            </div>
          </div>
          <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
            {progressStages.map((stage) => {
              const isCurrent = stage.label === currentStage;
              return (
                <li key={stage.label} className="flex items-center justify-between" style={{ padding: '0.35rem 0', borderTop: '1px solid var(--color-border-subtle, #eef2f7)' }}>
                  <span className={`text-sm ${stage.done || isCurrent ? 'font-medium' : 'text-muted'}`}>{stage.label}</span>
                  <span className="text-xs text-muted">{stage.done ? 'Done' : isCurrent ? 'Current' : 'Upcoming'}</span>
                </li>
              );
            })}
          </ul>
        </div>
      </div>

      <div className="card mb-4" data-testid="project-activity-snapshot">
        <div className="card-header">
          <h3 className="card-title">Project activity snapshot</h3>
        </div>
        <div className="card-body">
          {activityRows.length === 0 ? (
            <p className="text-sm text-muted">No project activity yet. Start in Blueprint to define core story decisions.</p>
          ) : (
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Document</th>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Type</th>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Status</th>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Updated</th>
                  <th className="text-sm text-muted" style={{ textAlign: 'left', padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>Action</th>
                </tr>
              </thead>
              <tbody>
                {activityRows.map((doc) => {
                  const lockBadge = getLockBadge(doc.lock_status);
                  return (
                    <tr key={doc.artifact_id}>
                      <td className="text-sm" style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}><div className="font-medium">{doc.writerLabel}</div></td>
                      <td className="text-sm text-muted" style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>{getRecentDocumentTypeLabel(doc.type)}</td>
                      <td style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}><Badge label={lockBadge.label} variant={lockBadge.variant} /></td>
                      <td className="text-sm text-muted" style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>{doc.updated_at ? new Date(doc.updated_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—'}</td>
                      <td className="text-sm" style={{ padding: '0.375rem 0.5rem', borderBottom: '1px solid var(--color-border, #e2e8f0)' }}>
                        {doc.route ? (
                          <button type="button" className="btn btn-secondary" onClick={() => navigate(doc.route!)}>Open</button>
                        ) : (
                          <span className="text-muted">—</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      </div>

      <div className="card mb-4" data-testid="project-handoff-banner">
        <div className="card-header">
          <h3 className="card-title">Progress summary</h3>
          <div className="flex gap-2 flex-wrap">
            {isSpecLocked && <Badge label="Blueprint Locked" variant="success" />}
            {hasEditorialIssues && <Badge label="Editorial Issues" variant="warning" />}
            {isExportReady && <Badge label="Export Ready" variant="success" />}
            {!isExportReady && isWorkflowComplete && <Badge label="Export Blocked" variant="error" title="Export is blocked: resolve editorial issues and pass all readiness gates before exporting." />}
          </div>
        </div>
        <div className="card-body">
          {!isFreshProject && !isSpecLocked && (
            <div className="dashboard-alert dashboard-alert--warning" style={{ marginBottom: '0.75rem' }}>
              <WarningIcon size={14} aria-hidden="true" style={{ marginRight: 6, verticalAlign: 'text-bottom' }} />
              <strong>Blueprint is still editable.</strong> Lock Blueprint to unlock drafting and export readiness checks.
            </div>
          )}

          <div className="flex gap-2 flex-wrap" style={{ marginBottom: '0.75rem' }}>
            {chapterProgress.totalPackets > 0 && <Badge label={`Chapter packets ${chapterProgress.totalPackets}`} variant="neutral" />}
            {chapterProgress.totalPackets > 0 && <Badge label={`Drafted chapters ${chapterProgress.draftedPackets}`} variant="neutral" />}
            {artifactTotals.locked > 0 && <Badge label={`Locked documents ${artifactTotals.locked}`} variant="neutral" />}
          </div>

          <div className="text-xs text-muted" style={{ marginBottom: '0.75rem' }}>
            <span data-testid="chapters-drafted-count">Drafted: {chapterProgress.totalPackets > 0 ? `${chapterProgress.draftedPackets}/${chapterProgress.totalPackets}` : '0'}</span>
            {' · '}
            <span data-testid="chapters-approved-count">Approved: {chapterProgress.approvedPackets}</span>
          </div>

          {blockerRows.length > 0 && (
            <div className="dashboard-alert dashboard-alert--error mb-2" data-testid="dashboard-blockers-structured">
              <ErrorIcon size={14} aria-hidden="true" style={{ marginRight: 6, verticalAlign: 'text-bottom' }} />
              <strong>Needs attention:</strong>
              <ul style={{ margin: '0.5rem 0 0 1.25rem' }}>
                {blockerRows.map((blocker, idx) => (
                  <li key={`${blocker.type}-${idx}`} style={{ marginBottom: '0.35rem' }}>
                    <span>{blocker.message} </span>
                    <span className="text-xs text-muted">(Owner: {blocker.owner})</span>
                    {' '}
                    <button type="button" className="btn btn-secondary" onClick={() => navigate(blocker.destination)}>{blocker.actionLabel}</button>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {advisoryCount > 0 && (
            <div className="dashboard-alert dashboard-alert--warning mb-2">
              <InfoIcon size={14} aria-hidden="true" style={{ marginRight: 6, verticalAlign: 'text-bottom' }} />
              <strong>Suggestions:</strong> {suggestion ?? 'Open the owning surface listed in Next step for project guidance.'}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
