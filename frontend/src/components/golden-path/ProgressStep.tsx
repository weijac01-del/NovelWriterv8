import { useEffect, useMemo, useRef, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getWorkflowState } from '../../api/client';
import type { GoldenPathPlanningSummary, RunDetail, WorkflowState } from '../../types/api';

interface ProgressStepProps {
  runId: string;
  runDetail: RunDetail | undefined;
  isLoading: boolean;
  isError: boolean;
  onRetry: () => void;
  onSSEComplete?: (status: 'completed' | 'failed') => void;
}

/** Canonical workflow stages in order. */
const PIPELINE_STAGES = [
  { key: 'input_normalization', label: 'Project Intake', description: 'Preparing your story seed for the workflow' },
  { key: 'concept_generation', label: 'Concept Development', description: 'Creating multiple story concepts from your input' },
  { key: 'concept_evaluation', label: 'Concept Review', description: 'Scoring and selecting the strongest concept' },
  { key: 'concept_greenlight', label: 'Concept Selection', description: 'Your chosen concept carries forward' },
  { key: 'spec_generation', label: 'Novel Blueprint', description: 'Building a detailed blueprint for your novel' },
  { key: 'spec_validation', label: 'Blueprint Readiness Check', description: 'Checking the blueprint for completeness and consistency' },
  { key: 'spec_lock', label: 'Blueprint Lock', description: 'Locking the blueprint as the governing baseline for downstream work' },
  { key: 'planning', label: 'Planning Board', description: 'Planning the structure and arc of each chapter' },
  { key: 'drafting', label: 'Manuscript Draft', description: 'Writing the full chapter drafts' },
  { key: 'continuity_update', label: 'Continuity Check', description: 'Checking for consistency across the manuscript' },
  { key: 'qa_evaluation', label: 'Editorial Assessment', description: 'Running editorial quality checks on the draft' },
  { key: 'revision', label: 'Revision Plan', description: 'Preparing the revision plan for any editorial issues flagged' },
  { key: 'export', label: 'Export Package', description: 'Assembling your export package for download' },
] as const;

type StageStatus = 'completed' | 'running' | 'upcoming' | 'failed';

function resolveStageStatuses(
  runDetail: RunDetail | undefined,
): { key: string; status: StageStatus }[] {
  if (!runDetail) {
    return PIPELINE_STAGES.map((s) => ({ key: s.key, status: 'upcoming' as StageStatus }));
  }

  const nodeMap = new Map<string, string>();
  for (const node of runDetail.graph.nodes) {
    const normalizedLabel = node.label.toLowerCase().replace(/[\s_-]+/g, '_');
    nodeMap.set(normalizedLabel, node.status);
    const normalizedId = node.id.toLowerCase().replace(/[\s_-]+/g, '_');
    if (!nodeMap.has(normalizedId)) {
      nodeMap.set(normalizedId, node.status);
    }
  }

  for (const step of runDetail.timeline) {
    const stepName = ((step['step'] as string) ?? (step['name'] as string) ?? '').toLowerCase().replace(/[\s_-]+/g, '_');
    if (stepName && step['status']) {
      nodeMap.set(stepName, step['status'] as string);
    }
  }

  const overallStatus = (runDetail.checkpoint['status'] as string) ?? 'unknown';
  const isCompleted = overallStatus === 'completed';
  const isFailed = overallStatus === 'failed';

  const resolvedStatuses: { key: string; status: StageStatus }[] = PIPELINE_STAGES.map((stage) => {
    const match = nodeMap.get(stage.key);
    if (match) {
      const s = match.toLowerCase();
      if (s === 'completed' || s === 'success') return { key: stage.key, status: 'completed' as StageStatus };
      if (s === 'running' || s === 'in_progress') {
        return { key: stage.key, status: 'running' };
      }
      if (s === 'failed' || s === 'error') return { key: stage.key, status: 'failed' };
    }

    if (isCompleted) return { key: stage.key, status: 'completed' as StageStatus };

    return { key: stage.key, status: 'upcoming' as StageStatus };
  });

  const explicitRunningIndex = resolvedStatuses.findIndex((stage) => stage.status === 'running');
  if (explicitRunningIndex >= 0) {
    return resolvedStatuses;
  }

  if (isFailed) {
    const failedIndex = resolvedStatuses.findIndex((stage) => stage.status === 'upcoming');
    if (failedIndex >= 0) {
      resolvedStatuses[failedIndex] = { ...resolvedStatuses[failedIndex], status: 'failed' };
    }
    return resolvedStatuses;
  }

  if (overallStatus === 'running' || overallStatus === 'pending') {
    const firstUpcomingIndex = resolvedStatuses.findIndex((stage) => stage.status === 'upcoming');
    if (firstUpcomingIndex >= 0) {
      resolvedStatuses[firstUpcomingIndex] = { ...resolvedStatuses[firstUpcomingIndex], status: 'running' };
    }
  }

  return resolvedStatuses;
}

