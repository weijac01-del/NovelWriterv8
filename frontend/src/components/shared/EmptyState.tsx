import { Surface } from '../ui/surface';
import type { LucideIcon } from 'lucide-react';
import { EMPTY_STATE_VARIANT_ICONS } from '../../lib/icons/uiIcons';

type EmptyStateVariant = 'empty' | 'error' | 'partial' | 'stale';

const VARIANT_DEFAULT_MESSAGES: Record<EmptyStateVariant, string> = {
  empty: 'No content is available for this view. Use the Binder or start a guided workflow to create project documents.',
  error: 'This view could not be loaded. Retry to restore your workspace, or check project settings if the problem persists.',
  partial: 'Some required data could not be loaded. Do not rely on this view until the missing data is restored.',
  stale: 'This data may be outdated. Refresh to ensure you are working from the latest project state.',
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
  icon?: LucideIcon;
  action?: EmptyStateAction;
}

const VARIANT_TONES: Record<EmptyStateVariant, string> = {
  empty: 'rgba(100, 116, 139, 0.14)',
  error: 'rgba(239, 68, 68, 0.14)',
  partial: 'rgba(59, 130, 246, 0.14)',
  stale: 'rgba(245, 158, 11, 0.14)',
};

export function EmptyState({ title, message, detail, variant = 'empty', icon, action }: EmptyStateProps) {
  const Icon = icon ?? EMPTY_STATE_VARIANT_ICONS[variant];
  return (
    <Surface className="empty-state" style={{ padding: '20px 24px', textAlign: 'center' }}>
      <div
        className="empty-state-icon"
        style={{
          width: 52,
          height: 52,
          margin: '0 auto 14px',
          borderRadius: 14,
          display: 'grid',
          placeItems: 'center',
          background: VARIANT_TONES[variant],
        }}
      >
        <Icon size={24} aria-hidden="true" />
      </div>
      {title && <h3 className="text-base font-semibold mb-2" style={{ margin: '0 0 8px' }}>{title}</h3>}
      <p className="empty-state-message" style={{ margin: 0, fontWeight: 500 }}>{message ?? VARIANT_DEFAULT_MESSAGES[variant]}</p>
      {detail && <p className="text-sm text-muted mt-1" style={{ margin: '8px 0 0' }}>{detail}</p>}
      {action && (
        <button className="btn btn-primary" onClick={action.onClick} style={{ marginTop: 16 }}>
          {action.label}
        </button>
      )}
    </Surface>
  );
}
