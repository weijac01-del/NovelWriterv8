import { useState, useCallback, useEffect } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useSearchParams } from 'react-router-dom';
import { createGoldenPathRun, getGoldenPathRun, greenlightGoldenPathConcept, lockAndContinueGoldenPath } from '../api/client';
import { useAppStore } from '../store/appStore';
import { StepIndicator } from '../components/golden-path/StepIndicator';
import { LaunchStep } from '../components/golden-path/LaunchStep';
import type { LaunchInput } from '../components/golden-path/LaunchStep';
import { ProgressStep } from '../components/golden-path/ProgressStep';
import { ResultsStep } from '../components/golden-path/ResultsStep';
import { ConceptSelectionStep } from '../components/golden-path/ConceptSelectionStep';
import { SpecReviewStep } from '../components/golden-path/SpecReviewStep';
import type { GoldenPathStep } from '../components/golden-path/StepIndicator';
import type { GoldenPathRunDetail, RunDetail } from '../types/api';

const POLL_INTERVAL_MS = 1500;

export function buildSeedIdea(input: LaunchInput): string {
  const seedParts = [
    input.seed.trim(),
    input.themes.trim(),
    input.genre.trim(),
    input.projectName.trim(),
  ].filter(Boolean);
  return seedParts.join('. ') || `${input.projectName.trim()} novel premise.`;
}

export function sessionToRunDetail(session: GoldenPathRunDetail | null): RunDetail | undefined {
  if (!session) return undefined;

  function mapStageStatus(status: string): string {
    return status === 'success' ? 'completed' : status;
  }

  return {
    checkpoint: {
      status:
        session.status === 'completed'
          ? 'completed'
          : session.status === 'failed'
            ? 'failed'
            : 'running',
      spec_locked: session.spec_locked ?? false,
      revision_applied: session.revision_applied ?? false,
      planning_summary: session.planning_summary ?? null,
      qa_passed: session.qa_passed ?? null,
    },
    timeline: session.stages.map((stage) => ({
      step: stage.stage,
      status: mapStageStatus(stage.status),
      duration_ms: stage.duration_ms ?? null,
    })),
    graph: {
      nodes: session.stages.map((stage) => ({
        id: stage.stage,
        label: stage.stage,
        status: mapStageStatus(stage.status),
        tokens: 0,
        cost: 0,
      })),
      edges: session.stages.slice(1).map((stage, index) => ({
        source: session.stages[index].stage,
        target: stage.stage,
      })),
    },
    issues: session.error
      ? [{ id: `${session.run_id}-error`, severity: 'error', description: session.error }]
      : [],
    continuity: [],
    artifacts: session.artifact_ids,
  };
}

/**
 * Determines the appropriate guided workflow step from a loaded session.
 * Used when re-entering an existing workflow.
 */
function inferStepFromSession(session: GoldenPathRunDetail): GoldenPathStep {
  if (session.status === 'completed' || session.status === 'failed') {
    return 'results';
  }
  // If drafting/QA/export stages are in progress/complete → show progress view
  const draftingStages = ['planning', 'drafting', 'continuity_update', 'qa_evaluation', 'revision', 'export'];
  const hasStartedDrafting = session.stages.some(
    (s) => draftingStages.includes(s.stage) && (s.status === 'success' || s.status === 'running'),
  );
  if (hasStartedDrafting) return 'progress';

  // Spec was generated and possibly greenlit
  if (session.spec_id && session.spec_summary) return 'spec-review';

  // Concepts were generated
  if (session.concept_candidates.length > 0) return 'concepts';

  return 'launch';
}

