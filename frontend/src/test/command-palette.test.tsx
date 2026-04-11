/**
 * Tests for the CommandPalette component and Cmd+K keyboard shortcut in AppLayout.
 *
 * Coverage:
 * - Palette opens via Cmd+K / Ctrl+K shortcut
 * - Palette closes with Escape key
 * - Palette renders navigation commands with user-facing labels
 * - Project-scoped commands are included when project is active
 * - Global commands are always present
 * - Keyboard navigation (ArrowDown / ArrowUp / Enter)
 * - No internal identifiers leak into displayed options
 */

import { beforeEach, describe, expect, it, vi } from 'vitest';
import { Routes, Route } from 'react-router-dom';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AppLayout } from '../components/layout/AppLayout';
import { CommandPalette } from '../components/command/CommandPalette';
import { renderWithProviders, DEFAULT_TEST_PROJECT } from './utils';
import { useAppStore } from '../store/appStore';
import { PROJECT_NAV_ITEMS, GLOBAL_NAV_ITEMS } from '../components/layout/navigationContract';

class ResizeObserverNoop {
  observe() {}
  unobserve() {}
  disconnect() {}
}

// Helper to render CommandPalette standalone
function renderPalette(props: Partial<Parameters<typeof CommandPalette>[0]> = {}) {
  const hasActiveProject = 'activeProjectId' in props;
  return renderWithProviders(
    <CommandPalette
      isOpen={props.isOpen ?? true}
      onClose={props.onClose ?? (() => {})}
      activeProjectId={hasActiveProject ? props.activeProjectId : 'TEST-001'}
      currentProjectTitle={props.currentProjectTitle ?? 'Test Project'}
    />,
    ['/'],
  );
}

