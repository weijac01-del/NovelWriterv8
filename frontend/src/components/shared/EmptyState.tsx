type EmptyStateVariant = 'empty' | 'error' | 'partial' | 'stale';

const VARIANT_ICONS: Record<EmptyStateVariant, string> = {
  empty: '📭',
  error: '⚠️',
  partial: '🔍',
  stale: '⏳',
};

const VARIANT_DEFAULT_MESSAGES: Record<EmptyStateVariant, string> = {
  empty: 'Nothing here yet.',
  error: 'Something went wrong.',
  partial: 'Only partial data is available.',
  stale: 'This data may be outdated.',
};

interface EmptyStateAction {
  label: string;
  onClick: () => void;
}

interface EmptyStateProps {
  message?: string;
  variant?: EmptyStateVariant;
  action?: EmptyStateAction;
}

export function EmptyState({ message, variant = 'empty', action }: EmptyStateProps) {
  return (
    <div className="empty-state">
      <div className="empty-state-icon">{VARIANT_ICONS[variant]}</div>
      <p className="empty-state-message">{message ?? VARIANT_DEFAULT_MESSAGES[variant]}</p>
      {action && (
        <button className="btn btn-primary" onClick={action.onClick}>
          {action.label}
        </button>
      )}
    </div>
  );
}
