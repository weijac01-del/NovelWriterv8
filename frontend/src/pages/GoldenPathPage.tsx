import { useState, useCallback, useEffect, useMemo, useRef } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { createGoldenPathRun, getGoldenPathRun, greenlightGoldenPathConcept, lockAndContinueGoldenPath } from '../api/client';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { StepIndicator } from '../components/golden-path/StepIndicator';
import { LaunchStep } from '../components/golden-path/LaunchStep';
import type { LaunchInput } from '../components/golden-path/LaunchStep';
import { ProgressStep } from '../components/golden-path/ProgressStep';
import { ResultsStep } from '../components/golden-path/ResultsStep';
import { ConceptSelectionStep } from '../components/golden-path/ConceptSelectionStep';
import { SpecReviewStep } from '../components/golden-path/SpecReviewStep';
import type { GoldenPathRunDetail } from '../types/api';
import { buildSeedIdea, normalizeStructureModelId, sessionToRunDetail } from '../utils/goldenPath';
import { buildProjectPath, getProjectIdFromSearch } from '../utils/projectRoutes';
import { useGovernedContent } from '../hooks/useGovernedContentContext';
import { extractStructureModels } from '../hooks/useGovernedContent';
import type { GoldenPathStep } from '../components/golden-path/StepIndicator';

