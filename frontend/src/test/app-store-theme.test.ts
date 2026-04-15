import { beforeEach, describe, expect, it } from 'vitest';
import { useAppStore } from '../store/appStore';

describe('appStore theme preference', () => {
  beforeEach(() => {
    localStorage.clear();
    document.documentElement.removeAttribute('data-theme');
    useAppStore.setState({ theme: 'light' });
  });

  it('normalizes persisted system theme values to light during rehydration', async () => {
    localStorage.setItem(
      'nw-app-ui-state',
      JSON.stringify({
        state: { theme: 'system' },
        version: 0,
      }),
    );

    await useAppStore.persist.rehydrate();

    expect(useAppStore.getState().theme).toBe('light');
    expect(document.documentElement.getAttribute('data-theme')).toBe('light');
  });
});
