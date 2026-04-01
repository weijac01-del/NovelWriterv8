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
  title?: string;
  message?: string;
  detail?: string;
  variant?: EmptyStateVariant;
  action?: EmptyStateAction;
}

export function EmptyState({ title, message, detail, variant = 'empty', action }: EmptyStateProps) {
  return (
    <div className="empty-state">
      <div className="empty-state-icon">{VARIANT_ICONS[variant]}</div>
      {title && <h3 className="text-base font-semibold mb-2">{title}</h3>}
      <p className="empty-state-message">{message ?? VARIANT_DEFAULT_MESSAGES[variant]}</p>
      {detail && <p className="text-sm text-muted mt-1">{detail}</p>}
      {action && (
        <button className="btn btn-primary" onClick={action.onClick}>
          {action.label}
        </button>
      )}
    </div>
  );
}
