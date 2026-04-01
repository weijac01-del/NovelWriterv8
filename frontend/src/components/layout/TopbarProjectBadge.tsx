import { NAVIGATION_ICONS } from '../../lib/icons/navigationIcons';

interface TopbarProjectBadgeProps {
  label: string;
  onClick: () => void;
}

export function TopbarProjectBadge({ label, onClick }: TopbarProjectBadgeProps) {
  const ProjectIcon = NAVIGATION_ICONS.projectBadge;

  return (
    <button
      type="button"
      className="topbar-project-indicator shell-polish-focus"
      onClick={onClick}
      title="Change project"
      data-testid="topbar-project-badge"
    >
      <ProjectIcon size={14} aria-hidden="true" />
      <span className="topbar-project-name">{label}</span>
    </button>
  );
}