const POLL_INTERVAL_MS = 1500;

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
  const navigate = useNavigate();
  const addToast = useAppStore((s) => s.addToast);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const setMode = useModeStore((s) => s.setMode);
  const { currentProjectTitle, currentProjectRecord } = useResolvedProject();
  const queryClient = useQueryClient();
  const [searchParams] = useSearchParams();
  const routeProjectId = getProjectIdFromSearch(`?${searchParams.toString()}`);

  // Governed content: structure model options from the guided_workflow bundle.
  // These are the authoritative options for LaunchStep. Falls back to hardcoded
  // options in LaunchStep when the bundle is unavailable (degraded mode).
  const { bundles: governedBundles } = useGovernedContent();
  const governedStructureModels = useMemo(
    () => extractStructureModels(governedBundles.guided_workflow),
    [governedBundles.guided_workflow],
  );
  const structureModelOptions = useMemo(
    () =>
      governedStructureModels.length > 0
        ? governedStructureModels.map((m) => ({ id: m.assetId, label: m.label }))
        : undefined,
    [governedStructureModels],
  );

  // Support ?run_id=...&resume=1 for guided re-entry
  const resumeRunId = searchParams.get('run_id');
  const isResume = !!resumeRunId && searchParams.get('resume') === '1';

  const [stepOverride, setStepOverride] = useState<GoldenPathStep | null>(null);
  const [activeRunId, setActiveRunId] = useState<string | null>(null);
  const [sessionState, setSessionState] = useState<GoldenPathRunDetail | null>(null);
  const terminalStatusToastRef = useRef<'completed' | 'failed' | null>(null);

  const runId = activeRunId ?? resumeRunId;

  // Load an existing run for resume/re-entry
  const resumeQuery = useQuery({
    queryKey: ['golden-path-run-resume', resumeRunId],
    queryFn: () => getGoldenPathRun(resumeRunId!),
    enabled: isResume,
  });
  const resumedSession = isResume ? resumeQuery.data ?? null : null;
  const hasResumeProjectMismatch = Boolean(
    isResume
    && resumedSession?.project_id
    && routeProjectId
    && resumedSession.project_id !== routeProjectId,
  );

  // Set project context and mode from resumed session
  useEffect(() => {
    if (resumedSession?.project_id && !hasResumeProjectMismatch) {
      setCurrentProject(resumedSession.project_id, resumedSession.project_title ?? resumedSession.project_id);
      // Hydrate mode from spec_summary when available
      const mode = resumedSession.spec_summary?.workflow_mode ?? null;
      setMode(mode);
    }
  }, [hasResumeProjectMismatch, resumedSession?.project_id, resumedSession?.project_title, resumedSession?.spec_summary?.workflow_mode, setCurrentProject, setMode]);

  const baseStep = stepOverride ?? (resumedSession ? inferStepFromSession(resumedSession) : 'launch');

  const progressQuery = useQuery({
    queryKey: ['golden-path-run', runId],
    queryFn: () => getGoldenPathRun(runId!),
    enabled: baseStep === 'progress' && !!runId,
    refetchInterval: (query) => {
      const nextSession = query.state.data as GoldenPathRunDetail | undefined;
      if (!nextSession) return POLL_INTERVAL_MS;
      return nextSession.status === 'completed' || nextSession.status === 'failed'
        ? false
        : POLL_INTERVAL_MS * 2;
    },
  });

  const session = useMemo(
    () => progressQuery.data ?? sessionState ?? resumedSession,
    [progressQuery.data, resumedSession, sessionState],
  );
  const step = useMemo<GoldenPathStep>(() => {
    if (
      baseStep === 'progress'
      && (progressQuery.data?.status === 'completed' || progressQuery.data?.status === 'failed')
    ) {
      return 'results';
    }
    return baseStep;
  }, [baseStep, progressQuery.data?.status]);

  const setupGenre = currentProjectRecord?.setup_context?.genre ?? '';
  const setupStructureModel = currentProjectRecord?.setup_context?.structure_model ?? '';
  const setupPremise = currentProjectRecord?.setup_context?.premise ?? '';
  const setupTargetChapters = currentProjectRecord?.setup_context?.target_chapters ?? '';
  const setupTargetWordCount = currentProjectRecord?.setup_context?.target_word_count ?? '';
  const initialGenre = searchParams.get('genre') ?? setupGenre;
  const requestedStructureModel = searchParams.get('structure') ?? setupStructureModel;
  const initialStructureModel = useMemo(
    () => normalizeStructureModelId(requestedStructureModel, structureModelOptions),
    [requestedStructureModel, structureModelOptions],
  );
  const initialSeed = searchParams.get('premise') ?? setupPremise;
  const initialChapterCount = useMemo(() => {
    const raw = searchParams.get('chapter_count');
    if (!raw && setupTargetChapters) {
      const parsedProjectValue = Number(setupTargetChapters);
      return Number.isFinite(parsedProjectValue) && parsedProjectValue > 0 ? parsedProjectValue : 12;
    }
    const parsed = raw ? Number(raw) : NaN;
    return Number.isFinite(parsed) && parsed > 0 ? parsed : 12;
  }, [searchParams, setupTargetChapters]);
  const initialWordCount = useMemo(() => {
    const raw = searchParams.get('word_count');
    if (!raw && setupTargetWordCount) {
      const parsedProjectValue = Number(setupTargetWordCount);
      return Number.isFinite(parsedProjectValue) && parsedProjectValue > 0 ? parsedProjectValue : null;
    }
    const parsed = raw ? Number(raw) : NaN;
    return Number.isFinite(parsed) && parsed > 0 ? parsed : null;
  }, [searchParams, setupTargetWordCount]);

  // Create run mutation
  const createRunMutation = useMutation({
    mutationFn: (input: LaunchInput) =>
      createGoldenPathRun({
        seed_idea: buildSeedIdea(input),
        title: input.projectName,
        genre: input.genre || 'Literary Fiction',
        chapter_count: input.chapterCount,
        target_word_count: input.wordCount ?? Math.max(input.chapterCount * 5000, 30000),
        use_ai_drafting: input.useAiDrafting,
        // Pass governed ID so backend can apply _apply_framework_selection after spec build.
        structure_model_id: input.structureModelId || undefined,
      }),
    onSuccess: (data) => {
      setActiveRunId(data.run_id);
      setSessionState(data);
      setStepOverride('concepts');
      if (data.project_id) {
        setCurrentProject(data.project_id, data.project_title ?? data.project_id);
      }
      addToast('Concept development complete. Choose a concept to continue.', 'success');
      queryClient.invalidateQueries({ queryKey: ['runs'] });
    },
    onError: (error: Error) => {
      addToast(`Couldn’t start guided setup: ${error.message}`, 'error');
    },
  });

  const greenlightMutation = useMutation({
    mutationFn: (conceptId: string) => greenlightGoldenPathConcept(runId!, conceptId),
    onSuccess: (data) => {
      setSessionState(data);
      setStepOverride('spec-review');
      addToast('Blueprint draft ready. Review it and lock it when you want to continue.', 'success');
    },
    onError: (error: Error) => {
      setStepOverride('concepts');
      addToast(`Couldn’t continue with that concept: ${error.message}`, 'error');
    },
  });

  const lockMutation = useMutation({
    mutationFn: () => lockAndContinueGoldenPath(runId!),
    onMutate: () => {
      setStepOverride('progress');
    },
    onSuccess: (data) => {
      setSessionState(data);
      setStepOverride('progress');
      addToast('Blueprint locked. Guided progression checkpoints are now updating downstream surfaces.', 'success');
    },
    onError: (error: Error) => {
      setStepOverride('spec-review');
      addToast(`Guided progress stopped: ${error.message}`, 'error');
    },
  });

  useEffect(() => {
    if (baseStep !== 'progress') {
      terminalStatusToastRef.current = null;
      return;
    }
    const terminalStatus = progressQuery.data?.status;
    if (terminalStatus !== 'completed' && terminalStatus !== 'failed') return;
    if (terminalStatusToastRef.current === terminalStatus) return;
    terminalStatusToastRef.current = terminalStatus;
    if (terminalStatus === 'completed') {
      addToast('Guided progression complete. Continue in the owning surfaces.', 'success');
    } else {
      addToast('Guided progress stopped early. Review what was created and continue in the owner surfaces.', 'warning');
    }
  }, [addToast, baseStep, progressQuery.data?.status]);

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

  const handleReturnToBlueprint = useCallback(() => {
    const targetProjectId = session?.project_id ?? routeProjectId ?? null;
    navigate(buildProjectPath('/blueprint', targetProjectId));
  }, [navigate, routeProjectId, session?.project_id]);

  const handleSSEComplete = useCallback(
    (status: 'completed' | 'failed') => {
      if (baseStep !== 'progress') return;
      queryClient.invalidateQueries({ queryKey: ['golden-path-run', runId] });
      terminalStatusToastRef.current = status;
      addToast(
        status === 'completed'
          ? 'Guided progression complete. Review results and continue in the owner surfaces.'
          : 'Guided progress stopped early. Review available results for next steps.',
        status === 'completed' ? 'success' : 'warning',
      );
    },
    [addToast, baseStep, queryClient, runId],
  );

  const runDetail = sessionToRunDetail(session ?? null);

  // Show loading state while hydrating a resumed workflow
  if (isResume && !resumedSession) {
    if (resumeQuery.isError) {
      return (
        <div className="gp-page">
          <div className="error-state">
            <div className="error-state-icon">⚠️</div>
            <p className="error-state-message">Could not open this Guided Workflow session.</p>
            <p className="text-sm text-muted">The session link may no longer be available.</p>
          </div>
        </div>
      );
    }
    return (
      <div className="gp-page">
        <div className="gp-page-content">
          <div className="loading-state">
            <p className="text-muted">Opening Guided Workflow…</p>
          </div>
        </div>
      </div>
    );
  }

  if (hasResumeProjectMismatch) {
    return (
      <div className="gp-page">
        <div className="error-state">
          <div className="error-state-icon">⚠️</div>
          <p className="error-state-message">This workflow belongs to a different project.</p>
          <p className="text-sm text-muted">
            The link requested project <code>{routeProjectId}</code>, but workflow <code>{resumeRunId}</code> belongs to{' '}
            <code>{resumedSession?.project_id}</code>. Return to the originating project and reopen the workflow there.
          </p>
        </div>
      </div>
    );
  }

  const isSpecReviewStep = step === 'spec-review';

  return (
    <div className={`gp-page${isSpecReviewStep ? ' gp-page--spec-review' : ''}`}>
      <StepIndicator current={step} />

      <div className={`gp-page-content${isSpecReviewStep ? ' gp-page-content--spec-review' : ''}`}>
        {step === 'launch' && (
          <LaunchStep
            onLaunch={handleLaunch}
            isSubmitting={createRunMutation.isPending}
            initialTitle={currentProjectTitle ?? currentProjectRecord?.title ?? ''}
            initialGenre={initialGenre}
            initialStructureModelId={initialStructureModel}
            structureModelHydrationKey={requestedStructureModel}
            initialSeed={initialSeed}
            initialChapterCount={initialChapterCount}
            initialWordCount={initialWordCount}
            structureModelOptions={structureModelOptions}
          />
        )}

        {step === 'concepts' && runId && session && (
          <ConceptSelectionStep
            concepts={session.concept_candidates}
            autoSelectedConceptId={session.auto_selected_concept_id}
            selectedConceptId={session.selected_concept_id}
            isSubmitting={greenlightMutation.isPending}
            onGreenlight={handleGreenlight}
          />
        )}

        {step === 'spec-review' && runId && session && session.spec_summary && (
          <SpecReviewStep
            specSummary={session.spec_summary}
            specId={session.spec_id}
            projectId={session.project_id ?? null}
            isSubmitting={lockMutation.isPending}
            onLockAndContinue={handleLockAndContinue}
            onReturnToBlueprint={handleReturnToBlueprint}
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
