import { create } from 'zustand';
import { persist } from 'zustand/middleware';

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

  sidebarCollapsed: boolean;
  toggleSidebar: () => void;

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
  /** Set the active project context. Pass null to clear. */
  setCurrentProject: (projectId: string | null, projectTitle?: string | null) => void;
}

let toastCounter = 0;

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
      toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),

      lastSurface: 'dashboard',
      setLastSurface: (surface) => set({ lastSurface: surface }),
      lastProjectId: null,
      setLastProjectId: (projectId) => set({ lastProjectId: projectId }),

      currentProjectId: null,
      currentProjectTitle: null,
      setCurrentProject: (projectId, projectTitle) =>
        set({
          currentProjectId: projectId,
          currentProjectTitle: projectTitle ?? null,
          lastProjectId: projectId,
        }),
    }),
    {
      name: 'nw-app-ui-state',
      partialize: (state) => ({
        sidebarCollapsed: state.sidebarCollapsed,
        searchQuery: state.searchQuery,
        lastSurface: state.lastSurface,
        lastProjectId: state.lastProjectId,
        currentProjectId: state.currentProjectId,
        currentProjectTitle: state.currentProjectTitle,
      }),
    },
  ),
);
