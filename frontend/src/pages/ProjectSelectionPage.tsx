import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { getProjects, getRuns } from '../api/client';
import { useAppStore } from '../store/appStore';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { Badge } from '../components/shared/Badge';
import { buildProjectPath } from '../utils/projectRoutes';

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
    if (run.project_id && !recentProjectIds.has(run.project_id)) {
      recentProjectIds.add(run.project_id);
      recentProjects.push({
        project_id: run.project_id,
        project_title: run.project_title,
        last_activity: run.created_at,
      });
    }
    if (recentProjects.length >= 5) break;
  }

  const handleSelectProject = (projectId: string, projectTitle?: string) => {
    setCurrentProject(projectId, projectTitle ?? projectId);
    navigate(buildProjectPath('/dashboard', projectId));
  };

  if (projectsQuery.isLoading && runsQuery.isLoading) {
    return <LoadingSpinner message="Loading projects..." />;
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Project Selection</h1>
          <p className="page-subtitle">Choose a project to work on, or start a new one</p>
        </div>
        <div className="page-actions">
          {currentProjectId && (
            <button className="btn btn-secondary" onClick={() => clearCurrentProject()}>
              Clear Current Project
            </button>
          )}
          <button className="btn btn-primary" onClick={() => navigate('/new-run')}>
            ✨ New Project
          </button>
        </div>
      </div>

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
            <div className="empty-state">
              <p className="text-muted">No projects yet. Start a new project to get going.</p>
              <button className="btn btn-primary" onClick={() => navigate('/new-run')} style={{ marginTop: '1rem' }}>
                ✨ Start a New Project
              </button>
            </div>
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
                        onClick={() => {
                          setCurrentProject(project);
                          navigate(buildProjectPath('/dashboard', project.project_id));
                        }}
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
