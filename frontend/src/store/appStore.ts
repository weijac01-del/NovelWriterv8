import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { ProjectRecord } from '../types/api';

export interface Toast {
  id: string;
  message: string;
  type: 'success' | 'error' | 'info' | 'warning';
}

/**
 * Canonical primary surfaces the user may navigate between.
 * Matches architecture canon: Home, Blueprint, Writing Studio, Planning Studio, Export.
 */
export type PrimarySurface = 'workflow' | 'writing-studio' | 'planning-studio' | 'dashboard' | 'blueprint' | 'export';

/**
 * Maps a persisted primary surface to the corresponding route path for session reentry.
 */
export function reentryPathForSurface(surface: PrimarySurface): string {
  switch (surface) {
    case 'writing-studio': return '/workstation';
    case 'planning-studio': return '/planning';
    case 'workflow': return '/runs';
    case 'blueprint': return '/blueprint';
    case 'export': return '/export';
    case 'dashboard':
    default:
      return '/dashboard';
  }
}

interface AppState {
  inspectorOpen: boolean;
  inspectorTitle: string;
  inspectorContent: unknown;
  openInspector: (title: string, content: unknown) => void;
  closeInspector: () => void;

  commandPaletteOpen: boolean;
  openCommandPalette: () => void;
  closeCommandPalette: () => void;

  toasts: Toast[];
  addToast: (message: string, type: Toast['type']) => void;
  removeToast: (id: string) => void;

  /** Theme preference: 'light', 'dark', or 'system' (follows OS). */
  theme: 'light' | 'dark' | 'system';
  setTheme: (theme: 'light' | 'dark' | 'system') => void;

  searchOpen: boolean;
  searchQuery: string;
  setSearchOpen: (open: boolean) => void;
  setSearchQuery: (q: string) => void;

  /** Legacy combined collapse state kept for compatibility. */
  sidebarCollapsed: boolean;
  /** Global rail collapsed state. */
  globalRailCollapsed: boolean;
  /** Project rail collapsed state. */
  projectRailCollapsed: boolean;
  /** User-selected global rail collapse preference (independent from responsive auto-collapse). */
  globalRailUserCollapsed: boolean;
  /** User-selected project rail collapse preference (independent from responsive auto-collapse). */
  projectRailUserCollapsed: boolean;
  /** Whether rails are currently forced collapsed due to narrow viewport. */
  railsAutoCollapsed: boolean;
  /** Legacy toggle toggles both rails together. */
  toggleSidebar: () => void;
  toggleGlobalRail: () => void;
  toggleProjectRail: () => void;
  setRailsCollapsed: (collapsed: boolean) => void;
  /** Directly set the user preference for project rail collapsed state. */
  setProjectRailUserCollapsed: (collapsed: boolean) => void;

  /** Last primary surface the user interacted with. Persisted across sessions. */
  lastSurface: PrimarySurface;
  setLastSurface: (surface: PrimarySurface) => void;

  /** Last project identity used on a primary surface. Persisted for reentry routing. */
  lastProjectId: string | null;
  setLastProjectId: (projectId: string | null) => void;

  /** Currently selected project ID — first-class app context. Persisted across reloads. */
  currentProjectId: string | null;
  /** Currently selected project title for display. Persisted across reloads. */
  currentProjectTitle: string | null;
  /** Resolved project record for the current project context. Persisted across reloads. */
  currentProjectRecord: ProjectRecord | null;
  /** Set the active project context. Pass a record for full hydration or an ID/title pair for provisional context. */
  setCurrentProject: (project: ProjectRecord | string | null, projectTitle?: string | null) => void;
  /**
   * Clear the active project context.
   *
   * By default, the current project ID is promoted into `lastProjectId` so that
   * the reentry redirect can attempt to resume it.  Pass `{ preserveLastProjectId: false }`
   * when the project is known to be invalid or deleted — in that case the stale ID
   * must not be preserved for reentry.
   */
  clearCurrentProject: (opts?: { preserveLastProjectId?: boolean }) => void;
}

let toastCounter = 0;

function deriveRailState(globalRailUserCollapsed: boolean, projectRailUserCollapsed: boolean, railsAutoCollapsed: boolean) {
  const globalRailCollapsed = railsAutoCollapsed ? true : globalRailUserCollapsed;
  const projectRailCollapsed = railsAutoCollapsed ? true : projectRailUserCollapsed;
  return {
    globalRailCollapsed,
    projectRailCollapsed,
    sidebarCollapsed: globalRailCollapsed && projectRailCollapsed,
  };
}

