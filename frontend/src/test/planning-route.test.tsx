import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import { useAppStore } from '../store/appStore';

vi.mock('../pages/PlanningHubPage', () => ({
  PlanningHubPage: () => <div>planning studio route</div>,
}));

import App from '../App';

describe('planning route', () => {
  beforeEach(() => {
    useAppStore.setState({
      currentProjectId: 'PROJ-001',
      currentProjectTitle: 'Test Project',
    });
  });

  it('renders the Planning Studio surface at /planning', async () => {
    window.history.pushState({}, '', '/planning');
    render(<App />);

    expect(await screen.findByText('planning studio route')).toBeInTheDocument();
  });
});
