type BadgeVariant = 'success' | 'warning' | 'error' | 'info' | 'neutral' | 'locked' | 'unlocked';

interface BadgeProps {
  label: string;
  variant: BadgeVariant;
  title?: string;
}

const VARIANT_STYLES: Record<BadgeVariant, { background: string; border: string; color: string; dot: string }> = {
  success: { background: 'rgba(34, 197, 94, 0.12)', border: 'rgba(34, 197, 94, 0.35)', color: '#166534', dot: '#22c55e' },
  warning: { background: 'rgba(245, 158, 11, 0.12)', border: 'rgba(245, 158, 11, 0.35)', color: '#92400e', dot: '#f59e0b' },
  error: { background: 'rgba(239, 68, 68, 0.12)', border: 'rgba(239, 68, 68, 0.35)', color: '#991b1b', dot: '#ef4444' },
  info: { background: 'rgba(59, 130, 246, 0.12)', border: 'rgba(59, 130, 246, 0.35)', color: '#1d4ed8', dot: '#3b82f6' },
  neutral: { background: 'rgba(100, 116, 139, 0.12)', border: 'rgba(100, 116, 139, 0.3)', color: '#334155', dot: '#64748b' },
  locked: { background: 'rgba(148, 163, 184, 0.16)', border: 'rgba(100, 116, 139, 0.4)', color: '#334155', dot: '#475569' },
  unlocked: { background: 'rgba(16, 185, 129, 0.12)', border: 'rgba(16, 185, 129, 0.35)', color: '#065f46', dot: '#10b981' },
};

export function Badge({ label, variant, title }: BadgeProps) {
  const palette = VARIANT_STYLES[variant];

  return (
    <span
      className={`badge badge-${variant}`}
      title={title}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 7,
        borderRadius: 999,
        border: `1px solid ${palette.border}`,
        background: palette.background,
        color: palette.color,
        fontSize: 12,
        fontWeight: 600,
        letterSpacing: '0.01em',
        lineHeight: 1,
        padding: '5px 10px',
      }}
    >
      <span className="badge-dot" style={{ width: 7, height: 7, borderRadius: '50%', background: palette.dot, boxShadow: `0 0 0 2px ${palette.background}` }} />
      {label}
    </span>
  );
}
