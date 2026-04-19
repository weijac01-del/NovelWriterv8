import { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getRunDetail } from '../api/client';
import { Card } from '../components/shared/Card';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import type { GraphNode, Issue } from '../types/api';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { formatSeverity, formatStageLabel, formatWorkflowStatus, workflowStatusVariant } from '../utils/displayLabels';
import { buildProjectPath } from '../utils/projectRoutes';


function formatDuration(value: unknown): string {
  if (value == null) return '—';
  if (typeof value === 'number') {
    if (value === 0) return '0ms';
    if (value < 1000) return `${Math.round(value)}ms`;
    if (value < 60_000) return `${(value / 1000).toFixed(1)}s`;
    return `${(value / 60_000).toFixed(1)}m`;
  }
  const s = String(value);
  return s && s !== '0' ? s : '—';
}

function formatStatusLabel(value: unknown): string {
  if (value == null) return '';
  const s = String(value);
  // Backend sends numeric 0 or boolean false for non-started steps; treat as empty
  if (!s || s === '0' || s === 'false') return '';
  return s.charAt(0).toUpperCase() + s.slice(1);
}

function resolveRunStatus(checkpoint: Record<string, unknown>): string {
  const directStatus = checkpoint['status'];
  if (typeof directStatus === 'string' && directStatus.trim().length > 0) return directStatus;
  const graphState = checkpoint['graph_state'];
  if (graphState && typeof graphState === 'object') {
    const nestedStatus = (graphState as Record<string, unknown>)['status'];
    if (typeof nestedStatus === 'string' && nestedStatus.trim().length > 0) return nestedStatus;
  }
  return 'unknown';
}

function formatStepLabel(stepName: string | null | undefined, fallbackIndex: number): string {
  if (!stepName) return `Step ${fallbackIndex + 1}`;
  const formatted = formatStageLabel(stepName);
  if (formatted !== 'Workflow stage unavailable') return formatted;
  return stepName
    .split(/[_-\s]+/g)
    .filter(Boolean)
    .map((token) => token.charAt(0).toUpperCase() + token.slice(1))
    .join(' ');
}

function getStepKey(step: Record<string, unknown>, fallbackIndex: number): string {
  const rawStep = step['step'] ?? step['step_id'] ?? step['stage'] ?? step['name'];
  return typeof rawStep === 'string' && rawStep.trim().length > 0 ? rawStep : `step-${fallbackIndex}`;
}

function buildRunArtifactLabels(checkpoint: Record<string, unknown>) {
  const labels = new Map<string, string>();
  const chapterCounters = new Map<string, number>();
  const stepRecords = Array.isArray(checkpoint['step_records'])
    ? checkpoint['step_records'] as Array<Record<string, unknown>>
    : [];

  stepRecords.forEach((record) => {
    const stage = typeof record.stage === 'string' ? record.stage : '';
    const artifactIds = Array.isArray(record.artifact_ids) ? record.artifact_ids.filter((value): value is string => typeof value === 'string') : [];

    artifactIds.forEach((artifactId, index) => {
      let label = artifactId;
      switch (stage) {
        case 'research':
          label = artifactId.startsWith('RSH-') ? 'Research Packet' : artifactId.startsWith('BRIEF-') ? 'Project Brief' : 'Research Document';
          break;
        case 'concept':
          label = artifactId.startsWith('GRN-') ? 'Greenlight Record' : `Story Concept ${index + 1}`;
          break;
        case 'spec':
          label = 'Blueprint';
          break;
        case 'lock':
          label = 'Blueprint Lock Record';
          break;
        case 'planning':
          if (artifactId.startsWith('STRUCT-')) label = 'Story Structure';
          else if (artifactId.startsWith('SCENES-')) label = 'Chapter Spine';
          else if (artifactId.startsWith('CHARMAP-')) label = 'Character Map';
          else if (artifactId.startsWith('RELMAP-')) label = 'Relationship Map';
          else if (artifactId.startsWith('WORLD-')) label = 'World Rules';
          else if (artifactId.startsWith('NOTES-')) label = 'Planning Notes';
          else label = 'Planning Checkpoint Record';
          break;
        case 'drafting': {
          const currentCount = (chapterCounters.get(stage) ?? 0) + 1;
          chapterCounters.set(stage, currentCount);
          label = `Chapter ${currentCount} Draft`;
          break;
        }
        case 'continuity_update':
          label = 'Continuity Checkpoint Record';
          break;
        case 'qa_evaluation':
          label = 'Editorial Checkpoint Record';
          break;
        case 'revision':
          label = artifactId.startsWith('ED') ? 'Editorial Brief' : 'Revision Checkpoint Record';
          break;
        case 'export':
          label = 'Export Checkpoint Record';
          break;
        default:
          break;
      }
      labels.set(artifactId, label);
    });
  });

  return labels;
}

