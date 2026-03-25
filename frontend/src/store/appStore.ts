import { create } from 'zustand';

export interface Toast {
  id: string;
  message: string;
  type: 'success' | 'error' | 'info' | 'warning';
}

interface AppState {
  // Inspector
  inspectorOpen: boolean;
  inspectorTitle: string;
  inspectorContent: unknown;
  openInspector: (title: string, content: unknown) => void;
  closeInspector: () => void;

  // Toasts
  toasts: Toast[];
  addToast: (message: string, type: Toast['type']) => void;
  removeToast: (id: string) => void;

  // Search
  searchOpen: boolean;
  searchQuery: string;
  setSearchOpen: (open: boolean) => void;
  setSearchQuery: (q: string) => void;

  // Sidebar
  sidebarCollapsed: boolean;
  toggleSidebar: () => void;
}

let toastCounter = 0;

export const useAppStore = create<AppState>((set) => ({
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
}));
