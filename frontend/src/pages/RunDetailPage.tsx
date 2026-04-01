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
import { formatSeverity } from '../utils/displayLabels';
import { buildProjectPath } from '../utils/projectRoutes';

function statusVariant(status?: string) {
  switch (status) {
    case 'completed': case 'success': return 'success' as const;
    case 'running': return 'info' as const;
    case 'failed': case 'error': return 'error' as const;
    case 'pending': case 'waiting': return 'warning' as const;
    default: return 'neutral' as const;
  }
}

function formatDuration(value: unknown): string {
  if (value == null) return '—';
  if (typeof value === 'number') {
    if (value === 0) return '—';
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
  const { currentProjectId, currentProjectTitle, setCurrentProject } = useResolvedProject();

  const [now, setNow] = useState(() => Date.now());
  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['run', checkpointId],
    queryFn: () => getRunDetail(checkpointId!),
    enabled: !!checkpointId,
    refetchInterval: (query) => {
      const status = (query.state.data?.checkpoint?.['status'] as string) ?? '';
      return status === 'running' || status === 'pending' ? 5000 : false;
    },
  });

  useEffect(() => {
    if (!data?.project_id) return;
    setCurrentProject(data.project_id, data.project_title ?? data.project_id);
  }, [data?.project_id, data?.project_title, setCurrentProject]);

  useEffect(() => {
    const status = (data?.checkpoint?.['status'] as string | undefined) ?? '';
    const isActive = status === 'running' || status === 'pending';

    if (!isActive) {
      // Ensure "now" is up to date at least once when the status is terminal.
      setNow(Date.now());
      return;
    }

    const id = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(id);
  }, [data?.checkpoint?.['status']]);

  if (isLoading) return <LoadingSpinner message="Loading run details…" />;

  if (isError || !data) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load workflow detail"
        message="This workflow run is unavailable right now."
        detail="Retry to restore timeline, stage metrics, and produced documents."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  const checkpoint = data.checkpoint;
  const runProjectId = data.project_id ?? currentProjectId;
  const runProjectTitle = data.project_title ?? currentProjectTitle ?? runProjectId;
  const runStatus = (checkpoint['status'] as string) ?? 'unknown';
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

  return (
    <div>
      {/* Breadcrumb */}
      <div className="breadcrumb">
        <Link to={buildProjectPath('/runs', runProjectId)}>Workflow History</Link>
        <span className="breadcrumb-separator">/</span>
        <span>{checkpointId}</span>
      </div>

      {/* Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">Workflow Detail</h1>
          <p className="page-subtitle">
            {runProjectTitle
              ? `${runProjectTitle} — Follow this workflow session from launch through handoff`
              : 'Follow the progress of a single writing session from launch through handoff'}
          </p>
          <p className="text-xs text-muted text-mono">Run ID: {checkpointId}</p>
          <div className="flex items-center gap-3 mt-2">
            <Badge label={runStatus} variant={statusVariant(runStatus)} />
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
              Data may be stale. Refresh to fetch the latest stage activity.
            </p>
          )}
        </div>
        <div className="page-actions">
          <button className="btn btn-secondary" onClick={() => refetch()}>
            Refresh
          </button>
          <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/runs', runProjectId))}>
            ← Workflow History
          </button>
        </div>
      </div>

      <div className="mb-6">
        <Card title="Run Health Summary" subtitle="Current execution posture">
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
          <p className="text-xs text-muted" style={{ marginTop: 8 }}>
            Use this summary to decide whether to continue monitoring, open Writing Studio for fixes, or proceed to export checks.
          </p>
        </Card>
      </div>

      {/* Timeline */}
      {data.timeline.length > 0 && (
        <div className="mb-6">
          <Card title="Workflow Timeline" subtitle="Step-by-step progress">
            <div className="revision-timeline">
              {data.timeline.map((step, i) => {
                const stepName = (step['step'] as string) ?? (step['name'] as string);
                const stepKey = stepName ? `${stepName}-${i}` : `step-${i}`;
                const stepStatusRaw = String(step['status'] ?? '');
                const stepStatus = formatStatusLabel(step['status']);
                const stepDuration = formatDuration(step['duration_ms'] ?? step['duration']);
                const retries = typeof step['retries'] === 'number' ? `${step['retries']} retr${step['retries'] === 1 ? 'y' : 'ies'}` : '— retries';
                const noTimingOrRetry = stepDuration === '—' && retries === '— retries';
                return (
                <div key={stepKey} className="revision-item">
                  <span className="revision-dot" />
                  <div>
                    <div className="font-semibold text-sm">
                      {stepName ?? `Step ${i + 1}`}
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
          <Card title="Workflow Map" subtitle="Stage execution overview">
            <div className="graph-node-list">
              {data.graph.nodes.map((node: GraphNode, i: number) => (
                <div key={node.id}>
                  <div className="graph-node">
                    <Badge label={node.status} variant={statusVariant(node.status)} />
                    <div className="graph-node-info">
                      <div className="graph-node-label">{node.label}</div>
                      <div className="graph-node-meta">
                        Tokens: {typeof node.tokens === 'number' ? node.tokens.toLocaleString() : <span title="Unavailable">—</span>} · Cost: {typeof node.cost === 'number' ? `$${node.cost.toFixed(4)}` : <span title="Unavailable">—</span>} · Retries: {typeof node.retries === 'number' ? node.retries : <span title="Unavailable">—</span>}
                      </div>
                      {(node.status === 'running' || node.status === 'pending') && (
                        <div className="text-xs text-muted" style={{ marginTop: 2 }}>
                          ⏳ Waiting for {node.label} to complete…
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
          </Card>
        </div>
      )}

      <p className="text-xs text-muted" style={{ marginTop: 8 }}>
        Stage metrics display <strong>—</strong> when timing, token, retry, or cost data was not emitted by the runtime.
      </p>

      {/* Issues */}
      {data.issues.length > 0 && (
        <div className="mb-6">
          <Card title="Issues" subtitle={`${data.issues.length} issue${data.issues.length !== 1 ? 's' : ''} found`}>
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
        <Card title="Documents" subtitle="Produced by this workflow run">
          <div className="flex flex-col gap-2">
            {data.artifacts.map((artifactId: string) => (
              <Link
                key={artifactId}
                to={buildProjectPath(`/artifacts/${encodeURIComponent(artifactId)}`, runProjectId)}
                className="graph-node"
              >
                <span>📦</span>
                <span className="text-mono text-sm">{artifactId}</span>
              </Link>
            ))}
          </div>
        </Card>
      )}

      {/* Next actions for completed runs */}
      {runStatus === 'completed' && (
        <div className="mt-6">
          <Card title="What's Next?">
            <div className="flex gap-3 flex-wrap">
              <button className="btn btn-primary" onClick={() => navigate(buildProjectPath('/new-run', runProjectId, { run_id: checkpointId!, resume: 1 }))}>Resume Workflow</button>
              <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/workstation', runProjectId))}>Open in Writing Studio</button>
              <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/artifacts', runProjectId))}>Browse Documents</button>
              <button className="btn btn-secondary" onClick={() => navigate('/new-project')}>Start New Project</button>
            </div>
            <p className="text-xs text-muted" style={{ marginTop: 8 }}>
              Open in Writing Studio to review, edit, or approve your documents with Blueprint governance.
            </p>
          </Card>
        </div>
      )}
    </div>
  );
}
