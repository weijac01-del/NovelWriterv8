import { useEffect, useCallback } from 'react';
import { Outlet, NavLink, useNavigate, useLocation } from 'react-router-dom';
import { useAppStore } from '../../store/appStore';
import type { PrimarySurface } from '../../store/appStore';
import { buildProjectRoute } from '../../utils/projectRoutes';

/**
 * LEVEL 1 — Global Rail items (always visible)
 */
const GLOBAL_NAV = [
  { to: '/projects', icon: '📚', label: 'Project Selection' },
  { to: '/new-run', icon: '✨', label: 'New Project' },
  { to: '/search', icon: '🔍', label: 'Search' },
  { to: '/settings', icon: '⚙️', label: 'Settings' },
];

/**
 * LEVEL 2 — Project Rail items (shown only when a project is selected)
 */
const PROJECT_NAV = [
  { to: '/dashboard', icon: '📊', label: 'Project Overview' },
  { to: '/runs', icon: '🧭', label: 'Workflow History' },
  { to: '/artifacts', icon: '📁', label: 'Documents' },
  { to: '/workstation', icon: '🖊️', label: 'Writing Studio' },
  { to: '/planning', icon: '📋', label: 'Planning Board' },
  { to: '/analytics', icon: '📈', label: 'Progress & Quality' },
];

/**
 * Maps route paths to canonical primary surfaces for reentry tracking.
 */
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
  if (to === '/projects') {
    return pathname === '/projects';
  }
  if (to === '/search') {
    return pathname === '/search';
  }
  return pathname === to || pathname.startsWith(`${to}/`);
}