function normalizeProjectRecord(
  project: ProjectRecord | string | null,
  projectTitle?: string | null,
  existingRecord?: ProjectRecord | null,
): ProjectRecord | null {
  if (!project) return null;
  if (typeof project !== 'string') return project;
  if (existingRecord?.project_id === project) {
    return {
      ...existingRecord,
      title: projectTitle ?? existingRecord.title,
    };
  }
  return null;
}

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      inspectorOpen: false,
      inspectorTitle: '',
      inspectorContent: null,
      openInspector: (title, content) =>
        set({ inspectorOpen: true, inspectorTitle: title, inspectorContent: content }),
      closeInspector: () => set({ inspectorOpen: false }),

      commandPaletteOpen: false,
      openCommandPalette: () => set({ commandPaletteOpen: true }),
      closeCommandPalette: () => set({ commandPaletteOpen: false }),

      toasts: [],
      addToast: (message, type) => {
        const id = `toast-${++toastCounter}`;
        set((s) => ({ toasts: [...s.toasts, { id, message, type }] }));
        setTimeout(() => {
          set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) }));
        }, 4000);
      },
      removeToast: (id) => set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),

      theme: 'system',
      setTheme: (theme) => {
        set({ theme });
        // Apply theme to document
        if (theme === 'system') {
          document.documentElement.removeAttribute('data-theme');
        } else {
          document.documentElement.setAttribute('data-theme', theme);
        }
      },

      searchOpen: false,
      searchQuery: '',
      setSearchOpen: (open) => set({ searchOpen: open }),
      setSearchQuery: (q) => set({ searchQuery: q }),

      sidebarCollapsed: false,
      globalRailCollapsed: false,
      projectRailCollapsed: false,
      globalRailUserCollapsed: false,
      projectRailUserCollapsed: false,
      railsAutoCollapsed: false,
      toggleSidebar: () =>
        set((s) => {
          const nextCollapsed = !(s.globalRailUserCollapsed && s.projectRailUserCollapsed);
          return {
            ...deriveRailState(nextCollapsed, nextCollapsed, s.railsAutoCollapsed),
            globalRailUserCollapsed: nextCollapsed,
            projectRailUserCollapsed: nextCollapsed,
          };
        }),
      toggleGlobalRail: () =>
        set((s) => {
          const globalRailUserCollapsed = !s.globalRailUserCollapsed;
          return {
            ...deriveRailState(globalRailUserCollapsed, s.projectRailUserCollapsed, s.railsAutoCollapsed),
            globalRailUserCollapsed,
          };
        }),
      toggleProjectRail: () =>
        set((s) => {
          const projectRailUserCollapsed = !s.projectRailUserCollapsed;
          return {
            ...deriveRailState(s.globalRailUserCollapsed, projectRailUserCollapsed, s.railsAutoCollapsed),
            projectRailUserCollapsed,
          };
        }),
      setRailsCollapsed: (collapsed) =>
        set((s) => ({
          ...deriveRailState(s.globalRailUserCollapsed, s.projectRailUserCollapsed, collapsed),
          railsAutoCollapsed: collapsed,
        })),
      setProjectRailUserCollapsed: (collapsed) =>
        set((s) => ({
          ...deriveRailState(s.globalRailUserCollapsed, collapsed, s.railsAutoCollapsed),
          projectRailUserCollapsed: collapsed,
        })),

      lastSurface: 'dashboard',
      setLastSurface: (surface) => set({ lastSurface: surface }),
      lastProjectId: null,
      setLastProjectId: (projectId) => set({ lastProjectId: projectId }),

      currentProjectId: null,
      currentProjectTitle: null,
      currentProjectRecord: null,
      setCurrentProject: (project, projectTitle) =>
        set((state) => {
          const normalized = normalizeProjectRecord(project, projectTitle, state.currentProjectRecord);
          const projectId = typeof project === 'string' ? project : normalized?.project_id ?? null;
          const title = typeof project === 'string'
            ? projectTitle ?? null
            : normalized?.title ?? null;
          return {
            currentProjectId: projectId,
            currentProjectTitle: title,
            currentProjectRecord: normalized,
            lastProjectId: projectId ?? state.lastProjectId,
          };
        }),
      clearCurrentProject: (opts) =>
        set((state) => {
          const preserve = opts?.preserveLastProjectId ?? true;
          return {
            currentProjectId: null,
            currentProjectTitle: null,
            currentProjectRecord: null,
            // Only promote the current ID to lastProjectId when the project is
            // not known to be invalid/deleted.  Stale deleted IDs must not be
            // re-persisted as candidates for reentry routing.
            lastProjectId: preserve
              ? (state.currentProjectId ?? state.lastProjectId)
              : null,
          };
        }),
    }),
    {
      name: 'nw-app-ui-state',
      partialize: (state) => ({
        sidebarCollapsed: state.sidebarCollapsed,
        globalRailCollapsed: state.globalRailCollapsed,
        projectRailCollapsed: state.projectRailCollapsed,
        globalRailUserCollapsed: state.globalRailUserCollapsed,
        projectRailUserCollapsed: state.projectRailUserCollapsed,
        searchQuery: state.searchQuery,
        theme: state.theme,
        lastSurface: state.lastSurface,
        lastProjectId: state.lastProjectId,
        currentProjectId: state.currentProjectId,
        currentProjectTitle: state.currentProjectTitle,
        currentProjectRecord: state.currentProjectRecord,
      }),
      onRehydrateStorage: () => (state) => {
        if (!state) return;
        const legacyCollapsed = state.sidebarCollapsed;
        if (state.globalRailCollapsed == null) state.globalRailCollapsed = legacyCollapsed;
        if (state.projectRailCollapsed == null) state.projectRailCollapsed = legacyCollapsed;
        if (state.globalRailUserCollapsed == null) state.globalRailUserCollapsed = state.globalRailCollapsed;
        if (state.projectRailUserCollapsed == null) state.projectRailUserCollapsed = state.projectRailCollapsed;
        state.railsAutoCollapsed = false;
        Object.assign(
          state,
          deriveRailState(state.globalRailUserCollapsed, state.projectRailUserCollapsed, state.railsAutoCollapsed),
        );
        // Apply persisted theme on rehydration
        const theme = state.theme ?? 'system';
        if (theme !== 'system') {
          document.documentElement.setAttribute('data-theme', theme);
        } else {
          document.documentElement.removeAttribute('data-theme');
        }
      },
    },
  ),
);
