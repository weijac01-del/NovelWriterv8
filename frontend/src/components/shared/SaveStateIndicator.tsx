interface SaveStateIndicatorProps {
  state: 'idle' | 'saving' | 'saved' | 'error';
  error?: string;
}

const labels: Record<SaveStateIndicatorProps['state'], string> = {
  idle: 'No changes',
  saving: 'Saving…',
  saved: 'Saved',
  error: 'Save failed',
};

export function SaveStateIndicator({ state, error }: SaveStateIndicatorProps) {
  return (
    <div className={`save-indicator ${state}`} title={error}>
      <span className="save-indicator-dot" />
      <span>{labels[state]}</span>
    </div>
  );
}
