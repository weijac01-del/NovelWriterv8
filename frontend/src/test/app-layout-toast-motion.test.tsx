import { beforeEach, describe, expect, it, vi } from 'vitest';
import { Route, Routes } from 'react-router-dom';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import type { ComponentPropsWithoutRef, ReactNode } from 'react';
import { AppLayout } from '../components/layout/AppLayout';
import { renderWithProviders, DEFAULT_TEST_PROJECT } from './utils';
import { useAppStore } from '../store/appStore';

type SonnerToastOptions = {
  id?: string;
  onDismiss?: () => void;
};

const { sonnerToastFns, reducedMotionState } = vi.hoisted(() => ({
  sonnerToastFns: {
    success: vi.fn<(message: string, options?: SonnerToastOptions) => void>(),
    error: vi.fn<(message: string, options?: SonnerToastOptions) => void>(),
    info: vi.fn<(message: string, options?: SonnerToastOptions) => void>(),
    warning: vi.fn<(message: string, options?: SonnerToastOptions) => void>(),
  },
  reducedMotionState: {
    matches: false,
  },
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: DEFAULT_TEST_PROJECT.project_id,
    currentProjectTitle: DEFAULT_TEST_PROJECT.title,
    requestedProjectId: DEFAULT_TEST_PROJECT.project_id,
    resolution: 'resolved',
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: null,
  }),
}));

vi.mock('sonner', () => ({
  toast: sonnerToastFns,
}));

vi.mock('framer-motion', () => {
  function attachMotionProps(
    props: Record<string, unknown> & {
      initial?: unknown;
      animate?: unknown;
      transition?: unknown;
      whileHover?: unknown;
      whileTap?: unknown;
      layout?: boolean;
    },
  ) {
    const {
      initial,
      animate,
      transition,
      whileHover,
      whileTap,
      layout,
      ...rest
    } = props;

    return {
      ...rest,
      'data-motion-initial': JSON.stringify(initial ?? null),
      'data-motion-animate': JSON.stringify(animate ?? null),
      'data-motion-transition': JSON.stringify(transition ?? null),
      'data-motion-while-hover': JSON.stringify(whileHover ?? null),
      'data-motion-while-tap': JSON.stringify(whileTap ?? null),
      'data-motion-layout': String(Boolean(layout)),
    };
  }

  function DivMotion(props: ComponentPropsWithoutRef<'div'>) {
    return <div {...(attachMotionProps(props as unknown as Record<string, unknown>) as ComponentPropsWithoutRef<'div'>)} />;
  }

  function AsideMotion(props: ComponentPropsWithoutRef<'aside'>) {
    return <aside {...(attachMotionProps(props as unknown as Record<string, unknown>) as ComponentPropsWithoutRef<'aside'>)} />;
  }

  function ButtonMotion(props: ComponentPropsWithoutRef<'button'>) {
    return <button {...(attachMotionProps(props as unknown as Record<string, unknown>) as ComponentPropsWithoutRef<'button'>)} />;
  }

  return {
    motion: {
      div: DivMotion,
      aside: AsideMotion,
      button: ButtonMotion,
    },
    useReducedMotion: () => reducedMotionState.matches,
  };
});

function shellRoutes(): ReactNode {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="/dashboard" element={<div>Dashboard</div>} />
        <Route path="/search" element={<input id="search-page-input" aria-label="Global workspace search" />} />
        <Route path="/workstation" element={<div>Writing Studio</div>} />
        <Route path="/runs" element={<div>Workflow History</div>} />
        <Route path="/projects" element={<div>Projects</div>} />
        <Route path="/settings" element={<div>Settings</div>} />
      </Route>
    </Routes>
  );
}

