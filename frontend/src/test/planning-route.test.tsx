import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';

vi.mock('../pages/WorkstationPage', () => ({
  WorkstationPage: () => <div>workstation route {window.location.search}</div>,
}));

import App from '../App';

describe('planning route', () => {
  it('redirects /planning into Writing Studio planning mode', async () => {
    window.history.pushState({}, '', '/planning');
    render(<App />);

    expect(await screen.findByText('workstation route ?tab=planning')).toBeInTheDocument();
  });
});
