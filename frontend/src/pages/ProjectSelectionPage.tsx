import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate, useLocation } from 'react-router-dom';
import { getProjects, getRuns } from '../api/client';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { Badge } from '../components/shared/Badge';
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

function formatRelativeTime(dateStr: string): string {
  const date = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
  if (diffDays === 0) return 'Today';
  if (diffDays === 1) return 'Yesterday';
  if (diffDays < 7) return `${diffDays} days ago`;
  if (diffDays < 30) return `${Math.floor(diffDays / 7)} week${Math.floor(diffDays / 7) === 1 ? '' : 's'} ago`;
  return date.toLocaleDateString();
}

export function ProjectSelectionPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const queryClient = useQueryClient();
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const currentProjectId = useAppStore((s) => s.currentProjectId);
  const lastProjectId = useAppStore((s) => s.lastProjectId);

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

  // Build recent activity map
  const lastActivityMap = new Map<string, string>();
  for (const run of runs) {
    if (run.project_id && !lastActivityMap.has(run.project_id)) {
      lastActivityMap.set(run.project_id, run.created_at ?? '');
    }
  }

  // Find the last-worked-on project for welcome-back banner
  const lastProject = lastProjectId && lastProjectId !== currentProjectId
    ? projects.find((p) => p.project_id === lastProjectId) ?? null
    : null;
  const lastProjectActivity = lastProjectId ? lastActivityMap.get(lastProjectId) : undefined;

  const handleSelectProject = (projectId: string, projectTitle?: string) => {
    const selectedRecord = projects.find((p) => p.project_id === projectId);
    if (currentProjectId && currentProjectId !== projectId) {
      invalidateProjectScopedQueries(queryClient);
    }
    setCurrentProject(projectId, projectTitle ?? projectId);
    useModeStore.getState().setMode(selectedRecord?.workflow_mode ?? null);
    const params = new URLSearchParams(location.search);
    const returnTo = params.get('return_to');
    navigate(returnTo ?? buildProjectPath('/dashboard', projectId));
  };

  if (projectsQuery.isLoading && runsQuery.isLoading) {
    return <LoadingSpinner message="Loading projects…" />;
  }

  const hasProjects = projects.length > 0;

  return (
    <div>
      {/* ── Welcome Back Banner (returning users with a previous project) ── */}
      {lastProject && lastProjectActivity && (
        <div className="welcome-back-banner">
          <div className="welcome-back-text">
            <div className="welcome-back-title">Welcome back</div>
            <div className="welcome-back-meta">
              Last worked on <strong>{lastProject.title}</strong> — {formatRelativeTime(lastProjectActivity)}
            </div>
          </div>
          <button
            className="btn btn-primary btn-sm"
            onClick={() => handleSelectProject(lastProject.project_id, lastProject.title)}
          >
            Continue where you left off
          </button>
        </div>
      )}

      {/* ── Hero Section (empty state for new users) ── */}
      {!hasProjects && (
        <div className="hero-section">
          <h1 className="hero-title">Your next novel starts here</h1>
          <p className="hero-subtitle">
            From concept to manuscript — AI-powered, writer-governed.
            NovelWriter develops concepts, builds your Blueprint, plans chapters,
            drafts your manuscript, and runs Editorial Review — all automatically.
          </p>
          <div className="hero-actions">
            <button
              className="btn btn-primary btn-lg"
              onClick={() => navigate('/new-project')}
            >
              Create Your First Project
            </button>
          </div>
          <div className="hero-features">
            <div className="hero-feature">
              <div className="hero-feature-icon">💡</div>
              <div className="hero-feature-label">AI-Generated Concepts</div>
              <div className="hero-feature-desc">Multiple story concepts scored and ranked for you to choose from</div>
            </div>
            <div className="hero-feature">
              <div className="hero-feature-icon">📋</div>
              <div className="hero-feature-label">Governed Blueprint</div>
              <div className="hero-feature-desc">A detailed Novel Blueprint locks your vision as the governing baseline</div>
            </div>
            <div className="hero-feature">
              <div className="hero-feature-icon">📖</div>
              <div className="hero-feature-label">Full Manuscript</div>
              <div className="hero-feature-desc">Chapter planning, drafting, Editorial Review, and export — end to end</div>
            </div>
          </div>
        </div>
      )}

      {/* ── Current Project Card ── */}
      {currentProjectId && (() => {
        const currentRecord = projects.find((p) => p.project_id === currentProjectId);
        const title = currentRecord?.title ?? currentProjectId;
        return (
          <div className="card" style={{ marginBottom: 'var(--space-6)' }}>
            <div className="card-header">
              <div className="card-header-text">
                <h3 className="card-title">Current Project</h3>
                <p className="card-subtitle">Project-scoped surfaces stay anchored to this context until you switch.</p>
              </div>
              <div className="page-actions" style={{ display: 'flex', gap: 8 }}>
                <button
                  className="btn btn-primary btn-sm"
                  onClick={() => navigate(buildProjectPath('/dashboard', currentProjectId))}
                >
                  Open Project Overview
                </button>
              </div>
            </div>
            <div className="card-body">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
                <strong style={{ fontSize: 'var(--text-lg)' }}>{title}</strong>
                <Badge label="Current" variant="success" />
                {currentRecord?.status && (
                  <Badge label={currentRecord.status} variant={statusVariant(currentRecord.status)} />
                )}
                {currentRecord?.workflow_mode && (
                  <ModeIndicator mode={currentRecord.workflow_mode} compact />
                )}
              </div>
            </div>
          </div>
        );
      })()}

      {/* ── Project Cards Grid ── */}
      {hasProjects && (
        <>
          <div className="page-header" style={{ marginBottom: 'var(--space-4)' }}>
            <h2 className="page-title" style={{ fontSize: 'var(--text-xl)' }}>Your Projects</h2>
          </div>
          <div className="project-cards-grid">
            {projects.map((project) => {
              const activity = lastActivityMap.get(project.project_id);
              const isCurrent = project.project_id === currentProjectId;
              return (
                <button
                  key={project.project_id}
                  className="project-card"
                  onClick={() => handleSelectProject(project.project_id, project.title)}
                  style={isCurrent ? { borderColor: 'var(--color-primary)' } : undefined}
                >
                  <div className="project-card-title">{project.title}</div>
                  <div className="project-card-meta">
                    {project.created_at && <span>Created {new Date(project.created_at).toLocaleDateString()}</span>}
                    {activity && <span>Active {formatRelativeTime(activity)}</span>}
                  </div>
                  <div className="project-card-badges">
                    <Badge label={project.status} variant={statusVariant(project.status)} />
                    {project.workflow_mode && (
                      <ModeIndicator mode={project.workflow_mode} compact />
                    )}
                    {isCurrent && <Badge label="Current" variant="success" />}
                  </div>
                  <div className="project-card-action">
                    {isCurrent ? 'Open Project Overview →' : 'Open project →'}
                  </div>
                </button>
              );
            })}

            {/* Persistent "New Project" card */}
            <button
              className="project-card project-card--new"
              onClick={() => navigate('/new-project')}
            >
              <div className="project-card-new-icon">＋</div>
              <div className="project-card-title">New Project</div>
              <div className="project-card-meta" style={{ justifyContent: 'center' }}>
                <span>Start a new novel</span>
              </div>
            </button>
          </div>
        </>
      )}
    </div>
  );
}
