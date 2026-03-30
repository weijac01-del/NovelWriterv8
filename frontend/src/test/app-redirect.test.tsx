import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';

vi.mock('../api/client', () => ({
  getProjects: vi.fn().mockResolvedValue({ projects: [] }),
  getRuns: vi.fn().mockResolvedValue({ runs: [] }),
}));

import App from '../App';

describe('app routes', () => {
  it('redirects root route to project selection', async () => {
    window.history.pushState({}, '', '/');
    render(<App />);

    await waitFor(() =>
      expect(screen.getByRole('heading', { name: 'Project Selection' })).toBeInTheDocument(),
    );
  });
});