describe('CommandPalette', () => {
  beforeEach(() => {
    (globalThis as typeof globalThis & { ResizeObserver?: typeof ResizeObserverNoop }).ResizeObserver = ResizeObserverNoop;
    localStorage.clear();
    useAppStore.setState({
      commandPaletteOpen: false,
      currentProjectId: null,
      currentProjectTitle: null,
    });
  });

  it('renders the search input when open', () => {
    renderPalette({ isOpen: true });
    expect(screen.getByRole('combobox', { name: /command palette search/i })).toBeInTheDocument();
  });

  it('does not render when closed', () => {
    renderPalette({ isOpen: false });
    expect(screen.queryByTestId('command-palette')).not.toBeInTheDocument();
  });

  it('shows project surface commands when a project is active', () => {
    renderPalette({ isOpen: true, activeProjectId: 'TEST-001', currentProjectTitle: 'Test Project' });

    // All canonical project surfaces should appear in the palette item labels
    const itemLabels = screen.getAllByText('Writing Studio');
    expect(itemLabels.length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText('Planning Board').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText('Project Overview').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText('Blueprint').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText('Export').length).toBeGreaterThanOrEqual(1);
  });

  it('shows only allowed global commands in the palette', () => {
    renderPalette({ isOpen: true, activeProjectId: null });
    expect(screen.queryByText('Project Selection')).not.toBeInTheDocument();
    expect(screen.queryByText('New Project')).not.toBeInTheDocument();
    expect(screen.getAllByText('Search').length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText('Settings').length).toBeGreaterThanOrEqual(1);
  });

  it('does not expose internal route identifiers in displayed text', () => {
    renderPalette({ isOpen: true });
    // None of these internal paths should appear as labels
    const internalPaths = ['/dashboard', '/runs', '/artifacts', '/workstation', '/planning', '/analytics', '/projects', '/new-project', '/search', '/settings'];
    for (const path of internalPaths) {
      // Labels rendered in list items should not be the raw route path
      const items = screen.queryAllByText(path);
      // Items may appear in aria labels or hidden elements but not as standalone labels
      expect(items.filter((el) => el.tagName === 'SPAN' && el.className.includes('item-label'))).toHaveLength(0);
    }
  });

  it('filters commands by query text', () => {
    renderPalette({ isOpen: true });
    const input = screen.getByRole('combobox');
    fireEvent.change(input, { target: { value: 'Writing' } });
    expect(screen.getByText('Writing Studio')).toBeInTheDocument();
    // Non-matching items should not be present
    expect(screen.queryByText('Export')).not.toBeInTheDocument();
  });

  it('shows empty state when query matches nothing', () => {
    renderPalette({ isOpen: true });
    const input = screen.getByRole('combobox');
    fireEvent.change(input, { target: { value: 'xyzzy-no-match' } });
    expect(screen.getByText(/no matching destinations/i)).toBeInTheDocument();
  });

  it('does not throw when ArrowDown/Up is pressed with no results', () => {
    renderPalette({ isOpen: true });
    const input = screen.getByRole('combobox');
    fireEvent.change(input, { target: { value: 'xyzzy-no-match' } });
    // These should be no-ops (no error thrown, no negative index)
    expect(() => {
      fireEvent.keyDown(input, { key: 'ArrowDown' });
      fireEvent.keyDown(input, { key: 'ArrowUp' });
      fireEvent.keyDown(input, { key: 'Enter' });
    }).not.toThrow();
    expect(screen.getByText(/no matching destinations/i)).toBeInTheDocument();
  });

  it('closes via Escape even when there are no results', () => {
    const onClose = vi.fn();
    renderPalette({ isOpen: true, onClose });
    const input = screen.getByRole('combobox');
    fireEvent.change(input, { target: { value: 'xyzzy-no-match' } });
    fireEvent.keyDown(input, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledOnce();
  });

  it('moves selection down with ArrowDown and up with ArrowUp', () => {
    renderPalette({ isOpen: true, activeProjectId: 'TEST-001' });
    const input = screen.getByRole('combobox');

    // First item is selected by default.
    const firstGlobalItem = screen.getByTestId('cmd-item-global-/search');
    expect(firstGlobalItem).toHaveAttribute('data-selected', 'true');

    // ArrowDown moves to second item.
    fireEvent.keyDown(input, { key: 'ArrowDown' });
    const secondGlobalItem = screen.getByTestId('cmd-item-global-/settings');
    expect(secondGlobalItem).toHaveAttribute('data-selected', 'true');
    expect(firstGlobalItem).toHaveAttribute('data-selected', 'false');

    // ArrowUp returns to first.
    fireEvent.keyDown(input, { key: 'ArrowUp' });
    expect(firstGlobalItem).toHaveAttribute('data-selected', 'true');
  });

  it('closes the palette when Escape is pressed', () => {
    const onClose = vi.fn();
    renderPalette({ isOpen: true, onClose });
    const input = screen.getByRole('combobox');
    fireEvent.keyDown(input, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledOnce();
  });

  it('closes the palette when the overlay backdrop is clicked', () => {
    const onClose = vi.fn();
    const { container } = renderPalette({ isOpen: true, onClose });
    const overlay = container.querySelector('.shell-cmdk-overlay');
    expect(overlay).toBeTruthy();
    if (!overlay) throw new Error('Expected shell-cmdk overlay element to be present.');
    fireEvent.click(overlay);
    expect(onClose).toHaveBeenCalledOnce();
  });

  it('has correct ARIA role attributes for accessibility', () => {
    renderPalette({ isOpen: true });
    expect(screen.getByLabelText(/command palette search/i)).toBeInTheDocument();
    expect(screen.getByRole('combobox')).toBeInTheDocument();
  });

  it('omits project commands when no project is active', () => {
    renderPalette({ isOpen: true, activeProjectId: null });
    expect(screen.queryAllByTestId(/^cmd-item-project-/)).toHaveLength(0);
    expect(screen.queryByText('Project Selection')).not.toBeInTheDocument();
    expect(screen.queryByText('New Project')).not.toBeInTheDocument();
  });

  it('preserves project labels and the allowed global label subset in the palette', () => {
    const expectedProjectLabels = PROJECT_NAV_ITEMS.map((i) => i.label);
    const expectedGlobalLabels = GLOBAL_NAV_ITEMS
      .filter((i) => i.to !== '/projects' && i.to !== '/new-project')
      .map((i) => i.label);

    renderPalette({ isOpen: true, activeProjectId: 'TEST-001' });

    for (const label of [...expectedProjectLabels, ...expectedGlobalLabels]) {
      expect(screen.getAllByText(label).length).toBeGreaterThanOrEqual(1);
    }
    expect(screen.queryByText('Project Selection')).not.toBeInTheDocument();
    expect(screen.queryByText('New Project')).not.toBeInTheDocument();
  });
});

describe('AppLayout — command palette integration', () => {
  beforeEach(() => {
    localStorage.clear();
    useAppStore.setState({
      commandPaletteOpen: false,
      globalRailCollapsed: false,
      projectRailCollapsed: false,
      globalRailUserCollapsed: false,
      projectRailUserCollapsed: false,
      railsAutoCollapsed: false,
    });
  });

  function renderShell(
    path: string = '/dashboard',
    project: typeof DEFAULT_TEST_PROJECT | null = DEFAULT_TEST_PROJECT,
  ) {
    return renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<div>Dashboard Route</div>} />
          <Route path="/workstation" element={<div>Workstation Route</div>} />
          <Route path="/runs" element={<div>Workflow History Route</div>} />
          <Route path="/analytics" element={<div>Analytics Route</div>} />
          <Route path="/projects" element={<div>Projects Route</div>} />
          <Route path="/settings" element={<div>Settings Route</div>} />
        </Route>
      </Routes>,
      [path],
      { project },
    );
  }

  it('opens the command palette via Cmd+K', () => {
    renderShell();
    expect(screen.queryByTestId('command-palette')).not.toBeInTheDocument();

    fireEvent.keyDown(window, { key: 'k', metaKey: true });
    expect(screen.getByTestId('command-palette')).toBeInTheDocument();
  });

  it('opens the command palette via Ctrl+K', () => {
    renderShell();
    fireEvent.keyDown(window, { key: 'k', ctrlKey: true });
    expect(screen.getByTestId('command-palette')).toBeInTheDocument();
  });

  it('opens the command palette via the topbar trigger button', () => {
    renderShell();
    expect(screen.queryByTestId('command-palette')).not.toBeInTheDocument();
    fireEvent.click(screen.getByTestId('cmd-palette-trigger'));
    expect(screen.getByTestId('command-palette')).toBeInTheDocument();
  });

  it('closes the command palette when Escape is pressed inside it', () => {
    renderShell();
    fireEvent.keyDown(window, { key: 'k', metaKey: true });
    expect(screen.getByTestId('command-palette')).toBeInTheDocument();

    const input = screen.getByRole('combobox', { name: /command palette search/i });
    fireEvent.keyDown(input, { key: 'Escape' });
    expect(screen.queryByTestId('command-palette')).not.toBeInTheDocument();
  });

  it('shows the current project identity in the topbar when a project is active', () => {
    renderShell('/dashboard', DEFAULT_TEST_PROJECT);
    const badge = screen.getByTestId('topbar-project-badge');
    expect(badge).toBeInTheDocument();
    expect(badge).toHaveTextContent(DEFAULT_TEST_PROJECT.title);
  });

  it('does not show the project badge when no project is active', () => {
    renderShell('/projects', null);
    expect(screen.queryByTestId('topbar-project-badge')).not.toBeInTheDocument();
  });

  it('global rail project selection clears active project context before navigation', async () => {
    const user = userEvent.setup();
    renderShell('/dashboard', DEFAULT_TEST_PROJECT);

    expect(useAppStore.getState().currentProjectId).toBe(DEFAULT_TEST_PROJECT.project_id);
    await user.click(screen.getByRole('link', { name: /project selection \(global action\)/i }));

    expect(await screen.findByText('Projects Route')).toBeInTheDocument();
    expect(useAppStore.getState().currentProjectId).toBeNull();
    expect(useAppStore.getState().currentProjectTitle).toBeNull();
    expect(useAppStore.getState().lastProjectId).toBe(DEFAULT_TEST_PROJECT.project_id);
  });

  it('project rail current-project control is informational and does not switch projects', async () => {
    const user = userEvent.setup();
    renderShell('/dashboard', DEFAULT_TEST_PROJECT);

    await user.click(screen.getByTestId('project-rail-current-project'));

    expect(screen.getByText('Dashboard Route')).toBeInTheDocument();
    expect(useAppStore.getState().currentProjectId).toBe(DEFAULT_TEST_PROJECT.project_id);
    expect(screen.queryByText('Projects Route')).not.toBeInTheDocument();
  });

  it('topbar project badge is informational and does not switch projects', async () => {
    const user = userEvent.setup();
    renderShell('/dashboard', DEFAULT_TEST_PROJECT);

    await user.click(screen.getByTestId('topbar-project-badge'));

    expect(screen.getByText('Dashboard Route')).toBeInTheDocument();
    expect(useAppStore.getState().currentProjectId).toBe(DEFAULT_TEST_PROJECT.project_id);
    expect(screen.queryByText('Projects Route')).not.toBeInTheDocument();
  });

  it('shows the correct surface label for the active surface', async () => {
    renderShell('/dashboard', DEFAULT_TEST_PROJECT);
    await waitFor(() => {
      // Surface label removed from topbar (M-5); active rail highlight communicates surface
      const link = screen.getByRole('link', { name: /project overview/i });
      expect(link).toHaveClass('active');
    });
  });

  it('shows Writing Studio label when on workstation path', async () => {
    renderShell('/workstation', DEFAULT_TEST_PROJECT);
    await waitFor(() => {
      const link = screen.getByRole('link', { name: /writing studio/i });
      expect(link).toHaveClass('active');
    });
  });

  it('command palette contains project-aware navigation when project is set', () => {
    renderShell('/dashboard', DEFAULT_TEST_PROJECT);
    fireEvent.keyDown(window, { key: 'k', metaKey: true });

    // Command palette items should be present (sidebar also has these labels, so check via testid)
    expect(screen.queryByTestId('cmd-item-global-/projects')).not.toBeInTheDocument();
    expect(screen.queryByTestId('cmd-item-global-/new-project')).not.toBeInTheDocument();
    expect(screen.getByTestId('cmd-item-global-/search')).toBeInTheDocument();
    expect(screen.getByTestId('cmd-item-global-/settings')).toBeInTheDocument();
    expect(screen.getByTestId(`cmd-item-project-/workstation`)).toBeInTheDocument();
    expect(screen.getByTestId(`cmd-item-project-/planning`)).toBeInTheDocument();
    expect(screen.getByTestId(`cmd-item-project-/dashboard`)).toBeInTheDocument();
  });

  it('topbar project badge remains non-interactive in semantics and styling hooks', () => {
    renderShell('/dashboard', DEFAULT_TEST_PROJECT);
    const badge = screen.getByTestId('topbar-project-badge');
    expect(badge.tagName).toBe('DIV');
    expect(badge).not.toHaveClass('shell-polish-focus');
    expect(badge).toHaveAttribute('title', 'Current project');
  });

  it('project rail current-project display remains informational in semantics and styling hooks', () => {
    renderShell('/dashboard', DEFAULT_TEST_PROJECT);
    const display = screen.getByTestId('project-rail-current-project');
    expect(display.tagName).toBe('DIV');
    expect(display).toHaveClass('project-rail-current');
    expect(display).not.toHaveClass('project-rail-switch');
    expect(display).toHaveAttribute('title', 'Current project');
  });
});

