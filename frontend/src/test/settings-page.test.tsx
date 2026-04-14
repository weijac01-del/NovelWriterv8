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
    useAppStore.setState({ theme: 'system' });
  });

  it('shows cohesive writing engine summary and writer-friendly advanced detail values', async () => {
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

    expect(await screen.findByText((_, element) => element?.textContent === '2 configured · 1 ready')).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /show provider details/i }));

    expect(await screen.findByText('Connected to https://engine.example.com')).toBeInTheDocument();
    expect(screen.getByText('Saved')).toBeInTheDocument();
    expect(screen.getByText('Disabled')).toBeInTheDocument();
    expect(screen.queryByText('true')).not.toBeInTheDocument();
  });

  it('uses segmented appearance controls and replaces repeated saved toasts', async () => {
    mockGetProviders.mockResolvedValue({ providers: [] });

    renderWithRoute(<SettingsPage />, '/settings', '/settings');

    const darkToggle = await screen.findByRole('tab', { name: /dark/i });
    fireEvent.click(darkToggle);
    fireEvent.click(darkToggle);

    expect(mockToastSuccess).toHaveBeenCalledTimes(2);
    expect(mockToastSuccess).toHaveBeenLastCalledWith('Appearance saved: Dark theme.', { id: 'settings-theme-saved' });
  });
});
