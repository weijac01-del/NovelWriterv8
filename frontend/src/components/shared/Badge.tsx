type BadgeVariant = 'success' | 'warning' | 'error' | 'info' | 'neutral' | 'locked' | 'unlocked';

interface BadgeProps {
  label: string;
  variant: BadgeVariant;
}

export function Badge({ label, variant }: BadgeProps) {
  return (
    <span className={`badge badge-${variant}`}>
      <span className="badge-dot" />
      {label}
    </span>
  );
}
