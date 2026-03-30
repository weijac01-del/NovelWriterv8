import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';

vi.mock('../pages/PlanningHubPage', () => ({
  PlanningHubPage: () => <div>planning hub route</div>,
}));

import App from '../App';

describe('planning route', () => {
  it('renders the Planning Board hub at /planning', async () => {
    window.history.pushState({}, '', '/planning');
    render(<App />);

    expect(await screen.findByText('planning hub route')).toBeInTheDocument();
  });
});