function stageIcon(status: StageStatus) {
  switch (status) {
    case 'completed': return '✓';
    case 'running': return '●';
    case 'failed': return '✕';
    case 'upcoming': return '○';
  }
}

function formatStageDuration(ms: number): string {
  if (ms < 1000) return `${Math.round(ms)}ms`;
  if (ms < 60_000) return `${(ms / 1000).toFixed(1)}s`;
  return `${(ms / 60_000).toFixed(1)}m`;
}

export function ProgressStep({ runId, runDetail, isLoading, isError, onRetry, onSSEComplete }: ProgressStepProps) {
  const [sseConnected, setSSEConnected] = useState(false);
  const workflowQuery = useQuery({
    queryKey: ['workflow-state', runId],
    queryFn: () => getWorkflowState(runId),
    refetchInterval: sseConnected ? 5000 : 1000,
  });
  const workflowState = workflowQuery.data as WorkflowState | undefined;
  const [streamedWorkflowState, setStreamedWorkflowState] = useState<WorkflowState | null>(null);

  useEffect(() => {
    setStreamedWorkflowState(null);
    setSSEConnected(false);
    const stream = new EventSource(`/api/golden-path/runs/${encodeURIComponent(runId)}/workflow-events`);
    stream.onopen = () => {
      setSSEConnected(true);
    };
    const onState = (event: MessageEvent) => {
      try {
        const payload = JSON.parse(event.data) as WorkflowState;
        setStreamedWorkflowState(payload);
        if (payload.status === 'completed' || payload.status === 'failed') {
          onSSEComplete?.(payload.status as 'completed' | 'failed');
          stream.close();
        }
      } catch {
        // ignore malformed SSE payloads and continue polling fallback
      }
    };
    const onEvent = (event: MessageEvent) => {
      try {
        const wrapper = JSON.parse(event.data) as { payload?: WorkflowState };
        if (wrapper.payload) {
          setStreamedWorkflowState(wrapper.payload);
          if (wrapper.payload.status === 'completed' || wrapper.payload.status === 'failed') {
            onSSEComplete?.(wrapper.payload.status as 'completed' | 'failed');
            stream.close();
          }
        }
      } catch {
        // ignore malformed SSE payloads and continue polling fallback
      }
    };
    stream.addEventListener('workflow_state', onState);
    stream.addEventListener('workflow_event', onEvent);
    stream.onerror = () => {
      setSSEConnected(false);
      stream.close();
    };
    return () => {
      stream.removeEventListener('workflow_state', onState);
      stream.removeEventListener('workflow_event', onEvent);
      stream.close();
    };
  }, [runId, onSSEComplete]);

  const effectiveWorkflowState = useMemo(
    () => streamedWorkflowState ?? workflowState,
    [streamedWorkflowState, workflowState],
  );
  const stageStatuses = resolveStageStatuses(runDetail);
  const overallStatus = (runDetail?.checkpoint['status'] as string) ?? 'unknown';
  const isRunning = overallStatus === 'running' || overallStatus === 'pending';
  const isCompleted = overallStatus === 'completed';
  const isFailed = overallStatus === 'failed';
  const planningSummary = (runDetail?.checkpoint['planning_summary'] as GoldenPathPlanningSummary | null | undefined) ?? null;

  const completedCount = effectiveWorkflowState?.stage_completion.completed ?? stageStatuses.filter((s) => s.status === 'completed').length;
  const totalCount = effectiveWorkflowState?.stage_completion.total ?? PIPELINE_STAGES.length;
  const progressPercent = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;

  const stageDurationMap = useMemo(() => {
    const map = new Map<string, number>();
    if (!runDetail) return map;
    for (const step of runDetail.timeline) {
      const key = ((step['step'] as string) ?? (step['name'] as string) ?? '').toLowerCase().replace(/[\s_-]+/g, '_');
      const dur = step['duration_ms'] as number | undefined;
      if (key && dur && dur > 0) map.set(key, dur);
    }
    for (const node of runDetail.graph.nodes) {
      const key = node.id.toLowerCase().replace(/[\s_-]+/g, '_');
      if (!map.has(key)) {
        const dur = (node as Record<string, unknown>)['duration_ms'] as number | undefined;
        if (dur && dur > 0) map.set(key, dur);
      }
    }
    return map;
  }, [runDetail]);

  const [elapsedMs, setElapsedMs] = useState(0);
  const runningStartRef = useRef(0);
  const currentRunningKey = stageStatuses.find((s) => s.status === 'running')?.key;

  useEffect(() => {
    runningStartRef.current = Date.now();
    setElapsedMs(0);
    if (!currentRunningKey) return;
    const id = setInterval(() => {
      setElapsedMs(Date.now() - runningStartRef.current);
    }, 1000);
    return () => clearInterval(id);
  }, [currentRunningKey]);

  if (isError && !runDetail) {
    return (
      <div className="gp-progress">
        <div className="gp-progress-header">
          <h2 className="gp-progress-title">Workflow in Progress</h2>
          <p className="gp-progress-run-id">Workflow ID: <code>{runId}</code></p>
        </div>
        <div className="error-state">
          <div className="error-state-icon">⚠️</div>
          <p className="error-state-message">Unable to load workflow status. The workflow may still be starting up.</p>
          <button className="btn btn-secondary" onClick={onRetry}>Retry</button>
        </div>
      </div>
    );
  }

  return (
    <div className="gp-progress">
      <div className="gp-progress-header">
        <h2 className="gp-progress-title">
          {isCompleted ? '✅ Workflow Complete' : isFailed ? '❌ Workflow Failed' : '🔄 Manuscript in Progress…'}
        </h2>
        <p className="gp-progress-subtitle">
          {isCompleted
            ? 'All workflow stages finished successfully. Your project files are ready to review.'
            : isFailed
              ? 'The workflow encountered an error. You can review what was completed below.'
              : 'NovelWriter is working through the workflow stages. This page updates automatically.'}
        </p>
        <p className="gp-progress-run-id">Workflow ID: <code>{runId}</code></p>
      </div>

      {totalCount > 0 && (
        <div className="gp-progress-bar-container">
          <div className="gp-progress-bar">
            <div
              className={`gp-progress-bar-fill ${isFailed ? 'gp-progress-bar-fill--error' : ''}`}
              style={{ width: `${progressPercent}%` }}
            />
          </div>
          <span className="gp-progress-bar-label">
            {completedCount} of {totalCount} workflow stages complete
          </span>
        </div>
      )}

      {/* Live Activity Ticker */}
      {isRunning && currentRunningKey && (
        <div className="gp-progress-live-ticker bg-blue-50 border border-blue-200 p-4 rounded-md mb-6 flex items-center gap-4 shadow-sm">
          <div className="gp-spinner text-blue-600">
            <span className="animate-spin inline-block">⚙️</span>
          </div>
          <div>
            <h4 className="text-sm font-bold text-blue-900 uppercase tracking-wider">Active Stage</h4>
            <p className="text-blue-800 font-medium text-lg">
              {PIPELINE_STAGES.find(s => s.key === currentRunningKey)?.label || 'Processing...'}
            </p>
            <p className="text-sm text-blue-700 mt-0.5">
              {PIPELINE_STAGES.find(s => s.key === currentRunningKey)?.description || ''}
            </p>
            {elapsedMs > 0 && (
              <p className="text-xs text-blue-600 mt-1 font-mono">Time elapsed: {formatStageDuration(elapsedMs)}</p>
            )}
          </div>
        </div>
      )}

      {/* Stage list */}
      <div className="gp-stages">
        {PIPELINE_STAGES.map((stage, i) => {
          const stageStatus = stageStatuses[i].status;
          const duration = stageDurationMap.get(stage.key);
          return (
            <div key={stage.key} className={`gp-stage gp-stage--${stageStatus}`}>
              <div className={`gp-stage-icon gp-stage-icon--${stageStatus}`}>
                {stageStatus === 'running' ? (
                  <span className="gp-stage-spinner" />
                ) : (
                  stageIcon(stageStatus)
                )}
              </div>
              <div className="gp-stage-content">
                <div className="gp-stage-label">{stage.label}</div>
                <div className="gp-stage-description">{stage.description}</div>
                {stageStatus === 'completed' && duration != null && (
                  <div className="text-xs text-muted">{formatStageDuration(duration)}</div>
                )}
                {stageStatus === 'running' && elapsedMs > 0 && (
                  <div className="text-xs text-muted">Elapsed: {formatStageDuration(elapsedMs)}</div>
                )}
              </div>
              {stageStatus === 'running' && (
                <span className="gp-stage-active-indicator">Active</span>
              )}
            </div>
          );
        })}
      </div>

      {planningSummary && (
        <div className="gp-progress-planning card mt-6 border-blue-500 shadow-md">
          <div className="card-header bg-blue-50/50">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="card-title text-blue-900">Planning Output Ready</h3>
                <p className="card-subtitle text-blue-700 mt-1">
                  Drafting is now proceeding based on these approved plans.
                </p>
              </div>
              <span className="gp-status-badge gp-status-badge--success">Planning Complete</span>
            </div>
            <p className="card-subtitle mt-3">
              {planningSummary.chapter_count} chapter{planningSummary.chapter_count === 1 ? '' : 's'} planned ·{' '}
              {(planningSummary.total_planned_words ?? 0).toLocaleString()} words targeted
            </p>
          </div>
          <div className="card-body">
            {planningSummary.arc_summary && <p className="mb-4 text-slate-700">{planningSummary.arc_summary}</p>}
            <ul className="gp-result-artifact-list">
              {planningSummary.chapters.slice(0, 3).map((chapter) => (
                <li key={chapter.chapter_id} className="bg-white p-3 rounded border border-slate-200">
                  <strong className="text-slate-900">Chapter {chapter.chapter_number}: {chapter.title}</strong>
                  <div className="text-sm text-slate-600 mt-1">{chapter.summary}</div>
                </li>
              ))}
            </ul>
            <div className="mt-4">
              <Link className="btn btn-secondary" to={`/workstation?artifact_id=${encodeURIComponent(runDetail?.artifacts?.find(a => a.startsWith('SPEC-')) || 'SPEC-000001')}&tab=planning`}>
                Open Planning Board in Writing Studio
              </Link>
            </div>
          </div>
        </div>
      )}

      {effectiveWorkflowState?.warnings?.length ? (
        <div className="card mt-4">
          <div className="card-header"><h3 className="card-title">Review Notes</h3></div>
          <div className="card-body">
            <ul className="gp-result-artifact-list">
              {effectiveWorkflowState.warnings.map((warning) => <li key={warning}>{warning}</li>)}
            </ul>
            <p className="text-sm text-muted">Next action: {effectiveWorkflowState.next_required_action}</p>
          </div>
        </div>
      ) : null}

      {isRunning && isLoading && (
        <p className="gp-progress-polling text-sm text-muted">Refreshing live stage status…</p>
      )}
    </div>
  );
}
