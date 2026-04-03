type BadgeVariant = 'success' | 'warning' | 'error' | 'info' | 'neutral' | 'locked' | 'unlocked';

interface BadgeProps {
  label: string;
  variant: BadgeVariant;
  title?: string;
}

// Dot colors are decorative accents — use semi-transparent values that work in both themes
const VARIANT_DOT: Record<BadgeVariant, string> = {
  success:  '#22c55e',
  warning:  '#f59e0b',
  error:    '#ef4444',
  info:     '#3b82f6',
  neutral:  '#64748b',
  locked:   '#475569',
  unlocked: '#10b981',
};

// Background and border use rgba so they adapt naturally to any bg
const VARIANT_BG: Record<BadgeVariant, string> = {
  success:  'rgba(34, 197, 94, 0.12)',
  warning:  'rgba(245, 158, 11, 0.12)',
  error:    'rgba(239, 68, 68, 0.12)',
  info:     'rgba(59, 130, 246, 0.12)',
  neutral:  'rgba(100, 116, 139, 0.12)',
  locked:   'rgba(148, 163, 184, 0.16)',
  unlocked: 'rgba(16, 185, 129, 0.12)',
};

const VARIANT_BORDER: Record<BadgeVariant, string> = {
  success:  'rgba(34, 197, 94, 0.35)',
  warning:  'rgba(245, 158, 11, 0.35)',
  error:    'rgba(239, 68, 68, 0.35)',
  info:     'rgba(59, 130, 246, 0.35)',
  neutral:  'rgba(100, 116, 139, 0.3)',
  locked:   'rgba(100, 116, 139, 0.4)',
  unlocked: 'rgba(16, 185, 129, 0.35)',
};

export function Badge({ label, variant, title }: BadgeProps) {
  return (
    <span
      className={`badge badge-${variant}`}
      title={title}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 7,
        borderRadius: 999,
        border: `1px solid ${VARIANT_BORDER[variant]}`,
        background: VARIANT_BG[variant],
        // Text color uses a CSS variable so it flips correctly in dark mode
        color: `var(--badge-${variant}-text)`,
        fontSize: 12,
        fontWeight: 600,
        letterSpacing: '0.01em',
        lineHeight: 1,
        padding: '5px 10px',
      }}
    >
      <span
        className="badge-dot"
        style={{
          width: 7,
          height: 7,
          borderRadius: '50%',
          background: VARIANT_DOT[variant],
          boxShadow: `0 0 0 2px ${VARIANT_BG[variant]}`,
        }}
      />
      {label}
    </span>
  );
}
