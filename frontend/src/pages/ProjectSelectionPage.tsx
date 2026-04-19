import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { getProjects, getRuns } from '../api/client';
import { useAppStore } from '../store/appStore';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { Badge } from '../components/shared/Badge';
import { buildProjectPath, rewriteProjectScopedPath } from '../utils/projectRoutes';
import { invalidateProjectScopedQueries } from '../utils/queryInvalidation';
import { useModeStore } from '../store/modeStore';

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

function formatModeLabel(mode?: string | null): string {
  return mode === 'quick_draft' ? 'Quick Draft' : 'Hybrid';
}

function formatStatusLabel(status?: string): string {
  switch (status) {
    case 'active': return 'In progress';
    case 'completed': return 'Completed';
    case 'archived': return 'Archived';
    default: return 'Status unknown';
  }
}

function projectStateSummary(project: {
  workflow_mode?: string | null;
  setup_context?: Record<string, string>;
}): string {
  const setup = project.setup_context ?? {};
  const setupFacts = [
    setup.genre ? `Genre: ${setup.genre}` : null,
    setup.structure_model ? `Structure: ${setup.structure_model}` : null,
    setup.target_chapters ? `Chapter target: ${setup.target_chapters}` : null,
    setup.target_word_count ? `Word target: ${setup.target_word_count}` : null,
  ].filter(Boolean);

  if (setupFacts.length > 0) {
    return `${setupFacts.join(' · ')} · Mode: ${formatModeLabel(project.workflow_mode)}`;
  }
  return `Mode: ${formatModeLabel(project.workflow_mode)} · Blueprint and planning details can be added anytime.`;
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
    setCurrentProject(selectedRecord ?? projectId, projectTitle ?? projectId);
    useModeStore.getState().setMode(selectedRecord?.workflow_mode ?? null);
    const params = new URLSearchParams(location.search);
    const returnTo = params.get('return_to');
    navigate(returnTo ? rewriteProjectScopedPath(returnTo, projectId) : buildProjectPath('/dashboard', projectId));
  };

  if (projectsQuery.isLoading && runsQuery.isLoading) {
    return <LoadingSpinner message="Loading projects…" />;
  }

  const hasProjects = projects.length > 0;
  const otherProjects = currentProjectId
    ? projects.filter((project) => project.project_id !== currentProjectId)
    : projects;

  return (
    <div className="projects-page">
      <div className="page-header projects-page-header">
        <div>
          <h1 className="page-title">Projects</h1>
          <p className="page-subtitle projects-page-subtitle">Choose a project to continue.</p>
          <p className="text-xs text-muted projects-page-helper">
            Need a new one? Use <strong>New Project</strong> in the rail.
          </p>
        </div>
      </div>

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
          <h1 className="hero-title">Start your first novel</h1>
          <p className="hero-subtitle">
            Create a project to begin planning, drafting, and refining your novel with structured guidance.
          </p>
          <div className="hero-actions">
            <Link to="/new-project" className="btn btn-primary hero-new-project-btn">
              New Project
            </Link>
          </div>
          <p className="text-xs text-muted hero-rail-hint">
            You can also use <strong>New Project</strong> in the left sidebar at any time.
          </p>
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
                <h3 className="card-title">Continue with</h3>
                <p className="card-subtitle">Jump back into the project already open in this session.</p>
              </div>
              <div className="page-actions" style={{ display: 'flex', gap: 8 }}>
                <button
                  className="btn btn-primary btn-sm"
                  onClick={() => navigate(buildProjectPath('/dashboard', currentProjectId))}
                >
                  Continue project
                </button>
              </div>
            </div>
            <div className="card-body">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
                <strong style={{ fontSize: 'var(--text-lg)' }}>{title}</strong>
                <Badge label="Current" variant="success" />
                {currentRecord?.status && (
                  <Badge label={formatStatusLabel(currentRecord.status)} variant={statusVariant(currentRecord.status)} />
                )}
              </div>
              {currentRecord && (
                <p className="project-card-summary" style={{ marginTop: '0.5rem' }}>
                  {projectStateSummary(currentRecord)}
                </p>
              )}
            </div>
          </div>
        );
      })()}

      {/* ── Project Cards Grid ── */}
      {otherProjects.length > 0 && (
        <>
          <div className="page-header" style={{ marginBottom: 'var(--space-4)' }}>
            <div>
              <h2 className="page-title" style={{ fontSize: 'var(--text-xl)' }}>Your Projects</h2>
              <p className="text-sm text-muted" style={{ marginTop: '0.25rem' }}>
                Pick up where you left off with your story world, planning, and chapter work.
              </p>
            </div>
          </div>
          <div className="project-cards-grid">
            {otherProjects.map((project) => {
              const activity = lastActivityMap.get(project.project_id);
              const isCurrent = project.project_id === currentProjectId;
              return (
                <article
                  key={project.project_id}
                  className="project-card"
                  style={isCurrent ? { borderColor: 'var(--color-primary)' } : undefined}
                >
                  <div className="project-card-title">{project.title}</div>
                  <div className="project-card-meta">
                    {project.created_at && <span className="project-card-meta-item">Started {new Date(project.created_at).toLocaleDateString()}</span>}
                    {activity && <span className="project-card-meta-item">Last activity {formatRelativeTime(activity)}</span>}
                  </div>
                  <p className="project-card-summary">{projectStateSummary(project)}</p>
                  <div className="project-card-badges">
                    <Badge label={formatStatusLabel(project.status)} variant={statusVariant(project.status)} />
                    {isCurrent && <Badge label="Current" variant="success" />}
                  </div>
                  <button
                    type="button"
                    className="btn btn-primary btn-sm project-card-open-button"
                    onClick={() => handleSelectProject(project.project_id, project.title)}
                    aria-label={`Continue project ${project.title}`}
                  >
                    Continue project
                  </button>
                </article>
              );
            })}

          </div>
        </>
      )}
    </div>
  );
}
