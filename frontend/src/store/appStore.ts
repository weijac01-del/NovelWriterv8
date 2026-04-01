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
 * Matches architecture canon: Workflow, Writing Studio, Planning Board.
 */
export type PrimarySurface = 'workflow' | 'writing-studio' | 'planning-board' | 'dashboard';

interface AppState {
  inspectorOpen: boolean;
  inspectorTitle: string;
  inspectorContent: unknown;
  openInspector: (title: string, content: unknown) => void;
  closeInspector: () => void;

  toasts: Toast[];
  addToast: (message: string, type: Toast['type']) => void;
  removeToast: (id: string) => void;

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
  /** Legacy toggle toggles both rails together. */
  toggleSidebar: () => void;
  toggleGlobalRail: () => void;
  toggleProjectRail: () => void;
  setRailsCollapsed: (collapsed: boolean) => void;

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
  /** Clear the active project context without depending on convenience history fields. */
  clearCurrentProject: () => void;
}

let toastCounter = 0;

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
  return {
    project_id: project,
    title: projectTitle ?? project,
    status: existingRecord?.status ?? 'active',
    workflow_mode: existingRecord?.workflow_mode ?? null,
    run_id: existingRecord?.run_id ?? null,
    spec_id: existingRecord?.spec_id ?? null,
    created_at: existingRecord?.created_at ?? '',
    updated_at: existingRecord?.updated_at ?? '',
    is_demo: existingRecord?.is_demo ?? false,
  };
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

      toasts: [],
      addToast: (message, type) => {
        const id = `toast-${++toastCounter}`;
        set((s) => ({ toasts: [...s.toasts, { id, message, type }] }));
        setTimeout(() => {
          set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) }));
        }, 4000);
      },
      removeToast: (id) => set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),

      searchOpen: false,
      searchQuery: '',
      setSearchOpen: (open) => set({ searchOpen: open }),
      setSearchQuery: (q) => set({ searchQuery: q }),

      sidebarCollapsed: false,
      globalRailCollapsed: false,
      projectRailCollapsed: false,
      toggleSidebar: () =>
        set((s) => {
          const nextCollapsed = !(s.globalRailCollapsed && s.projectRailCollapsed);
          return {
            sidebarCollapsed: nextCollapsed,
            globalRailCollapsed: nextCollapsed,
            projectRailCollapsed: nextCollapsed,
          };
        }),
      toggleGlobalRail: () =>
        set((s) => {
          const globalRailCollapsed = !s.globalRailCollapsed;
          return {
            globalRailCollapsed,
            sidebarCollapsed: globalRailCollapsed && s.projectRailCollapsed,
          };
        }),
      toggleProjectRail: () =>
        set((s) => {
          const projectRailCollapsed = !s.projectRailCollapsed;
          return {
            projectRailCollapsed,
            sidebarCollapsed: s.globalRailCollapsed && projectRailCollapsed,
          };
        }),
      setRailsCollapsed: (collapsed) =>
        set({
          sidebarCollapsed: collapsed,
          globalRailCollapsed: collapsed,
          projectRailCollapsed: collapsed,
        }),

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
          return {
            currentProjectId: normalized?.project_id ?? null,
            currentProjectTitle: normalized?.title ?? null,
            currentProjectRecord: normalized,
            lastProjectId: normalized?.project_id ?? state.lastProjectId,
          };
        }),
      clearCurrentProject: () =>
        set((state) => ({
          currentProjectId: null,
          currentProjectTitle: null,
          currentProjectRecord: null,
          lastProjectId: state.currentProjectId ?? state.lastProjectId,
        })),
    }),
    {
      name: 'nw-app-ui-state',
      partialize: (state) => ({
        sidebarCollapsed: state.sidebarCollapsed,
        globalRailCollapsed: state.globalRailCollapsed,
        projectRailCollapsed: state.projectRailCollapsed,
        searchQuery: state.searchQuery,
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
      },
    },
  ),
);
