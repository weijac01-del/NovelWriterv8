import { useEffect, useMemo } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { getWorkflowState } from '../../api/client';
import type { GoldenPathPlanningSummary, RunDetail, WorkflowState } from '../../types/api';
import { PlanningView } from './PlanningView';
import ModeIndicator from '../shared/ModeIndicator';
import ModeAwareGuidance from '../shared/ModeAwareGuidance';
import { useModeStore } from '../../store/modeStore';

interface ProgressStepProps {
  runId: string;
  runDetail: RunDetail | undefined;
  isLoading: boolean;
  isError: boolean;
  onRetry: () => void;
  onSSEComplete?: (status: 'completed' | 'failed') => void;
}

const PIPELINE_STAGES = [
  { key: 'input_normalization', label: 'Project Intake', description: 'Turning your notes into a workable story brief' },
  { key: 'concept_generation', label: 'Concept Development', description: 'Exploring promising directions for the project' },
  { key: 'concept_evaluation', label: 'Concept Review', description: 'Comparing the options and recommending a lead concept' },
  { key: 'concept_greenlight', label: 'Concept Selection', description: 'Carrying your chosen concept forward into Blueprint work' },
  { key: 'spec_generation', label: 'Novel Blueprint', description: 'Building the governed story foundation for the project' },
  { key: 'spec_validation', label: 'Blueprint Readiness Check', description: 'Checking that the Blueprint is ready before drafting begins' },
  { key: 'spec_lock', label: 'Blueprint Lock', description: 'Confirming the Blueprint so planning and drafting can continue' },
  { key: 'planning', label: 'Planning Studio', description: 'Preparing chapter packets and supporting planning materials' },
  { key: 'drafting', label: 'Manuscript Draft', description: 'Writing the guided chapter draft set' },
  { key: 'continuity_update', label: 'Continuity Check', description: 'Updating the continuity record for story consistency' },
  { key: 'qa_evaluation', label: 'Editorial Assessment', description: 'Reviewing the draft for editorial issues and readiness' },
  { key: 'revision', label: 'Revision Plan', description: 'Preparing next-step revision guidance when needed' },
  { key: 'export', label: 'Export Package', description: 'Preparing the project package for handoff or download' },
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
  const queryClient = useQueryClient();
  const setMode = useModeStore((s) => s.setMode);
  const workflowQuery = useQuery({
    queryKey: ['workflow-state', runId],
    queryFn: () => getWorkflowState(runId),
    refetchInterval: 1000,
  });
  const workflowState = workflowQuery.data as WorkflowState | undefined;

  useEffect(() => {
    const stream = new EventSource(`/api/golden-path/runs/${encodeURIComponent(runId)}/workflow-events`);
    stream.onopen = () => undefined;
    const onState = (event: MessageEvent) => {
      try {
        const payload = JSON.parse(event.data) as WorkflowState;
        queryClient.setQueryData(['workflow-state', runId], payload);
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
          queryClient.setQueryData(['workflow-state', runId], wrapper.payload);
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
      stream.close();
    };
    return () => {
      stream.removeEventListener('workflow_state', onState);
      stream.removeEventListener('workflow_event', onEvent);
      stream.close();
    };
  }, [onSSEComplete, queryClient, runId]);

  useEffect(() => {
    setMode(runDetail?.spec_summary?.workflow_mode ?? null);
  }, [runDetail?.spec_summary?.workflow_mode, setMode]);

  const effectiveWorkflowState = workflowState;
  const stageStatuses = resolveStageStatuses(runDetail);
  const overallStatus = (runDetail?.checkpoint['status'] as string) ?? 'unknown';
  const isRunning = overallStatus === 'running' || overallStatus === 'pending';
  const isCompleted = overallStatus === 'completed';
  const isFailed = overallStatus === 'failed';
  const planningSummary = (runDetail?.checkpoint['planning_summary'] as GoldenPathPlanningSummary | null | undefined) ?? null;
  const projectId = (runDetail?.checkpoint['project_id'] as string | undefined) ?? null;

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
        const dur = node.duration_ms;
        if (dur && dur > 0) map.set(key, dur);
      }
    }
    return map;
  }, [runDetail]);

  if (isError && !runDetail) {
    return (
      <div className="gp-progress">
        <div className="gp-progress-header">
          <h2 className="gp-progress-title">Workflow in Progress</h2>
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
            {isCompleted ? '✅ Guided progression complete' : isFailed ? '⚠️ Guided progression needs attention' : '🔄 Running guided progression…'}
          </h2>
          <ModeIndicator compact />
          <p className="gp-progress-subtitle">
            {isCompleted
              ? 'The guided pass finished. Use this status summary to route into Blueprint, Planning Studio, and Writing Studio.'
              : isFailed
                ? 'The guided pass stopped early. Review completed work below, then continue in Blueprint, Planning Studio, or Writing Studio.'
                : 'NovelWriter is evaluating guided checkpoints for this project. This page updates automatically.'}
          </p>
          <ModeAwareGuidance />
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
            {completedCount} of {totalCount} guided steps complete
          </span>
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
                {stageStatus === 'running' && (
                  <div className="text-xs text-muted">Working now</div>
                )}
              </div>
              {stageStatus === 'running' && (
                <span className="gp-stage-active-indicator">Current</span>
              )}
            </div>
          );
        })}
      </div>

      {planningSummary && (
        <div className="gp-progress-planning card">
          <div className="card-header">
            <h3 className="card-title">Planning Output Ready</h3>
            <p className="card-subtitle">
              Planning support is ready. Continue actual planning edits in Planning Studio.{' '}
              {planningSummary.chapter_count} chapter{planningSummary.chapter_count === 1 ? '' : 's'} planned ·{' '}
              {planningSummary.total_planned_words != null ? planningSummary.total_planned_words.toLocaleString() : '—'} words targeted
            </p>
          </div>
          <div className="card-body">
            <PlanningView
              planningSummary={planningSummary}
              projectId={projectId}
              compact
            />
          </div>
        </div>
      )}

      {effectiveWorkflowState?.warnings?.length ? (
        <div className="card mt-4">
          <div className="card-header"><h3 className="card-title">Notes to review</h3></div>
          <div className="card-body">
            <ul className="gp-result-artifact-list">
              {effectiveWorkflowState.warnings.map((warning) => <li key={warning}>{warning}</li>)}
            </ul>
            <p className="text-sm text-muted">Recommended next step: {effectiveWorkflowState.next_required_action}</p>
          </div>
        </div>
      ) : null}

      {isRunning && isLoading && (
        <p className="gp-progress-polling text-sm text-muted">Refreshing project progress…</p>
      )}
    </div>
  );
}
