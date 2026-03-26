export type GoldenPathStep = 'launch' | 'concepts' | 'spec-review' | 'progress' | 'results';

interface StepIndicatorProps {
  current: GoldenPathStep;
}

const STEPS: { key: GoldenPathStep; label: string; number: number }[] = [
  { key: 'launch', label: 'Set Up Your Run', number: 1 },
  { key: 'concepts', label: 'Greenlight a Concept', number: 2 },
  { key: 'spec-review', label: 'Review & Lock Spec', number: 3 },
  { key: 'progress', label: 'Writing in Progress', number: 4 },
  { key: 'results', label: 'Your Novel Output', number: 5 },
];

function stepIndex(step: GoldenPathStep) {
  return STEPS.findIndex((s) => s.key === step);
}

export function StepIndicator({ current }: StepIndicatorProps) {
  const currentIdx = stepIndex(current);

  return (
    <div className="gp-step-indicator" role="navigation" aria-label="Run progress">
      {STEPS.map((step, i) => {
        const state =
          i < currentIdx ? 'completed' : i === currentIdx ? 'active' : 'upcoming';
        return (
          <div key={step.key} className={`gp-step gp-step--${state}`}>
            <div className="gp-step-number">
              {state === 'completed' ? (
                <span aria-label="completed">✓</span>
              ) : (
                step.number
              )}
            </div>
            <div className="gp-step-label">{step.label}</div>
            {i < STEPS.length - 1 && <div className="gp-step-connector" />}
          </div>
        );
      })}
    </div>
  );
}