function severityVariant(severity: string) {
  switch (severity) {
    case 'error': case 'critical': return 'error' as const;
    case 'warning': return 'warning' as const;
    case 'info': return 'info' as const;
    default: return 'neutral' as const;
  }
}

function summarizeRun(
  timeline: Record<string, unknown>[],
  issuesCount: number,
): { completed: number; running: number; pending: number; failed: number; total: number; issues: number } {
  let completed = 0;
  let running = 0;
  let pending = 0;
  let failed = 0;
  timeline.forEach((step) => {
    const status = String(step.status ?? '').toLowerCase();
    if (status === 'completed' || status === 'success') completed += 1;
    else if (status === 'running') running += 1;
    else if (status === 'pending' || status === 'waiting') pending += 1;
    else if (status === 'failed' || status === 'error') failed += 1;
  });
  return {
    completed,
    running,
    pending,
    failed,
    total: timeline.length,
    issues: issuesCount,
  };
}

export function RunDetailPage() {
  const { checkpointId } = useParams<{ checkpointId: string }>();
  const navigate = useNavigate();
  const { currentProjectTitle, setCurrentProject } = useResolvedProject();

  const [now, setNow] = useState(() => Date.now());
  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['run', checkpointId],
    queryFn: () => getRunDetail(checkpointId!),
    enabled: !!checkpointId,
    refetchInterval: (query) => {
      const status = query.state.data?.checkpoint
        ? resolveRunStatus(query.state.data.checkpoint)
        : '';
      return status === 'running' || status === 'pending' ? 5000 : false;
    },
  });

  const projectId = data?.project_id ?? (data?.checkpoint?.['project_id'] as string | undefined) ?? null;
  const projectTitle = data?.project_title ?? (data?.checkpoint?.['project_title'] as string | undefined) ?? null;

  useEffect(() => {
    if (!projectId) return;
    setCurrentProject(projectId, projectTitle ?? projectId);
  }, [projectId, projectTitle, setCurrentProject]);

  const checkpointStatus = data?.checkpoint ? resolveRunStatus(data.checkpoint) : '';

  useEffect(() => {
    const isActive = checkpointStatus === 'running' || checkpointStatus === 'pending';
    if (!isActive) return;

    const id = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(id);
  }, [checkpointStatus]);

  if (isLoading) return <LoadingSpinner message="Loading workflow detail…" />;

  if (isError || !data) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load workflow detail"
        message="This workflow is unavailable right now."
        detail="Retry to restore timeline, stage metrics, and produced documents."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  const checkpoint = data.checkpoint;
  const runProjectId = data.project_id ?? (checkpoint['project_id'] as string | undefined) ?? null;
  const runProjectTitle = data.project_title
    ?? (checkpoint['project_title'] as string | undefined)
    ?? (runProjectId ? currentProjectTitle : null)
    ?? runProjectId;
  const runStatus = resolveRunStatus(checkpoint);
  const startedAt = checkpoint['created_at'] ? new Date(checkpoint['created_at'] as string).getTime() : null;
  const elapsedTime = (() => {
    if (!startedAt) return null;
    const elapsedMs = Math.max(0, now - startedAt);
    const mins = Math.floor(elapsedMs / 60_000);
    const secs = Math.floor((elapsedMs % 60_000) / 1000);
    return `${mins}m ${secs.toString().padStart(2, '0')}s`;
  })();
  const updatedAt = checkpoint['updated_at'] ? new Date(checkpoint['updated_at'] as string) : null;
  const isActive = runStatus === 'running' || runStatus === 'pending';
  const stale = isActive && updatedAt ? (now - updatedAt.getTime()) > 45_000 : false;
  const runSummary = summarizeRun(data.timeline, data.issues.length);
  const runArtifactLabels = buildRunArtifactLabels(checkpoint);
  const writerSummary = (() => {
    if (runStatus === 'completed') {
      return 'This guided session finished. Review what it produced, then continue your real editing in Blueprint, Planning Studio, or Writing Studio.';
    }
    if (runStatus === 'failed') {
      return 'This guided session stopped early. Use the summary below to see what completed and what still needs attention.';
    }
    return 'This guided session is still moving. Use this page to see progress, then return to the main writing surfaces when you are ready.';
  })();

  return (
    <div>
      {/* Breadcrumb */}
      <div className="breadcrumb">
        <Link to={buildProjectPath('/runs', runProjectId)}>Guided Workflow</Link>
        <span className="breadcrumb-separator">/</span>
        <span>{checkpointId}</span>
      </div>

      {/* Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Guided session summary</h1>
          <p className="page-subtitle">
            {runProjectTitle
              ? `${runProjectTitle} — See what this guided pass completed and where to continue next`
              : 'See what this guided pass completed and where to continue next'}
          </p>
          <p className="text-xs text-muted text-mono">Session reference: {checkpointId}</p>
          <div className="flex items-center gap-3 mt-2">
            <Badge label={formatWorkflowStatus(runStatus)} variant={workflowStatusVariant(runStatus)} />
            {checkpoint['created_at'] ? (
              <span className="text-sm text-muted">
                {new Date(checkpoint['created_at'] as string).toLocaleString()}
              </span>
            ) : null}
            {elapsedTime && (runStatus === 'running' || runStatus === 'pending') && (
              <span className="text-sm text-muted" role="status">
                Elapsed: {elapsedTime}
              </span>
            )}
          </div>
          {updatedAt && (
            <p className="text-xs text-muted">
              Last updated: {updatedAt.toLocaleString()}
              {isActive && ' · Refreshing every 5 seconds'}
            </p>
          )}
          {stale && (
            <p className="text-xs" style={{ color: '#92400e' }}>
              This summary may be stale. Refresh to pull the latest guided progress.
            </p>
          )}
        </div>
        <div className="page-actions">
          <button className="btn btn-secondary" onClick={() => refetch()}>
            Refresh summary
          </button>
          <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/runs', runProjectId))}>
            ← Guided Workflow
          </button>
        </div>
      </div>

      <div className="mb-6">
        <Card title="Guided session checkpoint summary" subtitle="Writer-facing summary">
          <div className="flex flex-wrap gap-2">
            <Badge label={`Completed: ${runSummary.completed}/${runSummary.total}`} variant="success" />
            <Badge label={`Running: ${runSummary.running}`} variant="info" />
            <Badge label={`Pending: ${runSummary.pending}`} variant="warning" />
            {runSummary.failed > 0 && <Badge label={`Failed: ${runSummary.failed}`} variant="error" />}
            <Badge
              label={`Editorial Issues: ${runSummary.issues}`}
              variant={runSummary.issues > 0 ? 'warning' : 'success'}
            />
          </div>
          <p className="text-sm text-muted" style={{ marginTop: 8 }}>
            {writerSummary}
          </p>
        </Card>
      </div>

      {runProjectId && (
        <div className="mb-6">
          <Card title="Continue in the owner surfaces" subtitle="Use this page as a checkpoint, not a workspace">
            <p className="text-sm text-muted" style={{ marginBottom: 12 }}>
              Blueprint, Planning Studio, and Writing Studio remain the places to keep shaping the project.
            </p>
            <div className="flex gap-3 flex-wrap">
              <Link className="btn btn-primary" to={buildProjectPath('/workstation', runProjectId)}>
                Open Writing Studio
              </Link>
              <Link className="btn btn-secondary" to={buildProjectPath('/planning', runProjectId)}>
                Open Planning Studio
              </Link>
              <Link className="btn btn-secondary" to={buildProjectPath('/blueprint', runProjectId)}>
                Open Blueprint
              </Link>
            </div>
          </Card>
        </div>
      )}

      {/* Timeline */}
      {data.timeline.length > 0 && (
        <div className="mb-6">
          <Card title="Guided checkpoint recap" subtitle="What this session observed and completed">
            <div className="revision-timeline">
              {data.timeline.map((step, i) => {
                const stepName = getStepKey(step, i);
                const stepKey = stepName ? `${stepName}-${i}` : `step-${i}`;
                const stepStatusRaw = String(step['status'] ?? '');
                const stepStatus = formatStatusLabel(step['status']);
                const stepDuration = formatDuration(step['duration_ms'] ?? step['duration']);
                const retries = typeof step['retries'] === 'number' ? `${step['retries']} retr${step['retries'] === 1 ? 'y' : 'ies'}` : '—';
                const noTimingOrRetry = stepDuration === '—' && retries === '—';
                return (
                  <div key={stepKey} className="revision-item">
                    <span className="revision-dot" />
                    <div>
                      <div className="font-semibold text-sm">
                        {formatStepLabel(stepName, i)}
                      </div>
                      {stepStatus && noTimingOrRetry && (
                        <div className="text-xs text-muted">{stepStatusRaw || stepStatus}</div>
                      )}
                      {!noTimingOrRetry && (
                        <div className="text-xs text-muted">
                          {[stepStatus, stepDuration, retries].filter(Boolean).join(' · ')}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>
        </div>
      )}

      {/* Graph visualization */}
      {data.graph.nodes.length > 0 && (
        <div className="mb-6">
          <Card title="Advanced session diagnostics" subtitle="Internal detail for troubleshooting only">
            <details>
              <summary className="text-sm font-semibold" style={{ cursor: 'pointer', marginBottom: 12 }}>
                Show internal runtime details
              </summary>
              <div className="graph-node-list">
                {data.graph.nodes.map((node: GraphNode, i: number) => (
                  <div key={node.id}>
                    <div className="graph-node">
                      <Badge label={formatWorkflowStatus(node.status)} variant={workflowStatusVariant(node.status)} />
                      <div className="graph-node-info">
                        <div className="graph-node-label">{formatStepLabel(node.id || node.label, i)}</div>
                        <div className="graph-node-meta">
                          Tokens: {typeof node.tokens === 'number' ? node.tokens.toLocaleString() : <span title="Unavailable">—</span>} · Cost: {typeof node.cost === 'number' ? `$${node.cost.toFixed(4)}` : <span title="Unavailable">—</span>} · Retries: {typeof node.retries === 'number' ? node.retries : <span title="Unavailable">—</span>}
                        </div>
                        {(node.status === 'running' || node.status === 'pending') && (
                          <div className="text-xs text-muted" style={{ marginTop: 2 }}>
                            ⏳ Waiting for {formatStepLabel(node.id || node.label, i)} to complete…
                          </div>
                        )}
                      </div>
                    </div>
                    {i < data.graph.nodes.length - 1 && (
                      <div className="graph-node-connector">↓</div>
                    )}
                  </div>
                ))}
              </div>
              <p className="text-xs text-muted" style={{ marginTop: 8 }}>
                Internal metrics display <strong>—</strong> when timing, token, retry, or cost data was not emitted by the runtime.
              </p>
            </details>
          </Card>
        </div>
      )}

      {/* Issues */}
      {data.issues.length > 0 && (
        <div className="mb-6">
          <Card title="Needs review" subtitle={`${data.issues.length} issue${data.issues.length !== 1 ? 's' : ''} found`}>
            <div className="flex flex-col gap-2">
              {data.issues.map((issue: Issue) => (
                <div key={issue.id} className="flex items-center gap-3">
                  <Badge label={formatSeverity(issue.severity)} variant={severityVariant(issue.severity)} />
                  <span className="text-sm">{issue.description}</span>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}

      {/* Documents */}
      {data.artifacts.length > 0 && (
        <Card title="Checkpoint records from this session" subtitle="Reference outputs from the guided pass">
          <div className="flex flex-col gap-2">
            {data.artifacts.map((artifactId: string) => (
              <Link
                key={artifactId}
                to={buildProjectPath(`/artifacts/${encodeURIComponent(artifactId)}`, runProjectId)}
                className="graph-node"
              >
                <span>📄</span>
                <span className="text-sm">{runArtifactLabels.get(artifactId) ?? artifactId}</span>
              </Link>
            ))}
          </div>
        </Card>
      )}

      {/* Next actions for completed runs */}
      {runStatus === 'completed' && (
        <div className="mt-6">
          <Card title="What to do next">
            <div className="flex gap-3 flex-wrap">
              {runProjectId && (
                <>
                  <button className="btn btn-primary" onClick={() => navigate(buildProjectPath('/workstation', runProjectId))}>Continue in Writing Studio</button>
                  <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/planning', runProjectId))}>Open Planning Studio</button>
                  <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/blueprint', runProjectId))}>Review Blueprint</button>
                  <Link className="btn btn-secondary" to={buildProjectPath('/artifacts', runProjectId)}>
                    Browse session documents
                  </Link>
                </>
              )}
            </div>
            {!runProjectId && (
              <p className="text-sm text-muted" style={{ marginTop: 12 }}>
                Session documents are only available from a project-linked guided session.
              </p>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}
