import { useEffect, useCallback } from 'react';
import { Outlet, NavLink, useNavigate, useLocation } from 'react-router-dom';
import { useAppStore } from '../../store/appStore';
import { useResolvedProject } from '../../hooks/useResolvedProject';
import { buildProjectPath, isProjectFacingPath } from '../../utils/projectRoutes';
import type { PrimarySurface } from '../../store/appStore';
import { useProjectHandoffState } from '../../hooks/useProjectHandoffState';
import { formatProjectState } from '../../utils/displayLabels';

const GLOBAL_NAV = [
  { to: '/projects', icon: '📚', label: 'Project Selection' },
  { to: '/new-project', icon: '✨', label: 'New Project' },
  { to: '/search', icon: '🔍', label: 'Search' },
  { to: '/settings', icon: '⚙️', label: 'Settings' },
];

const PROJECT_NAV = [
  { to: '/dashboard', icon: '📊', label: 'Project Overview' },
  { to: '/runs', icon: '🧭', label: 'Workflow History' },
  { to: '/artifacts', icon: '📁', label: 'Documents' },
  { to: '/workstation', icon: '🖊️', label: 'Writing Studio' },
  { to: '/planning', icon: '📋', label: 'Planning Board' },
  { to: '/analytics', icon: '📈', label: 'Progress & Quality' },
];

const RETURN_TO_PARAM = 'return_to';
const PROJECT_GATE_PARAM = 'project_gate';

function surfaceFromLocation(pathname: string, search: string): PrimarySurface | null {
  const params = new URLSearchParams(search);
  const workstationPlanning = pathname.startsWith('/workstation') && params.get('tab') === 'planning';
  if (workstationPlanning || pathname === '/planning' || /^\/runs\/[^/]+\/planning(?:\/|$)/.test(pathname)) return 'planning-board';
  if (pathname.startsWith('/workstation') || pathname.startsWith('/editor')) return 'writing-studio';
  if (pathname.startsWith('/new-run') || pathname.startsWith('/runs')) return 'workflow';
  if (pathname === '/dashboard') return 'dashboard';
  return null;
}

function navItemIsActive(to: string, pathname: string, search: string): boolean {
  if (to === '/planning') {
    const params = new URLSearchParams(search);
    return pathname === '/planning'
      || /^\/runs\/[^/]+\/planning(?:\/|$)/.test(pathname)
      || (pathname.startsWith('/workstation') && params.get('tab') === 'planning');
  }
  if (to === '/workstation') {
    const params = new URLSearchParams(search);
    return (pathname.startsWith('/workstation') && params.get('tab') !== 'planning')
      || pathname.startsWith('/editor');
  }
  return pathname === to || pathname.startsWith(`${to}/`);
}