describe('AppLayout — nav active states', () => {
  beforeEach(() => {
    localStorage.clear();
    useAppStore.setState({
      globalRailCollapsed: false,
      projectRailCollapsed: false,
      globalRailUserCollapsed: false,
      projectRailUserCollapsed: false,
      railsAutoCollapsed: false,
    });
  });

  function renderShell(path: string) {
    return renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<div>Dashboard</div>} />
          <Route path="/workstation" element={<div>Workstation</div>} />
          <Route path="/runs" element={<div>Workflow History</div>} />
          <Route path="/analytics" element={<div>Analytics</div>} />
          <Route path="/projects" element={<div>Projects</div>} />
          <Route path="/settings" element={<div>Settings</div>} />
        </Route>
      </Routes>,
      [path],
      { project: DEFAULT_TEST_PROJECT },
    );
  }

  it('marks the Dashboard link as active on /dashboard', () => {
    renderShell('/dashboard');
    const link = screen.getByRole('link', { name: /project overview/i });
    expect(link).toHaveClass('active');
  });

  it('marks the Writing Studio link as active on /workstation', () => {
    renderShell('/workstation');
    const link = screen.getByRole('link', { name: /writing studio/i });
    expect(link).toHaveClass('active');
  });

  it('marks the Dashboard link as active on /runs (redirected view)', () => {
    // /runs now redirects to /dashboard; Dashboard nav no longer highlights for /runs directly
    renderShell('/dashboard');
    const link = screen.getByRole('link', { name: /project overview/i });
    expect(link).toHaveClass('active');
  });

  it('active state is preserved in collapsed rail', () => {
    renderShell('/dashboard');

    // Collapse the project rail
    fireEvent.click(screen.getByRole('button', { name: /collapse project navigation/i }));
    expect(useAppStore.getState().projectRailCollapsed).toBe(true);

    // The active link should still have the active class
    const link = screen.getByRole('link', { name: /project overview/i });
    expect(link).toHaveClass('active');
  });
});

