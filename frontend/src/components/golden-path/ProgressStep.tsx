import type { GoldenPathPlanningSummary, RunDetail } from '../../types/api';

interface ProgressStepProps {
  runId: string;
  runDetail: RunDetail | undefined;
  isLoading: boolean;
  isError: boolean;
  onRetry: () => void;
}

/** Canonical pipeline stages in order. */
const PIPELINE_STAGES = [
  { key: 'input_normalization', label: 'Input Normalization', description: 'Preparing your seed input for the pipeline' },
  { key: 'concept_generation', label: 'Concept Generation', description: 'Creating multiple story concepts from your input' },
  { key: 'concept_evaluation', label: 'Concept Evaluation', description: 'Scoring and selecting the strongest concept' },
  { key: 'concept_greenlight', label: 'Concept Greenlight', description: 'Your chosen concept carries forward' },
  { key: 'spec_generation', label: 'Novel Spec', description: 'Building a detailed specification for your novel' },
  { key: 'spec_validation', label: 'Spec Validation', description: 'Validating the spec for completeness and consistency' },
  { key: 'spec_lock', label: 'Spec Lock', description: 'Locking the spec — no changes after this point' },
  { key: 'planning', label: 'Chapter Planning', description: 'Planning the structure and arc of each chapter' },
  { key: 'drafting', label: 'Drafting', description: 'Writing the full chapter drafts' },
  { key: 'continuity_update', label: 'Continuity Check', description: 'Checking for consistency across the manuscript' },
  { key: 'qa_evaluation', label: 'Quality Evaluation', description: 'Running quality assurance on the draft' },
  { key: 'revision', label: 'Revision', description: 'Applying structured fixes for any QA issues' },
  { key: 'export', label: 'Export', description: 'Packaging your finished novel for download' },
] as const;

type StageStatus = 'completed' | 'running' | 'upcoming' | 'failed';

function resolveStageStatuses(
  runDetail: RunDetail | undefined,
): { key: string; status: StageStatus }[] {
  if (!runDetail) {
    return PIPELINE_STAGES.map((s) => ({ key: s.key, status: 'upcoming' as StageStatus }));
  }

  // Try to match graph nodes to stages
  const nodeMap = new Map<string, string>();
  for (const node of runDetail.graph.nodes) {
    const normalizedLabel = node.label.toLowerCase().replace(/[\s_-]+/g, '_');
    nodeMap.set(normalizedLabel, node.status);
    // Also store by id if different from label
    const normalizedId = node.id.toLowerCase().replace(/[\s_-]+/g, '_');
    if (!nodeMap.has(normalizedId)) {
      nodeMap.set(normalizedId, node.status);
    }
  }

  // Try timeline steps too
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
    // Try to find a matching node
    const match = nodeMap.get(stage.key);
    if (match) {
      const s = match.toLowerCase();
      if (s === 'completed' || s === 'success') return { key: stage.key, status: 'completed' as StageStatus };
      if (s === 'running' || s === 'in_progress') {
        return { key: stage.key, status: 'running' };
      }
      if (s === 'failed' || s === 'error') return { key: stage.key, status: 'failed' };
    }

    // If overall run is completed, all stages are completed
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

export function ProgressStep({ runId, runDetail, isLoading, isError, onRetry }: ProgressStepProps) {
  const stageStatuses = resolveStageStatuses(runDetail);
  const overallStatus = (runDetail?.checkpoint['status'] as string) ?? 'unknown';
  const isRunning = overallStatus === 'running' || overallStatus === 'pending';
  const isCompleted = overallStatus === 'completed';
  const isFailed = overallStatus === 'failed';
  const planningSummary = (runDetail?.checkpoint['planning_summary'] as GoldenPathPlanningSummary | null | undefined) ?? null;

  const completedCount = stageStatuses.filter((s) => s.status === 'completed').length;
  const progressPercent = Math.round((completedCount / PIPELINE_STAGES.length) * 100);

  if (isError && !runDetail) {
    return (
      <div className="gp-progress">
        <div className="gp-progress-header">
          <h2 className="gp-progress-title">Run in Progress</h2>
          <p className="gp-progress-run-id">Run ID: <code>{runId}</code></p>
        </div>
        <div className="error-state">
          <div className="error-state-icon">⚠️</div>
          <p className="error-state-message">Unable to load run status. The run may still be starting up.</p>
          <button className="btn btn-secondary" onClick={onRetry}>Retry</button>
        </div>
      </div>
    );
  }

  return (
    <div className="gp-progress">
      <div className="gp-progress-header">
        <h2 className="gp-progress-title">
          {isCompleted ? '✅ Run Complete' : isFailed ? '❌ Run Failed' : '🔄 Writing in Progress…'}
        </h2>
        <p className="gp-progress-subtitle">
          {isCompleted
            ? 'All stages finished successfully. Your novel is ready to review.'
            : isFailed
              ? 'The run encountered an error. You can review what was completed below.'
              : 'NovelWriter is working through the pipeline. This page updates automatically.'}
        </p>
        <p className="gp-progress-run-id">Run ID: <code>{runId}</code></p>
      </div>

      {/* Progress bar */}
      <div className="gp-progress-bar-container">
        <div className="gp-progress-bar">
          <div
            className={`gp-progress-bar-fill ${isFailed ? 'gp-progress-bar-fill--error' : ''}`}
            style={{ width: `${progressPercent}%` }}
          />
        </div>
        <span className="gp-progress-bar-label">
          {completedCount} of {PIPELINE_STAGES.length} stages complete
        </span>
      </div>

      {/* Stage list */}
      <div className="gp-stages">
        {PIPELINE_STAGES.map((stage, i) => {
          const stageStatus = stageStatuses[i].status;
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
              </div>
              {stageStatus === 'running' && (
                <span className="gp-stage-active-indicator">Active</span>
              )}
            </div>
          );
        })}
      </div>

      {planningSummary && (
        <div className="gp-progress-planning card">
          <div className="card-header">
            <h3 className="card-title">Planning Output</h3>
            <p className="card-subtitle">
              {planningSummary.chapter_count} chapter{planningSummary.chapter_count === 1 ? '' : 's'} planned ·{' '}
              {(planningSummary.total_planned_words ?? 0).toLocaleString()} words targeted
            </p>
          </div>
          <div className="card-body">
            {planningSummary.arc_summary && <p>{planningSummary.arc_summary}</p>}
            <ul className="gp-result-artifact-list">
              {planningSummary.chapters.slice(0, 3).map((chapter) => (
                <li key={chapter.chapter_id}>
                  <strong>Chapter {chapter.chapter_number}: {chapter.title}</strong>
                  <div className="text-sm text-muted">{chapter.summary}</div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {isRunning && isLoading && (
        <p className="gp-progress-polling text-sm text-muted">Refreshing live stage status…</p>
      )}
    </div>
  );
}