export function GoldenPathPage() {
  const addToast = useAppStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const [searchParams] = useSearchParams();

  // Support ?run_id=...&resume=1 for guided re-entry
  const resumeRunId = searchParams.get('run_id');
  const isResume = !!resumeRunId && searchParams.get('resume') === '1';

  const [step, setStep] = useState<GoldenPathStep>('launch');
  const [runId, setRunId] = useState<string | null>(isResume ? resumeRunId : null);
  const [session, setSession] = useState<GoldenPathRunDetail | null>(null);
  const [resumeHydrated, setResumeHydrated] = useState(false);

  // Load an existing run for resume/re-entry
  const resumeQuery = useQuery({
    queryKey: ['golden-path-run-resume', resumeRunId],
    queryFn: () => getGoldenPathRun(resumeRunId!),
    enabled: isResume && !resumeHydrated,
  });

  useEffect(() => {
    if (!resumeQuery.data || resumeHydrated) return;
    const loaded = resumeQuery.data;
    setRunId(loaded.run_id);
    setSession(loaded);
    setStep(inferStepFromSession(loaded));
    setResumeHydrated(true);
  }, [resumeQuery.data, resumeHydrated]);

  const progressQuery = useQuery({
    queryKey: ['golden-path-run', runId],
    queryFn: () => getGoldenPathRun(runId!),
    enabled: step === 'progress' && !!runId,
    refetchInterval: (query) => {
      const nextSession = query.state.data as GoldenPathRunDetail | undefined;
      if (!nextSession) return POLL_INTERVAL_MS;
      return nextSession.status === 'completed' || nextSession.status === 'failed'
        ? false
        : POLL_INTERVAL_MS * 2;
    },
  });

  // Create run mutation
  const createRunMutation = useMutation({
    mutationFn: (input: LaunchInput) =>
      createGoldenPathRun({
        seed_idea: buildSeedIdea(input),
        title: input.projectName,
        genre: input.genre || 'Literary Fiction',
        chapter_count: input.chapterCount,
        target_word_count: Math.max(input.chapterCount * 5000, 30000),
      }),
    onSuccess: (data) => {
      setRunId(data.run_id);
      setSession(data);
      setStep('concepts');
      addToast('Concept development complete. Choose a concept to continue.', 'success');
      queryClient.invalidateQueries({ queryKey: ['runs'] });
    },
    onError: (error: Error) => {
      addToast(`Failed to launch workflow: ${error.message}`, 'error');
    },
  });

  const greenlightMutation = useMutation({
    mutationFn: (conceptId: string) => greenlightGoldenPathConcept(runId!, conceptId),
    onSuccess: (data) => {
      setSession(data);
      setStep('spec-review');
      addToast('Blueprint generated. Review and lock it to continue.', 'success');
    },
    onError: (error: Error) => {
      setStep('concepts');
      addToast(`Failed to select concept: ${error.message}`, 'error');
    },
  });

  const lockMutation = useMutation({
    mutationFn: () => lockAndContinueGoldenPath(runId!),
    onMutate: () => {
      setStep('progress');
    },
    onSuccess: (data) => {
      setSession(data);
      setStep('progress');
      addToast('Blueprint locked. Continuing through planning, drafting, editorial review, revision, and export.', 'success');
    },
    onError: (error: Error) => {
      setStep('spec-review');
      addToast(`Workflow failed: ${error.message}`, 'error');
    },
  });

  useEffect(() => {
    if (!progressQuery.data) return;
    setSession(progressQuery.data);
    if (step !== 'progress') return;
    if (progressQuery.data.status === 'completed') {
      setStep('results');
      addToast('Workflow completed through export.', 'success');
    } else if (progressQuery.data.status === 'failed') {
      setStep('results');
      addToast('Workflow failed. Review the partial results for details.', 'warning');
    }
  }, [progressQuery.data, step, addToast]);

  const handleLaunch = useCallback(
    (input: LaunchInput) => {
      createRunMutation.mutate(input);
    },
    [createRunMutation],
  );

  const handleGreenlight = useCallback(
    (conceptId: string) => {
      greenlightMutation.mutate(conceptId);
    },
    [greenlightMutation],
  );

  const handleLockAndContinue = useCallback(() => {
    lockMutation.mutate();
  }, [lockMutation]);

  const handleSSEComplete = useCallback(
    (status: 'completed' | 'failed') => {
      if (step !== 'progress') return;
      queryClient.invalidateQueries({ queryKey: ['golden-path-run', runId] });
      setStep('results');
      if (status === 'completed') {
        addToast('Workflow completed through export.', 'success');
      } else {
        addToast('Workflow failed. Review the partial results for details.', 'warning');
      }
    },
    [step, runId, queryClient, addToast],
  );

  const runDetail = sessionToRunDetail(session);

  // Show loading state while hydrating a resumed workflow
  if (isResume && !resumeHydrated) {
    if (resumeQuery.isError) {
      return (
        <div className="gp-page">
          <div className="error-state">
            <div className="error-state-icon">⚠️</div>
            <p className="error-state-message">Could not load workflow {resumeRunId}.</p>
            <p className="text-sm text-muted">The workflow ID may be invalid or the data may have been removed.</p>
          </div>
        </div>
      );
    }
    return (
      <div className="gp-page">
        <div className="gp-page-content">
          <div className="loading-state">
            <p className="text-muted">Opening workflow {resumeRunId}…</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="gp-page">
      <StepIndicator current={step} />

      <div className="gp-page-content">
        {step === 'launch' && (
          <LaunchStep
            onLaunch={handleLaunch}
            isSubmitting={createRunMutation.isPending}
          />
        )}

        {step === 'concepts' && runId && session && (
          <ConceptSelectionStep
            runId={runId}
            concepts={session.concept_candidates}
            autoSelectedConceptId={session.auto_selected_concept_id}
            selectedConceptId={session.selected_concept_id}
            isSubmitting={greenlightMutation.isPending}
            onGreenlight={handleGreenlight}
          />
        )}

        {step === 'spec-review' && runId && session && session.spec_summary && (
          <SpecReviewStep
            runId={runId}
            specSummary={session.spec_summary}
            specId={session.spec_id}
            isSubmitting={lockMutation.isPending}
            onLockAndContinue={handleLockAndContinue}
          />
        )}

        {step === 'progress' && runId && (
          <ProgressStep
            runId={runId}
            runDetail={runDetail}
            isLoading={lockMutation.isPending}
            isError={false}
            onRetry={() => undefined}
            onSSEComplete={handleSSEComplete}
          />
        )}

        {step === 'results' && runId && runDetail && (
          <ResultsStep
            runId={runId}
            runDetail={runDetail}
          />
        )}
      </div>
    </div>
  );
}
