const STAGE_MESSAGES: Record<string, string> = {
  input_normalization: 'Preparing your story seed…',
  concept_generation: 'Developing story concepts…',
  concept_evaluation: 'Scoring and reviewing concepts…',
  concept_greenlight: 'Selecting the strongest concept…',
  spec_generation: 'Building your novel blueprint…',
  spec_validation: 'Checking blueprint completeness…',
  spec_lock: 'Locking the blueprint…',
  planning: 'Checking whether planning documents are available…',
  drafting: 'Checking whether chapter drafts are available…',
  continuity_update: 'Checking continuity record status…',
  qa_evaluation: 'Checking editorial assessment availability…',
  revision: 'Checking revision guidance availability…',
  export: 'Checking export readiness status…',
};

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  message?: string;
  stage?: string;
}

const SIZE_DIMENSION = {
  sm: 22,
  md: 34,
  lg: 48,
};

export function LoadingSpinner({ size = 'md', message, stage }: LoadingSpinnerProps) {
  const sizePx = SIZE_DIMENSION[size];
  const sizeClass = size === 'sm' ? 'spinner-sm' : size === 'lg' ? 'spinner-lg' : '';
  const displayMessage = message ?? (stage ? STAGE_MESSAGES[stage] : undefined);

  return (
    <div className="loading-page" style={{ display: 'grid', placeItems: 'center', gap: 12, padding: 12 }}>
      <div style={{
        display: 'grid',
        placeItems: 'center',
        width: sizePx + 18,
        height: sizePx + 18,
        borderRadius: 999,
        background: 'radial-gradient(circle at center, rgba(59,130,246,0.12), transparent 70%)',
      }}>
        <div className={`spinner ${sizeClass}`}>
          <div className="spinner-ring" style={{ width: sizePx, height: sizePx }} />
        </div>
      </div>
      {displayMessage && <p className="text-muted text-sm" style={{ margin: 0, textAlign: 'center', maxWidth: 420 }}>{displayMessage}</p>}
    </div>
  );
}
