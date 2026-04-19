import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen } from '@testing-library/react';
import { SettingsPage } from '../pages/SettingsPage';
import { renderWithRoute } from './utils';
import { useAppStore } from '../store/appStore';

const mockGetProviders = vi.hoisted(() => vi.fn());
const mockToastSuccess = vi.hoisted(() => vi.fn());

vi.mock('../api/client', () => ({
  getProviders: mockGetProviders,
}));

vi.mock('sonner', () => ({
  toast: {
    success: mockToastSuccess,
  },
}));

describe('SettingsPage', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    useAppStore.setState({ theme: 'light' });
  });

  it('shows cohesive writing tools summary and writer-friendly advanced detail values', async () => {
    mockGetProviders.mockResolvedValue({
      providers: [
        {
          provider_id: 'engine-1',
          display_name: 'Primary Engine',
          enabled: true,
          endpoint: 'https://engine.example.com',
          api_key: 'secret',
          active: true,
          cache_enabled: false,
        },
        {
          provider_id: 'engine-2',
          display_name: 'Backup Engine',
          enabled: false,
          active: false,
        },
      ],
    });

    renderWithRoute(<SettingsPage />, '/settings', '/settings');

    expect(await screen.findByRole('heading', { name: 'Writing tools' })).toBeInTheDocument();
    expect(await screen.findByText((_, element) => element?.textContent === '1 ready now · 2 connected')).toBeInTheDocument();
    expect(screen.getByText(/available in Workflow and Writing Studio/i)).toBeInTheDocument();
    const providerSections = await screen.findAllByRole('region', { name: /settings$/i });
    expect(providerSections).toHaveLength(2);
    expect(screen.queryByText('Connected to https://engine.example.com')).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /show technical details/i }));

    expect(await screen.findByText('Connected to https://engine.example.com')).toBeInTheDocument();
    expect(screen.getByText('Saved')).toBeInTheDocument();
    // 'cache_enabled' is not in the user-safe allowlist, so 'Disabled' must not appear in technical details
    expect(screen.queryByText('Disabled')).not.toBeInTheDocument();
    expect(screen.queryByText('true')).not.toBeInTheDocument();
  });

  it('uses segmented appearance controls and replaces repeated saved toasts', async () => {
    mockGetProviders.mockResolvedValue({ providers: [] });

    renderWithRoute(<SettingsPage />, '/settings', '/settings');

    expect(screen.queryByRole('tab', { name: /system/i })).not.toBeInTheDocument();
    expect(await screen.findAllByRole('tab')).toHaveLength(2);
    const darkToggle = await screen.findByRole('tab', { name: /dark/i });
    fireEvent.click(darkToggle);
    fireEvent.click(darkToggle);

    expect(mockToastSuccess).toHaveBeenCalledTimes(2);
    expect(mockToastSuccess).toHaveBeenLastCalledWith('Appearance saved: Dark theme.', { id: 'settings-theme-saved' });
  });

  it('does not expose internal implementation keys in technical details even when toggled', async () => {
    mockGetProviders.mockResolvedValue({
      providers: [
        {
          provider_id: 'engine-1',
          display_name: 'Primary Engine',
          enabled: true,
          provider_type: 'mock',
          engine_type: 'langchain_mock',
          endpoint: 'https://engine.example.com',
          api_key: 'secret',
          active: true,
        },
      ],
    });

    renderWithRoute(<SettingsPage />, '/settings', '/settings');

    fireEvent.click(await screen.findByRole('button', { name: /show technical details/i }));

    // Internal implementation values must not appear
    expect(screen.queryByText('mock')).not.toBeInTheDocument();
    expect(screen.queryByText('langchain_mock')).not.toBeInTheDocument();
    // Technical labels for internal keys must not appear
    expect(screen.queryByText('Engine Type')).not.toBeInTheDocument();

    // Non-internal connection details should still show
    expect(screen.getByText('Connected to https://engine.example.com')).toBeInTheDocument();
    expect(screen.getByText('Saved')).toBeInTheDocument();
  });

  it('renders Appearance card and Writing tools section as separate sibling layout regions', async () => {
    mockGetProviders.mockResolvedValue({ providers: [] });

    renderWithRoute(<SettingsPage />, '/settings', '/settings');

    // Both headings must be visible at the same time — not hidden behind tabs or accordions
    const appearanceHeading = await screen.findByRole('heading', { name: 'Appearance' });
    const writingToolsHeading = await screen.findByRole('heading', { name: 'Writing tools' });
    expect(appearanceHeading).toBeInTheDocument();
    expect(writingToolsHeading).toBeInTheDocument();

    // They must share a common ancestor (.settings-page) meaning they're
    // both in the same CSS grid layout — not sequential in separate tab panels
    const settingsPage = appearanceHeading.closest('.settings-page');
    expect(settingsPage).not.toBeNull();
    expect(settingsPage).toContainElement(writingToolsHeading);

    // The writing tools section must be inside .settings-writing-tools-section
    const writingToolsSection = writingToolsHeading.closest('.settings-writing-tools-section');
    expect(writingToolsSection).not.toBeNull();

    // Appearance card must be a direct child of .settings-page (not nested in writing-tools)
    const appearanceCard = appearanceHeading.closest('.card') ?? appearanceHeading.parentElement;
    expect(writingToolsSection).not.toContainElement(appearanceCard as HTMLElement);
  });
});
