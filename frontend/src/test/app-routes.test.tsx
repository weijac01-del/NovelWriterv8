import { beforeEach, describe, it, expect } from 'vitest';
import { Routes, Route } from 'react-router-dom';
import { fireEvent, screen } from '@testing-library/react';
import { AppLayout } from '../components/layout/AppLayout';
import { renderWithProviders, DEFAULT_TEST_PROJECT } from './utils';
import { useAppStore } from '../store/appStore';

describe('route shell', () => {
  beforeEach(() => {
    localStorage.clear();
    useAppStore.setState({
      sidebarCollapsed: false,
      globalRailCollapsed: false,
      projectRailCollapsed: false,
      globalRailUserCollapsed: false,
      projectRailUserCollapsed: false,
      railsAutoCollapsed: false,
    });
  });

  it('renders application layout navigation', () => {
    renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/artifacts" element={<div>Artifacts Route</div>} />
        </Route>
      </Routes>,
      ['/artifacts'],
      { project: DEFAULT_TEST_PROJECT },
    );

    expect(screen.getByText('NovelWriter')).toBeInTheDocument();
    expect(screen.getByText('Artifacts Route')).toBeInTheDocument();
    // Command palette trigger replaced the old search input
    expect(screen.getByTestId('cmd-palette-trigger')).toBeInTheDocument();
  });

  it('persists user-triggered collapse preference across reload', () => {
    const { unmount } = renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/settings" element={<div>Settings Route</div>} />
        </Route>
      </Routes>,
      ['/settings'],
      { project: null },
    );

    fireEvent.click(screen.getAllByRole('button', { name: 'Collapse global navigation' })[0]);
    expect(useAppStore.getState().globalRailUserCollapsed).toBe(true);
    expect(useAppStore.getState().globalRailCollapsed).toBe(true);
    unmount();

    useAppStore.persist.rehydrate();

    expect(useAppStore.getState().globalRailUserCollapsed).toBe(true);
    expect(useAppStore.getState().globalRailCollapsed).toBe(true);
    expect(useAppStore.getState().railsAutoCollapsed).toBe(false);
  });

  it('uses temporary responsive collapse and restores manual preference on widen', () => {
    renderWithProviders(
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/settings" element={<div>Settings Route</div>} />
        </Route>
      </Routes>,
      ['/settings'],
      { project: null },
    );

    expect(useAppStore.getState().globalRailCollapsed).toBe(false);
    expect(useAppStore.getState().globalRailUserCollapsed).toBe(false);

    Object.defineProperty(window, 'innerWidth', { value: 900, configurable: true });
    fireEvent(window, new Event('resize'));
    expect(useAppStore.getState().railsAutoCollapsed).toBe(true);
    expect(useAppStore.getState().globalRailCollapsed).toBe(true);
    expect(useAppStore.getState().globalRailUserCollapsed).toBe(false);

    Object.defineProperty(window, 'innerWidth', { value: 1200, configurable: true });
    fireEvent(window, new Event('resize'));
    expect(useAppStore.getState().railsAutoCollapsed).toBe(false);
    expect(useAppStore.getState().globalRailCollapsed).toBe(false);
    expect(useAppStore.getState().globalRailUserCollapsed).toBe(false);
  });
});
