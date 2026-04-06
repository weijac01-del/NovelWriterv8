import { Link } from 'react-router-dom';
import { useResolvedProject } from '../../hooks/useResolvedProject';
import { useModeStore, isModeSupported } from '../../store/modeStore';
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
  const mode = useModeStore((s) => s.storedMode);

  if (!currentProjectId) return null;

  const modeLabel = mode == null
    ? '[Workflow mode unavailable]'
    : formatWorkflowMode(mode);
  const modeVariant = mode != null && isModeSupported(mode) ? 'info' : 'warning';

  return (
    <div className="workflow-context-rail" data-testid="workflow-context-rail">
      <div className="workflow-context-rail-item">
        <strong>{currentProjectTitle ?? currentProjectId}</strong>
      </div>
      <div className="workflow-context-rail-divider" />
      <div className="workflow-context-rail-item">
        <Badge label={modeLabel} variant={modeVariant} />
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
