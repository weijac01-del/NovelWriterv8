import { NAVIGATION_ICONS } from '../../lib/icons/navigationIcons';

interface TopbarProjectBadgeProps {
  label: string;
}

export function TopbarProjectBadge({ label }: TopbarProjectBadgeProps) {
  const ProjectIcon = NAVIGATION_ICONS.projectBadge;

  return (
    <div
      className="topbar-project-indicator shell-polish-focus"
      title="Current project"
      data-testid="topbar-project-badge"
    >
      <ProjectIcon size={14} aria-hidden="true" />
      <span className="topbar-project-name">{label}</span>
    </div>
  );
}
