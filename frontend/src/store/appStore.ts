import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface Toast {
  id: string;
  message: string;
  type: 'success' | 'error' | 'info' | 'warning';
}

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
    }),
    {
      name: 'nw-app-ui-state',
      partialize: (state) => ({
        sidebarCollapsed: state.sidebarCollapsed,
        searchQuery: state.searchQuery,
      }),
    },
  ),
);