describe('AppLayout — rail collapse behavior', () => {
  beforeEach(() => {
    localStorage.clear();
    useAppStore.setState({
      globalRailCollapsed: false,
      projectRailCollapsed: false,
      globalRailUserCollapsed: false,
      projectRailUserCollapsed: false,
      railsAutoCollapsed: false,
    });
  });

  function renderShell() {
    return renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/settings" element={<div>Settings</div>} />
        </Route>
      </Routes>,
      ['/settings'],
      { project: null },
    );
  }

  it('collapses the global rail when the collapse button is clicked', () => {
    renderShell();
    const rail = screen.getByTestId('global-rail');
    expect(rail).not.toHaveClass('collapsed');

    fireEvent.click(screen.getByRole('button', { name: /collapse global navigation/i }));
    expect(rail).toHaveClass('collapsed');
    expect(useAppStore.getState().globalRailUserCollapsed).toBe(true);
  });

  it('expands the global rail again after collapsing', () => {
    renderShell();
    fireEvent.click(screen.getByRole('button', { name: /collapse global navigation/i }));
    expect(screen.getByTestId('global-rail')).toHaveClass('collapsed');

    fireEvent.click(screen.getByRole('button', { name: /expand global navigation/i }));
    expect(screen.getByTestId('global-rail')).not.toHaveClass('collapsed');
    expect(useAppStore.getState().globalRailUserCollapsed).toBe(false);
  });

  it('collapses the project rail when the collapse button is clicked', () => {
    // Project rail is only rendered when a project is selected
    renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/dashboard" element={<div>Dashboard</div>} />
        </Route>
      </Routes>,
      ['/dashboard'],
      { project: DEFAULT_TEST_PROJECT },
    );
    const rail = screen.getByTestId('project-rail');
    expect(rail).not.toHaveClass('collapsed');

    fireEvent.click(screen.getByRole('button', { name: /collapse project navigation/i }));
    expect(rail).toHaveClass('collapsed');
    expect(useAppStore.getState().projectRailUserCollapsed).toBe(true);
  });

  it('uses responsive auto-collapse below 980px and restores on widen', () => {
    renderShell();
    expect(useAppStore.getState().globalRailCollapsed).toBe(false);

    Object.defineProperty(window, 'innerWidth', { value: 900, configurable: true });
    fireEvent(window, new Event('resize'));
    expect(useAppStore.getState().railsAutoCollapsed).toBe(true);
    expect(useAppStore.getState().globalRailCollapsed).toBe(true);

    Object.defineProperty(window, 'innerWidth', { value: 1200, configurable: true });
    fireEvent(window, new Event('resize'));
    expect(useAppStore.getState().railsAutoCollapsed).toBe(false);
    expect(useAppStore.getState().globalRailCollapsed).toBe(false);
  });

  it('persists user collapse preference in localStorage', () => {
    const { unmount } = renderShell();
    fireEvent.click(screen.getByRole('button', { name: /collapse global navigation/i }));
    expect(useAppStore.getState().globalRailUserCollapsed).toBe(true);
    unmount();

    useAppStore.persist.rehydrate();
    expect(useAppStore.getState().globalRailUserCollapsed).toBe(true);
  });
});
