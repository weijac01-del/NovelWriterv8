import { useEffect, useCallback, useRef } from 'react';
import { Outlet, NavLink, useNavigate, useLocation } from 'react-router-dom';
import { motion, useReducedMotion } from 'framer-motion';
import { toast } from 'sonner';
import { useAppStore } from '../../store/appStore';
import { useResolvedProject } from '../../hooks/useResolvedProject';
import { buildProjectPath, isProjectFacingPath } from '../../utils/projectRoutes';
import type { PrimarySurface } from '../../store/appStore';
import { useProjectHandoffState } from '../../hooks/useProjectHandoffState';
import { formatProjectState } from '../../utils/displayLabels';
import { GLOBAL_NAV_ITEMS, PROJECT_NAV_ITEMS } from './navigationContract';
import { CommandPalette } from '../command/CommandPalette';
import { NAVIGATION_ICONS } from '../../lib/icons/navigationIcons';
import { TopbarCommandTrigger } from './TopbarCommandTrigger';
import { TopbarProjectBadge } from './TopbarProjectBadge';

const RETURN_TO_PARAM = 'return_to';
const PROJECT_GATE_PARAM = 'project_gate';
const DEEP_WORKSPACE_PREFIXES = ['/workstation', '/editor', '/planning'];

function isDeepWorkspacePath(pathname: string): boolean {
  return DEEP_WORKSPACE_PREFIXES.some((prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`));
}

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
    return (pathname.startsWith('/workstation') && params.get('tab') !== 'planning') || pathname.startsWith('/editor');
  }
  if (to === '/runs') {
    /* Exclude /runs/:id/planning — that belongs to Planning Board, not Workflow History */
    return (pathname === '/runs' || pathname.startsWith('/runs/'))
      && !/^\/runs\/[^/]+\/planning(?:\/|$)/.test(pathname);
  }
  return pathname === to || pathname.startsWith(`${to}/`);
}

function formatInspectorValue(value: unknown): string {
  if (value == null) return '—';
  if (Array.isArray(value)) return value.length ? `${value.length} item${value.length === 1 ? '' : 's'}` : 'None';
  if (typeof value === 'object') return 'View details in the corresponding page section.';
  return String(value);
}

function currentSurfaceLabel(pathname: string, search: string): string | null {
  for (const item of PROJECT_NAV_ITEMS) {
    if (navItemIsActive(item.to, pathname, search)) return item.label;
  }
  for (const item of GLOBAL_NAV_ITEMS) {
    if (navItemIsActive(item.to, pathname, search)) return item.label;
  }
  return null;
}

export function AppLayout() {
  const navigate = useNavigate();
  const location = useLocation();
  const reduceMotion = useReducedMotion();
  const globalRailCollapsed = useAppStore((s) => s.globalRailCollapsed);
  const projectRailCollapsed = useAppStore((s) => s.projectRailCollapsed);
  const toggleGlobalRail = useAppStore((s) => s.toggleGlobalRail);
  const toggleProjectRail = useAppStore((s) => s.toggleProjectRail);
  const setRailsCollapsed = useAppStore((s) => s.setRailsCollapsed);
  const setProjectRailUserCollapsed = useAppStore((s) => s.setProjectRailUserCollapsed);
  const inspectorOpen = useAppStore((s) => s.inspectorOpen);
  const inspectorTitle = useAppStore((s) => s.inspectorTitle);
  const inspectorContent = useAppStore((s) => s.inspectorContent);
  const closeInspector = useAppStore((s) => s.closeInspector);
  const toasts = useAppStore((s) => s.toasts);
  const removeToast = useAppStore((s) => s.removeToast);
  const setLastSurface = useAppStore((s) => s.setLastSurface);
  const clearCurrentProject = useAppStore((s) => s.clearCurrentProject);
  const commandPaletteOpen = useAppStore((s) => s.commandPaletteOpen);
  const openCommandPalette = useAppStore((s) => s.openCommandPalette);
  const closeCommandPalette = useAppStore((s) => s.closeCommandPalette);
  const { currentProjectId, currentProjectTitle, requestedProjectId, resolution } = useResolvedProject();
  const activeProjectId = currentProjectId ?? requestedProjectId;
  const hasProject = resolution === 'resolved';
  const projectPathBlocked = isProjectFacingPath(location.pathname) && !hasProject;
  const { handoff } = useProjectHandoffState(hasProject ? activeProjectId : null);

  const shownToastIds = useRef(new Set<string>());
  useEffect(() => {
    for (const t of toasts) {
      if (shownToastIds.current.has(t.id)) continue;
      shownToastIds.current.add(t.id);
      toast[t.type === 'warning' ? 'warning' : t.type === 'success' ? 'success' : t.type === 'error' ? 'error' : 'info'](t.message, {
        id: t.id,
        onDismiss: () => removeToast(t.id),
      });
    }
  }, [toasts, removeToast]);

  const surfaceLabel = currentSurfaceLabel(location.pathname, location.search);
  const prevPathRef = useRef(location.pathname);
  useEffect(() => {
    const wasDeep = isDeepWorkspacePath(prevPathRef.current);
    const isDeep = isDeepWorkspacePath(location.pathname);
    prevPathRef.current = location.pathname;
    if (isDeep && !wasDeep) setProjectRailUserCollapsed(true);
  }, [location.pathname, setProjectRailUserCollapsed]);

  useEffect(() => {
    if (!projectPathBlocked || resolution === 'resolving') return;
    const currentDestination = `${location.pathname}${location.search}`;
    const params = new URLSearchParams();
    params.set(PROJECT_GATE_PARAM, '1');
    params.set(RETURN_TO_PARAM, currentDestination);
    navigate(`/projects?${params.toString()}`, { replace: true });
  }, [location.pathname, location.search, navigate, projectPathBlocked, resolution]);

  const gateParams = new URLSearchParams(location.search);
  const showProjectGateNotice = location.pathname === '/projects' && gateParams.get(PROJECT_GATE_PARAM) === '1' && !hasProject;

  useEffect(() => {
    const surface = surfaceFromLocation(location.pathname, location.search);
    if (surface) setLastSurface(surface);
  }, [location.pathname, location.search, setLastSurface]);

  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      openCommandPalette();
    }
  }, [openCommandPalette]);

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  useEffect(() => {
    const handleResize = () => setRailsCollapsed(window.innerWidth < 980);
    handleResize();
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, [setRailsCollapsed]);

  const projectNavGroups: Array<{ label: string; items: typeof PROJECT_NAV_ITEMS }> = [
    { label: 'Create', items: PROJECT_NAV_ITEMS.filter((item) => item.to === '/workstation' || item.to === '/planning') },
    { label: 'Browse', items: PROJECT_NAV_ITEMS.filter((item) => item.to === '/dashboard' || item.to === '/runs' || item.to === '/artifacts') },
    { label: 'Analyze', items: PROJECT_NAV_ITEMS.filter((item) => item.to === '/analytics') },
  ];

  const ChevronGlobal = globalRailCollapsed ? NAVIGATION_ICONS.chevronRight : NAVIGATION_ICONS.chevronLeft;
  const ChevronProject = projectRailCollapsed ? NAVIGATION_ICONS.chevronRight : NAVIGATION_ICONS.chevronLeft;
  const ProjectBadgeIcon = NAVIGATION_ICONS.projectBadge;
  const StatusWarning = NAVIGATION_ICONS.statusWarning;
  const StatusOk = NAVIGATION_ICONS.statusOk;
  const handleProjectSelection = useCallback(() => {
    clearCurrentProject();
    navigate('/projects');
  }, [clearCurrentProject, navigate]);

  return (
    <div className="app-layout">
      <motion.aside className={`global-rail ${globalRailCollapsed ? 'collapsed' : ''}`} data-testid="global-rail" layout transition={{ duration: reduceMotion ? 0 : 0.15 }}>
        <div className="sidebar-header">
          <div className="sidebar-brand">
            <span className="sidebar-logo-icon" aria-hidden="true">NW</span>
            {!globalRailCollapsed && <span className="sidebar-logo">NovelWriter</span>}
          </div>
          <button
            className="sidebar-header-toggle shell-polish-focus"
            onClick={toggleGlobalRail}
            aria-label={globalRailCollapsed ? 'Expand global navigation' : 'Collapse global navigation'}
            title={globalRailCollapsed ? 'Expand global navigation' : 'Collapse global navigation'}
          >
            <ChevronGlobal size={16} />
          </button>
        </div>
        <nav className="sidebar-nav" aria-label="Global navigation">
          {GLOBAL_NAV_ITEMS.map((item) => {
            const Icon = NAVIGATION_ICONS[item.icon];
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={item.to === '/projects' ? (event) => {
                  event.preventDefault();
                  handleProjectSelection();
                } : undefined}
                className={() => `sidebar-link shell-polish-focus ${navItemIsActive(item.to, location.pathname, location.search) ? 'active' : ''}`}
                title={item.tooltip}
                aria-label={item.ariaLabel}
                aria-current={navItemIsActive(item.to, location.pathname, location.search) ? 'page' : undefined}
              >
                <span className="sidebar-link-icon" aria-hidden="true"><Icon size={16} /></span>
                {!globalRailCollapsed && <span className="sidebar-link-label">{item.label}</span>}
                {globalRailCollapsed && <span className="sidebar-link-collapsed-label">{item.label}</span>}
              </NavLink>
            );
          })}
        </nav>
      </motion.aside>

        <motion.aside className={`project-rail ${projectRailCollapsed ? 'collapsed' : ''} ${hasProject ? '' : 'disabled'}`} data-testid="project-rail" layout transition={{ duration: reduceMotion ? 0 : 0.15 }}>
          <div className="project-rail-header">
            <div className="project-rail-header-row">
              {!projectRailCollapsed && <div className="project-rail-title">Current Project</div>}
              <button
                className="sidebar-header-toggle shell-polish-focus"
                onClick={toggleProjectRail}
                aria-label={projectRailCollapsed ? 'Expand project navigation' : 'Collapse project navigation'}
                title={projectRailCollapsed ? 'Expand project navigation' : 'Collapse project navigation'}
              >
                <ChevronProject size={16} />
              </button>
            </div>
            <div
             className={`project-rail-current ${projectRailCollapsed ? 'project-rail-current--icon' : ''}`}
             title="Current project"
             aria-label={projectRailCollapsed ? 'Current project' : undefined}
             data-testid="project-rail-current-project"
            >
             {projectRailCollapsed ? <ProjectBadgeIcon size={16} aria-hidden="true" /> : <span className="project-rail-current-name">{currentProjectTitle ?? activeProjectId ?? 'No project selected'}</span>}
            </div>
           {!projectRailCollapsed && hasProject && handoff && (
             <div className="project-rail-status" data-testid="project-state-indicator">
              <span className={`project-state-dot project-state-dot--${handoff.workflow_status}`} />
              <span className="project-state-label">{formatProjectState(handoff.workflow_status)}</span>
              {handoff.has_editorial_issues && <StatusWarning size={14} aria-label="Editorial issues" />}
              {handoff.is_export_ready && <StatusOk size={14} aria-label="Export ready" />}
            </div>
          )}
        </div>
        {hasProject ? (
          <nav className="sidebar-nav" aria-label="Project navigation">
            {projectNavGroups.map((group) => (
              <div key={group.label} className="sidebar-nav-group">
                {!projectRailCollapsed && <div className="sidebar-section-label">{group.label}</div>}
                {group.items.map((item) => {
                  const Icon = NAVIGATION_ICONS[item.icon];
                  return (
                    <NavLink
                      key={`project-${item.to}`}
                      to={buildProjectPath(item.to, activeProjectId)}
                      className={() => `sidebar-link shell-polish-focus sidebar-link--project ${navItemIsActive(item.to, location.pathname, location.search) ? 'active' : ''}`}
                      title={item.tooltip}
                      aria-label={item.ariaLabel}
                      aria-current={navItemIsActive(item.to, location.pathname, location.search) ? 'page' : undefined}
                    >
                      <span className="sidebar-link-icon" aria-hidden="true"><Icon size={16} /></span>
                      {!projectRailCollapsed && <span className="sidebar-link-label">{item.label}</span>}
                      {projectRailCollapsed && <span className="sidebar-link-collapsed-label">{item.label}</span>}
                    </NavLink>
                  );
                })}
                {!projectRailCollapsed && <div className="sidebar-divider" />}
              </div>
            ))}
          </nav>
        ) : !projectRailCollapsed && (
          <div className="project-context-empty">
            <div className="project-context-empty-text">{resolution === 'invalid' && isProjectFacingPath(location.pathname) ? 'This route does not resolve to a valid project.' : 'Use Project Selection in the global rail to choose a project.'}</div>
          </div>
        )}
      </motion.aside>

      <div className="main-wrapper">
        <header className="topbar">
          <div className="topbar-surface">{surfaceLabel && <span className="topbar-surface-label" data-testid="topbar-surface-label">{surfaceLabel}</span>}</div>
          <TopbarCommandTrigger onClick={openCommandPalette} />
          <div className="topbar-actions">
            {hasProject && <TopbarProjectBadge label={currentProjectTitle ?? activeProjectId ?? 'Active project'} />}
          </div>
        </header>

        <div className="content-area">
          <main className="main-content">
            {showProjectGateNotice && <div className="project-context-empty" data-testid="project-gate-notice"><div className="project-context-empty-text">Select a project first. Use New Project in the global rail to create one.</div></div>}
            <Outlet />
          </main>

          {inspectorOpen && (
            <aside className="inspector-panel">
              <div className="inspector-header">
                <h3 className="inspector-title">{inspectorTitle === 'Artifact Quick View' ? 'Document Quick Preview' : inspectorTitle}</h3>
                <button className="inspector-close" onClick={closeInspector} aria-label="Close inspector">✕</button>
              </div>
              <div className="inspector-body">
                {typeof inspectorContent === 'string' ? <p className="text-sm">{inspectorContent}</p> : inspectorContent && typeof inspectorContent === 'object' ? (
                  <div className="structured-data">
                    {Object.entries(inspectorContent as Record<string, unknown>).map(([key, value]) => (
                      <div key={key} className="structured-data-row">
                        <span className="structured-data-key">{key.replace(/_/g, ' ')}</span>
                        <span className="structured-data-value">{formatInspectorValue(value)}</span>
                      </div>
                    ))}
                  </div>
                ) : <p className="text-sm text-muted">No content to display.</p>}
              </div>
            </aside>
          )}
        </div>
      </div>

      <CommandPalette isOpen={commandPaletteOpen} onClose={closeCommandPalette} activeProjectId={activeProjectId} currentProjectTitle={currentProjectTitle ?? undefined} />
    </div>
  );
}
