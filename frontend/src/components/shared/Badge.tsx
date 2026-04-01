type BadgeVariant = 'success' | 'warning' | 'error' | 'info' | 'neutral' | 'locked' | 'unlocked';

interface BadgeProps {
  label: string;
  variant: BadgeVariant;
  title?: string;
}

export function Badge({ label, variant, title }: BadgeProps) {
  return (
    <span className={`badge badge-${variant}`} title={title}>
      <span className="badge-dot" />
      {label}
    </span>
  );
}
