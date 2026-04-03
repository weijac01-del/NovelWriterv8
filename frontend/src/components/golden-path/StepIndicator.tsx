export type GoldenPathStep = 'launch' | 'concepts' | 'spec-review' | 'progress' | 'results';

interface StepIndicatorProps {
  current: GoldenPathStep;
}

const STEPS: { key: GoldenPathStep; label: string; number: number; estimate: string }[] = [
  { key: 'launch', label: 'Set Up Your Project', number: 1, estimate: '~30 seconds' },
  { key: 'concepts', label: 'Choose a Concept', number: 2, estimate: '~30 seconds' },
  { key: 'spec-review', label: 'Review & Lock Blueprint', number: 3, estimate: '~1 minute' },
  { key: 'progress', label: 'Manuscript in Progress', number: 4, estimate: '~2 minutes' },
  { key: 'results', label: 'Project Files', number: 5, estimate: '' },
];

function stepIndex(step: GoldenPathStep) {
  return STEPS.findIndex((s) => s.key === step);
}

export function StepIndicator({ current }: StepIndicatorProps) {
  const currentIdx = stepIndex(current);
  const currentStep = STEPS[currentIdx];

  return (
    <div className="gp-step-indicator" role="navigation" aria-label="Guided workflow progress">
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
      {currentStep?.estimate && (
        <div className="gp-step-estimate" style={{
          textAlign: 'center',
          fontSize: 'var(--text-xs)',
          color: 'var(--color-text-tertiary)',
          marginTop: 'var(--space-2)',
        }}>
          Step {currentStep.number} of {STEPS.length} — {currentStep.label} ({currentStep.estimate})
        </div>
      )}
    </div>
  );
}
