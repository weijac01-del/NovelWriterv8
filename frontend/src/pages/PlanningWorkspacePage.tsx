import { Link, useParams } from 'react-router-dom';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';

export function PlanningWorkspacePage() {
  const { runId } = useParams<{ runId: string }>();
  const { currentProjectId, requestedProjectId, resolution, hasProject } = useResolvedProject();

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Planning Studio"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  return (
    <div className="page-layout">
      <div className="page-header">
        <div>
          <h1 className="page-title">Planning handoff for this guided session</h1>
          <p className="page-subtitle">
            This run-scoped page is a support stop only. Continue actual planning edits in Planning Studio.
          </p>
        </div>
      </div>

      <div className="card">
        <div className="card-header">
          <div className="card-header-text">
            <h2 className="card-title">Planning Studio remains the editing home</h2>
            <p className="card-subtitle">
              Use Planning Studio to revise chapter packets and planning documents for this project. Keep this route for session context only.
            </p>
          </div>
        </div>
        <div className="card-body">
          <p className="text-sm text-muted" style={{ marginBottom: '1rem' }}>
            Guided Workflow can link here from a specific run, but ownership stays with Planning Studio.
            {runId ? ` Session reference: ${runId}.` : ''}
          </p>
          <div className="flex gap-2" style={{ flexWrap: 'wrap' }}>
            <Link className="btn btn-primary" to={buildProjectPath('/planning', currentProjectId)}>
              Open Planning Studio
            </Link>
            {runId ? (
              <Link className="btn btn-secondary" to={buildProjectPath(`/runs/${encodeURIComponent(runId)}`, currentProjectId)}>
                Back to session summary
              </Link>
            ) : null}
          </div>
        </div>
      </div>
    </div>
  );
}