/** Returns true if the current route is a project-scoped surface */
function isProjectSurface(pathname: string): boolean {
  return ['/dashboard', '/runs', '/workstation', '/planning', '/analytics'].some(
    (prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`),
  ) || pathname.startsWith('/editor');
}

export function AppLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const sidebarCollapsed = useAppStore((s) => s.sidebarCollapsed);
  const toggleSidebar = useAppStore((s) => s.toggleSidebar);
  const inspectorOpen = useAppStore((s) => s.inspectorOpen);
  const inspectorTitle = useAppStore((s) => s.inspectorTitle);
  const inspectorContent = useAppStore((s) => s.inspectorContent);
  const closeInspector = useAppStore((s) => s.closeInspector);
  const toasts = useAppStore((s) => s.toasts);
  const removeToast = useAppStore((s) => s.removeToast);
  const searchQuery = useAppStore((s) => s.searchQuery);
  const setSearchQuery = useAppStore((s) => s.setSearchQuery);
  const setLastSurface = useAppStore((s) => s.setLastSurface);
  const currentProjectId = useAppStore((s) => s.currentProjectId);
  const currentProjectTitle = useAppStore((s) => s.currentProjectTitle);

  const hasProject = !!currentProjectId;

  // Track last-used surface for reentry
  useEffect(() => {
    const surface = surfaceFromLocation(location.pathname, location.search);
    if (surface) setLastSurface(surface);
  }, [location.pathname, location.search, setLastSurface]);

  // Redirect to project selection if user navigates to a project surface without a project
  useEffect(() => {
    if (!hasProject && isProjectSurface(location.pathname)) {
      // Allow if there's a project_id query param (deep link) — the page will set context
      const params = new URLSearchParams(location.search);
      if (!params.get('project_id')) {
        navigate('/projects', { replace: true });
      }
    }
  }, [hasProject, location.pathname, location.search, navigate]);

  const handleKeyDown = useCallback(
    (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        const input = document.querySelector<HTMLInputElement>('.topbar-search-input');
        input?.focus();
      }
    },
    [],
  );

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  const handleProjectNavClick = () => (e: React.MouseEvent) => {
    if (!hasProject) {
      e.preventDefault();
      navigate('/projects');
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
      <div className="rail-stack">
        {/* Global Rail (Level 1) */}
        <aside className={`global-rail ${sidebarCollapsed ? 'collapsed' : ''}`}>
          <div className="sidebar-header">
            <span className="sidebar-logo-icon">📝</span>
            {!sidebarCollapsed && <span className="sidebar-logo">NovelWriter</span>}
          </div>
          <nav className="sidebar-nav">
            {GLOBAL_NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={() =>
                  `sidebar-link ${navItemIsActive(item.to, location.pathname, location.search) ? 'active' : ''}`
                }
              >
                <span className="sidebar-link-icon">{item.icon}</span>
                {!sidebarCollapsed && <span>{item.label}</span>}
              </NavLink>
            ))}
          </nav>
          <div className="sidebar-toggle">
            <button className="sidebar-toggle-btn" onClick={toggleSidebar}>
              {sidebarCollapsed ? '→' : '← Collapse'}
            </button>
          </div>
        </aside>

        <aside className={`project-rail ${sidebarCollapsed ? 'collapsed' : ''} ${hasProject ? '' : 'project-rail--empty'}`}>
          <div className="project-rail-header">
            {hasProject ? (
              <>
                <div className="project-context-label">Current Project</div>
                {!sidebarCollapsed ? (
                  <button
                    className="project-rail-project"
                    onClick={() => navigate('/projects')}
                    title={currentProjectTitle ?? currentProjectId ?? 'Current Project'}
                  >
                    <span className="sidebar-link-icon">📖</span>
                    <span className="project-context-name">{currentProjectTitle ?? currentProjectId}</span>
                  </button>
                ) : (
                  <button
                    className="project-rail-project project-rail-project--collapsed"
                    onClick={() => navigate('/projects')}
                    title={currentProjectTitle ?? currentProjectId ?? 'Current Project'}
                  >
                    <span className="sidebar-link-icon">📖</span>
                  </button>
                )}
              </>
            ) : (
              <>
                {!sidebarCollapsed && <div className="project-context-label">Current Project</div>}
                <div className="project-context-empty">
                  {!sidebarCollapsed && <div className="project-context-empty-text">Select a project to unlock project navigation</div>}
                  <button
                    className="btn btn-sm btn-ghost"
                    style={!sidebarCollapsed ? { marginTop: '0.5rem' } : undefined}
                    onClick={() => navigate('/projects')}
                    title="Select a project"
                  >
                    {sidebarCollapsed ? '📖' : 'Select a project'}
                  </button>
                </div>
              </>
            )}
          </div>

          <nav className="sidebar-nav project-rail-nav">
            {PROJECT_NAV.map((item) => {
              const to = hasProject && currentProjectId ? buildProjectRoute(item.to, currentProjectId) : item.to;
              return (
                <NavLink
                  key={`project-${item.to}`}
                  to={to}
                  onClick={handleProjectNavClick()}
                  className={() =>
                    `sidebar-link sidebar-link--project ${!hasProject ? 'sidebar-link--disabled' : ''} ${navItemIsActive(item.to, location.pathname, location.search) ? 'active' : ''}`
                  }
                >
                  <span className="sidebar-link-icon">{item.icon}</span>
                  {!sidebarCollapsed && <span>{item.label}</span>}
                </NavLink>
              );
            })}
          </nav>
        </aside>
      </div>

      {/* Main wrapper */}
      <div className="main-wrapper">
        {/* Topbar */}
        <header className="topbar">
          <form className="topbar-search" onSubmit={handleSearchSubmit}>
            <span className="topbar-search-icon">🔍</span>
            <input
              id="topbar-search"
              name="topbar_search"
              type="text"
              className="topbar-search-input"
              placeholder="Search documents and workflows…"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <span className="topbar-search-hint">⌘K</span>
          </form>
          <div className="topbar-actions">
            {hasProject && (
              <span className="topbar-project-indicator" onClick={() => navigate('/projects')} title="Change project">
                📖 {currentProjectTitle ?? currentProjectId}
              </span>
            )}
            <button
              className="btn btn-primary"
              onClick={() => navigate('/new-run')}
            >
              ✨ New Project
            </button>
          </div>
        </header>

        {/* Content area */}
        <div className="content-area">
          <main className="main-content">
            <Outlet />
          </main>

          {/* Inspector panel */}
          {inspectorOpen && (
            <aside className="inspector-panel">
              <div className="inspector-header">
                <h3 className="inspector-title">
                  {inspectorTitle === 'Artifact Quick View' ? 'Document Quick Preview' : inspectorTitle}
                </h3>
                <button className="inspector-close" onClick={closeInspector}>
                  ✕
                </button>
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

      {/* Toast container */}
      <div className="toast-container">
        {toasts.map((toast) => (
          <div key={toast.id} className={`toast toast-${toast.type}`}>
            <span className="toast-icon">{toastIcon(toast.type)}</span>
            <span className="toast-message">{toast.message}</span>
            <button
              className="toast-dismiss"
              onClick={() => removeToast(toast.id)}
            >
              ✕
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
