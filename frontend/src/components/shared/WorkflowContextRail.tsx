import { Link } from 'react-router-dom';
import { useResolvedProject } from '../../hooks/useResolvedProject';
import { useModeStore } from '../../store/modeStore';
import { formatWorkflowMode } from '../../utils/displayLabels';
import { buildProjectPath } from '../../utils/projectRoutes';
import { Badge } from './Badge';

/**
 * Mandatory shared context rail for Workflow-focused views.
 * Renders the current project title, active mode, and quick links to
 * Writing Studio and Planning Board when project context is resolved.
 */
export function WorkflowContextRail() {
  const { currentProjectId, currentProjectTitle } = useResolvedProject();
  const storedMode = useModeStore((s) => s.storedMode);
  const hydrated = useModeStore((s) => s.hydrated);

  if (!currentProjectId) return null;

  const modeLabel = hydrated && storedMode ? formatWorkflowMode(storedMode) : 'Mode unavailable';

  return (
    <div className="workflow-context-rail" data-testid="workflow-context-rail">
      <div className="workflow-context-rail-item">
        <strong>{currentProjectTitle ?? currentProjectId}</strong>
      </div>
      <div className="workflow-context-rail-divider" />
      <div className="workflow-context-rail-item">
        <Badge label={modeLabel} variant="info" />
      </div>
      <div className="workflow-context-rail-actions">
        <Link
          to={buildProjectPath('/workstation', currentProjectId)}
          className="btn btn-ghost btn-sm"
        >
          Writing Studio
        </Link>
        <Link
          to={buildProjectPath('/planning', currentProjectId)}
          className="btn btn-ghost btn-sm"
        >
          Planning Board
        </Link>
      </div>
    </div>
  );
}
