import { useState, useCallback } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { createRun, getRunDetail } from '../api/client';
import { useAppStore } from '../store/appStore';
import { StepIndicator } from '../components/golden-path/StepIndicator';
import { LaunchStep } from '../components/golden-path/LaunchStep';
import type { LaunchInput } from '../components/golden-path/LaunchStep';
import { ProgressStep } from '../components/golden-path/ProgressStep';
import { ResultsStep } from '../components/golden-path/ResultsStep';
import type { GoldenPathStep } from '../components/golden-path/StepIndicator';

export function GoldenPathPage() {
  const addToast = useAppStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const [step, setStep] = useState<GoldenPathStep>('launch');
  const [runId, setRunId] = useState<string | null>(null);

  // Create run mutation
  const createRunMutation = useMutation({
    mutationFn: (input: LaunchInput) =>
      createRun('novel_pipeline', input.projectName),
    onSuccess: (data) => {
      setRunId(data.run_id);
      setStep('progress');
      addToast('Run launched successfully!', 'success');
      queryClient.invalidateQueries({ queryKey: ['runs'] });
    },
    onError: (error: Error) => {
      addToast(`Failed to launch run: ${error.message}`, 'error');
    },
  });

  // Poll run detail when we have a runId and are on progress step
  const runDetailQuery = useQuery({
    queryKey: ['run', runId],
    queryFn: () => getRunDetail(runId!),
    enabled: !!runId && (step === 'progress' || step === 'results'),
    refetchInterval:
      step === 'progress' ? 3000 : false,
  });

  // Transition to results when run completes or fails
  const runStatus = (runDetailQuery.data?.checkpoint['status'] as string) ?? 'unknown';
  if (step === 'progress' && (runStatus === 'completed' || runStatus === 'failed')) {
    // Use setTimeout to avoid setState during render
    setTimeout(() => setStep('results'), 0);
  }

  const handleLaunch = useCallback(
    (input: LaunchInput) => {
      createRunMutation.mutate(input);
    },
    [createRunMutation],
  );

  const handleRetryFetch = useCallback(() => {
    runDetailQuery.refetch();
  }, [runDetailQuery]);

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

        {step === 'progress' && runId && (
          <ProgressStep
            runId={runId}
            runDetail={runDetailQuery.data}
            isLoading={runDetailQuery.isFetching}
            isError={runDetailQuery.isError}
            onRetry={handleRetryFetch}
          />
        )}

        {step === 'results' && runId && runDetailQuery.data && (
          <ResultsStep
            runId={runId}
            runDetail={runDetailQuery.data}
          />
        )}
      </div>
    </div>
  );
}
