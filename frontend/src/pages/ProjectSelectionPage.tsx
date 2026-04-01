import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate, useLocation } from 'react-router-dom';
import { getProjects, getRuns } from '../api/client';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { Badge } from '../components/shared/Badge';
import { Card } from '../components/shared/Card';
import { EmptyState } from '../components/shared/EmptyState';
import ModeIndicator from '../components/shared/ModeIndicator';
import { buildProjectPath } from '../utils/projectRoutes';
import { invalidateProjectScopedQueries } from '../utils/queryInvalidation';

function statusVariant(status?: string) {
  switch (status) {
    case 'active': return 'success' as const;
    case 'completed': return 'info' as const;
    case 'archived': return 'neutral' as const;
    default: return 'neutral' as const;
  }
}

export function ProjectSelectionPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const queryClient = useQueryClient();
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const clearCurrentProject = useAppStore((s) => s.clearCurrentProject);
  const currentProjectId = useAppStore((s) => s.currentProjectId);

  const projectsQuery = useQuery({
    queryKey: ['projects'],
    queryFn: getProjects,
  });

  const runsQuery = useQuery({
    queryKey: ['runs'],
    queryFn: () => getRuns(),
  });

  const projects = projectsQuery.data?.projects ?? [];
  const runs = runsQuery.data?.runs ?? [];

  const recentProjectIds = new Set<string>();
  const recentProjects: Array<{ project_id: string; project_title?: string; last_activity?: string }> = [];
  for (const run of runs) {
    if (run.project_id && !recentProjectIds.has(run.project_id) && run.project_id !== currentProjectId) {
      recentProjectIds.add(run.project_id);
      recentProjects.push({
        project_id: run.project_id,
        project_title: run.project_title,
        last_activity: run.created_at,
      });
    }
    if (recentProjects.length >= 5) break;
  }
  const currentProjectRecord = currentProjectId
    ? projects.find((project) => project.project_id === currentProjectId)
    : null;
  const currentRecentProject = currentProjectId
    ? recentProjects.find((project) => project.project_id === currentProjectId)
    : null;
  const currentProjectTitle = currentProjectRecord?.title
    ?? currentRecentProject?.project_title
    ?? currentProjectId;
  const currentProjectStatus = currentProjectRecord?.status ?? null;

  const handleSelectProject = (projectId: string, projectTitle?: string) => {
    const selectedRecord = projects.find((p) => p.project_id === projectId);
    // Invalidate project-scoped caches when switching to a different project
    if (currentProjectId && currentProjectId !== projectId) {
      invalidateProjectScopedQueries(queryClient);
    }
    setCurrentProject(projectId, projectTitle ?? projectId);
    // Hydrate mode store when selecting a project
    useModeStore.getState().setMode(selectedRecord?.workflow_mode ?? null);
    // Replay return_to if set by the project gate redirect, otherwise go to dashboard
    const params = new URLSearchParams(location.search);
    const returnTo = params.get('return_to');
    navigate(returnTo ?? buildProjectPath('/dashboard', projectId));
  };

  if (projectsQuery.isLoading && runsQuery.isLoading) {
    return <LoadingSpinner message="Loading projects..." />;
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Project Selection</h1>
          <p className="page-subtitle">Choose a project to establish current project context, or start a new one.</p>
          <p className="project-selection-intro">
            Project Overview, Workflow History, Documents, Writing Studio, Planning Board, and
            Progress &amp; Quality all reopen against the project you select here.
          </p>
        </div>
        <div className="page-actions">
          <button className="btn btn-primary" onClick={() => navigate('/new-project')}>
            ✨ New Project
          </button>
        </div>
      </div>

      {currentProjectId && (
        <Card
          className="project-context-summary"
          title="Current project"
          subtitle="Project-scoped surfaces stay anchored to this context until you switch or clear it."
          actions={(
            <>
              <button
                className="btn btn-secondary"
                onClick={() => navigate(buildProjectPath('/dashboard', currentProjectId))}
              >
                Open Project Overview
              </button>
              <button className="btn btn-ghost" onClick={() => clearCurrentProject()}>
                Clear Current Project
              </button>
            </>
          )}
        >
          <div className="project-context-summary__content">
            <div className="project-context-summary__title-row">
              <div className="project-context-summary__title">{currentProjectTitle}</div>
              <Badge label="Current" variant="success" />
              {currentProjectStatus && (
                <Badge label={currentProjectStatus} variant={statusVariant(currentProjectStatus)} />
              )}
              {currentProjectRecord?.workflow_mode && (
                <ModeIndicator mode={currentProjectRecord.workflow_mode} compact />
              )}
            </div>
            <div className="project-context-summary__meta">
              <span className="text-mono text-sm">{currentProjectId}</span>
            </div>
            <p className="project-context-summary__note">
              Use this project as the explicit home for guided workflows, document review,
              planning, and quality checks. Switch projects here any time to keep views isolated.
            </p>
          </div>
        </Card>
      )}

      {recentProjects.length > 0 && (
        <div className="card" style={{ marginBottom: '1.5rem' }}>
          <div className="card-header">
            <h3 className="card-title">Recent Projects</h3>
          </div>
          <div className="card-body">
            <div className="project-selection-grid">
              {recentProjects.map((rp) => (
                <button
                  key={rp.project_id}
                  className={`project-selection-card ${currentProjectId === rp.project_id ? 'project-selection-card--active' : ''}`}
                  onClick={() => handleSelectProject(rp.project_id, rp.project_title)}
                >
                  <div className="project-selection-card-title">
                    {rp.project_title ?? rp.project_id}
                  </div>
                  <div className="project-selection-card-id text-mono text-sm text-muted">
                    {rp.project_id}
                  </div>
                  {rp.last_activity && (
                    <div className="project-selection-card-meta text-xs text-muted">
                      Last active: {new Date(rp.last_activity).toLocaleDateString()}
                    </div>
                  )}
                  {currentProjectId === rp.project_id && (
                    <Badge label="Current" variant="success" />
                  )}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      <div className="card">
        <div className="card-header">
          <h3 className="card-title">All Projects</h3>
        </div>
        <div className="card-body">
          {projects.length === 0 && recentProjects.length === 0 ? (
            <EmptyState
              message="No projects yet. Start a new project to establish project context and open the guided Workflow."
              action={{
                label: '✨ Start a New Project',
                onClick: () => navigate('/new-project'),
              }}
            />
          ) : projects.length === 0 ? (
            <p className="text-sm text-muted">
              No registered projects found. Select a recent project above, or start a new one.
            </p>
          ) : (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Project</th>
                  <th>Status</th>
                  <th>Created</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {projects.map((project) => (
                  <tr key={project.project_id}>
                    <td>
                      <div>
                        <strong>{project.title}</strong>
                        <div className="text-mono text-xs text-muted">{project.project_id}</div>
                      </div>
                    </td>
                    <td>
                      <Badge label={project.status} variant={statusVariant(project.status)} />
                    </td>
                    <td className="text-sm text-muted">
                      {project.created_at ? new Date(project.created_at).toLocaleDateString() : '—'}
                    </td>
                    <td>
                      <button
                        className={`btn btn-sm ${currentProjectId === project.project_id ? 'btn-secondary' : 'btn-primary'}`}
                        onClick={() => handleSelectProject(project.project_id, project.title)}
                      >
                        {currentProjectId === project.project_id ? 'Current' : 'Select'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}