describe('AppLayout toasts', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    reducedMotionState.matches = false;
    useAppStore.setState({
      toasts: [],
      commandPaletteOpen: false,
      globalRailCollapsed: false,
      projectRailCollapsed: false,
      globalRailUserCollapsed: false,
      projectRailUserCollapsed: false,
      railsAutoCollapsed: false,
    });
  });

  it('renders each toast id once and avoids duplicates on rerender + route changes', async () => {
    useAppStore.setState({
      toasts: [
        { id: 'toast-1', message: 'First toast', type: 'success' },
        { id: 'toast-2', message: 'Second toast', type: 'info' },
      ],
    });

    renderWithProviders(shellRoutes(), ['/dashboard'], { project: DEFAULT_TEST_PROJECT });

    await waitFor(() => {
      expect(sonnerToastFns.success).toHaveBeenCalledTimes(1);
      expect(sonnerToastFns.info).toHaveBeenCalledTimes(1);
    });

    useAppStore.setState({ inspectorOpen: true, inspectorTitle: 'Inspector', inspectorContent: 'Body' });
    fireEvent.click(screen.getByRole('link', { name: /writing studio/i }));

    await waitFor(() => {
      expect(screen.getAllByText('Writing Studio').length).toBeGreaterThan(0);
    });

    expect(sonnerToastFns.success).toHaveBeenCalledTimes(1);
    expect(sonnerToastFns.info).toHaveBeenCalledTimes(1);
  });

  it('dismiss callback removes toast from zustand store via removeToast', async () => {
    useAppStore.setState({
      toasts: [{ id: 'toast-dismiss', message: 'Dismiss me', type: 'warning' }],
    });

    renderWithProviders(shellRoutes(), ['/dashboard'], { project: DEFAULT_TEST_PROJECT });

    await waitFor(() => {
      expect(sonnerToastFns.warning).toHaveBeenCalledTimes(1);
    });

    const toastCall = sonnerToastFns.warning.mock.calls[0];
    expect(toastCall?.[1]?.id).toBe('toast-dismiss');

    toastCall?.[1]?.onDismiss?.();

    expect(useAppStore.getState().toasts).toEqual([]);
  });
});

describe('reduced-motion behavior for shell and command palette', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useAppStore.setState({
      toasts: [],
      commandPaletteOpen: false,
      globalRailCollapsed: false,
      projectRailCollapsed: false,
      globalRailUserCollapsed: false,
      projectRailUserCollapsed: false,
      railsAutoCollapsed: false,
    });
  });

  it('disables shell motion transitions and topbar trigger motion when prefers-reduced-motion is on', () => {
    reducedMotionState.matches = true;

    renderWithProviders(shellRoutes(), ['/dashboard'], { project: DEFAULT_TEST_PROJECT });

    const globalRail = screen.getByTestId('global-rail');
    const projectRail = screen.getByTestId('project-rail');
    const trigger = screen.getByTestId('cmd-palette-trigger');

    expect(globalRail).toHaveAttribute('data-motion-transition', JSON.stringify({ duration: 0 }));
    expect(projectRail).toHaveAttribute('data-motion-transition', JSON.stringify({ duration: 0 }));
    expect(trigger).toHaveAttribute('data-motion-while-hover', 'null');
    expect(trigger).toHaveAttribute('data-motion-while-tap', 'null');
  });

  it('minimizes command palette enter animations under prefers-reduced-motion', async () => {
    reducedMotionState.matches = true;

    renderWithProviders(shellRoutes(), ['/dashboard'], { project: DEFAULT_TEST_PROJECT });

    fireEvent.click(screen.getByTestId('cmd-palette-trigger'));

    const palette = await screen.findByTestId('command-palette');
    const overlay = palette.parentElement;

    expect(overlay).not.toBeNull();
    expect(overlay).toHaveAttribute('data-motion-initial', 'false');
    expect(overlay).toHaveAttribute('data-motion-animate', JSON.stringify({ opacity: 1 }));
    expect(palette).toHaveAttribute('data-motion-initial', 'false');
    expect(palette).toHaveAttribute('data-motion-animate', JSON.stringify({ opacity: 1 }));
  });

  it('hides the topbar command trigger on the dedicated search page', () => {
    renderWithProviders(shellRoutes(), ['/search'], { project: DEFAULT_TEST_PROJECT });
    expect(screen.queryByTestId('cmd-palette-trigger')).not.toBeInTheDocument();
  });

  it('focuses the dedicated search input for Ctrl/Cmd+K on search page', () => {
    renderWithProviders(shellRoutes(), ['/search'], { project: DEFAULT_TEST_PROJECT });
    const searchInput = screen.getByLabelText('Global workspace search');
    fireEvent.keyDown(window, { key: 'k', ctrlKey: true });
    expect(document.activeElement).toBe(searchInput);
  });
});
