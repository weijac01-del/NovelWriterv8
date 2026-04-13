import { Navigate } from 'react-router-dom';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';

export function PlanningWorkspacePage() {
  const { currentProjectId, requestedProjectId, resolution, hasProject } = useResolvedProject();

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Planning Studio"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  return <Navigate to={buildProjectPath('/planning', currentProjectId)} replace />;
}