export function AppLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const globalRailCollapsed = useAppStore((s) => s.globalRailCollapsed);
  const projectRailCollapsed = useAppStore((s) => s.projectRailCollapsed);
  const toggleGlobalRail = useAppStore((s) => s.toggleGlobalRail);
  const toggleProjectRail = useAppStore((s) => s.toggleProjectRail);
  const setRailsCollapsed = useAppStore((s) => s.setRailsCollapsed);
  const inspectorOpen = useAppStore((s) => s.inspectorOpen);
  const inspectorTitle = useAppStore((s) => s.inspectorTitle);
  const inspectorContent = useAppStore((s) => s.inspectorContent);
  const closeInspector = useAppStore((s) => s.closeInspector);
  const toasts = useAppStore((s) => s.toasts);
  const removeToast = useAppStore((s) => s.removeToast);
  const searchQuery = useAppStore((s) => s.searchQuery);
  const setSearchQuery = useAppStore((s) => s.setSearchQuery);
  const setLastSurface = useAppStore((s) => s.setLastSurface);
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
  } = useResolvedProject();
  const activeProjectId = currentProjectId ?? requestedProjectId;
  const hasProject = resolution === 'resolved';
  const projectPathBlocked = isProjectFacingPath(location.pathname) && !hasProject;
  const { handoff } = useProjectHandoffState(hasProject ? activeProjectId : null);

  useEffect(() => {
    if (!projectPathBlocked || resolution === 'resolving') return;

    const currentDestination = `${location.pathname}${location.search}`;
    const params = new URLSearchParams();
    params.set(PROJECT_GATE_PARAM, '1');
    params.set(RETURN_TO_PARAM, currentDestination);

    navigate(`/projects?${params.toString()}`, { replace: true });
  }, [
    location.pathname,
    location.search,
    navigate,
    projectPathBlocked,
    resolution,
  ]);

  const gateParams = new URLSearchParams(location.search);
  const showProjectGateNotice = location.pathname === '/projects'
    && gateParams.get(PROJECT_GATE_PARAM) === '1'
    && !hasProject;

  useEffect(() => {
    const surface = surfaceFromLocation(location.pathname, location.search);
    if (surface) setLastSurface(surface);
  }, [location.pathname, location.search, setLastSurface]);

  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      const input = document.querySelector<HTMLInputElement>('.topbar-search-input');
      input?.focus();
    }
  }, []);

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth < 980) {
        setRailsCollapsed(true);
      }
    };
    handleResize();
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, [setRailsCollapsed]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
    } else {
      navigate('/search');
    }
  };

  const toastIcon = (type: string) => {
    switch (type) {
      case 'success': return '✓';
      case 'error': return '✕';
      case 'warning': return '⚠';
      default: return 'ℹ';
    }
  };

  return (
    <div className="app-layout">
      <aside className={`global-rail ${globalRailCollapsed ? 'collapsed' : ''}`}>
        <div className="sidebar-header">
          <span className="sidebar-logo-icon">📝</span>
          {!globalRailCollapsed && <span className="sidebar-logo">NovelWriter</span>}
        </div>
        <nav className="sidebar-nav">
          {GLOBAL_NAV.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={() => `sidebar-link ${navItemIsActive(item.to, location.pathname, location.search) ? 'active' : ''}`}
            >
              <span className="sidebar-link-icon">{item.icon}</span>
              {!globalRailCollapsed && <span>{item.label}</span>}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-toggle">
          <button className="sidebar-toggle-btn" onClick={toggleGlobalRail}>
            {globalRailCollapsed ? '→ Expand' : '← Collapse'}
          </button>
        </div>
      </aside>

      <aside className={`project-rail ${projectRailCollapsed ? 'collapsed' : ''} ${hasProject ? '' : 'disabled'}`}>
        <div className="project-rail-header">
          {!projectRailCollapsed && <div className="project-rail-title">Current Project</div>}
          <button className="project-rail-switch" onClick={() => navigate('/projects')} title="Change project">
            {projectRailCollapsed ? '📖' : (currentProjectTitle ?? activeProjectId ?? 'Select Project')}
          </button>
          {/* Phase 6: Project state indicator */}
          {!projectRailCollapsed && hasProject && handoff && (
            <div className="project-rail-status" data-testid="project-state-indicator">
              <span className={`project-state-dot project-state-dot--${handoff.workflow_status}`} />
              <span className="project-state-label">{formatProjectState(handoff.workflow_status)}</span>
              {handoff.has_editorial_issues && <span className="project-state-badge" title="Editorial issues need attention">⚠️</span>}
              {handoff.is_export_ready && <span className="project-state-badge" title="Ready for export">✅</span>}
            </div>
          )}
        </div>
        {hasProject ? (
          <nav className="sidebar-nav">
            {PROJECT_NAV.map((item) => (
              <NavLink
                key={`project-${item.to}`}
                to={buildProjectPath(item.to, activeProjectId)}
                className={() =>
                  `sidebar-link sidebar-link--project ${navItemIsActive(item.to, location.pathname, location.search) ? 'active' : ''}`
                }
              >
                <span className="sidebar-link-icon">{item.icon}</span>
                {!projectRailCollapsed && <span>{item.label}</span>}
              </NavLink>
            ))}
          </nav>
        ) : (
          !projectRailCollapsed && (
            <div className="project-context-empty">
              <div className="project-context-empty-text">
                {resolution === 'invalid' && isProjectFacingPath(location.pathname)
                  ? 'This route does not resolve to a valid project.'
                  : 'Select a project to unlock project navigation.'}
              </div>
              <button className="btn btn-sm btn-ghost" style={{ marginTop: '0.5rem' }} onClick={() => navigate('/projects')}>
                Choose project
              </button>
            </div>
          )
        )}
        <div className="sidebar-toggle">
          <button className="sidebar-toggle-btn" onClick={toggleProjectRail}>
            {projectRailCollapsed ? '→ Expand' : '← Collapse'}
          </button>
        </div>
      </aside>

      <div className="main-wrapper">
        <header className="topbar">
          <form className="topbar-search" onSubmit={handleSearchSubmit}>
            <span className="topbar-search-icon">🔍</span>
            <input
              id="topbar-search"
              name="topbar_search"
              type="text"
              className="topbar-search-input"
              placeholder="Search across projects, runs, and documents…"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <span className="topbar-search-hint">⌘K</span>
          </form>
          <div className="topbar-actions">
            {hasProject && (
              <span className="topbar-project-indicator" onClick={() => navigate('/projects')} title="Change project">
                📖 {currentProjectTitle ?? activeProjectId}
              </span>
            )}
            <button className="btn btn-primary" onClick={() => navigate('/new-project')}>
              ✨ New Project
            </button>
          </div>
        </header>

        <div className="content-area">
          <main className="main-content">
            {showProjectGateNotice && (
              <div className="project-context-empty" data-testid="project-gate-notice">
                <div className="project-context-empty-text">Select or create project first.</div>
              </div>
            )}
            <Outlet />
          </main>

          {inspectorOpen && (
            <aside className="inspector-panel">
              <div className="inspector-header">
                <h3 className="inspector-title">
                  {inspectorTitle === 'Artifact Quick View' ? 'Document Quick Preview' : inspectorTitle}
                </h3>
                <button className="inspector-close" onClick={closeInspector}>✕</button>
              </div>
              <div className="inspector-body">
                {typeof inspectorContent === 'string' ? (
                  <p className="text-sm">{inspectorContent}</p>
                ) : inspectorContent && typeof inspectorContent === 'object' ? (
                  <div className="structured-data">
                    {Object.entries(inspectorContent as Record<string, unknown>).map(([key, value]) => (
                      <div key={key} className="structured-data-row">
                        <span className="structured-data-key">{key.replace(/_/g, ' ')}</span>
                        <span className="structured-data-value">
                          {value == null ? '—' : typeof value === 'object' ? JSON.stringify(value) : String(value)}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-sm text-muted">No content to display.</p>
                )}
              </div>
            </aside>
          )}
        </div>
      </div>

      <div className="toast-container">
        {toasts.map((toast) => (
          <div key={toast.id} className={`toast toast-${toast.type}`}>
            <span className="toast-icon">{toastIcon(toast.type)}</span>
            <span className="toast-message">{toast.message}</span>
            <button className="toast-dismiss" onClick={() => removeToast(toast.id)}>✕</button>
          </div>
        ))}
      </div>
    </div>
  );
}
