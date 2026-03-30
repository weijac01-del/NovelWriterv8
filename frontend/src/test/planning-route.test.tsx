import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import { useAppStore } from '../store/appStore';

vi.mock('../pages/PlanningHubPage', () => ({
  PlanningHubPage: () => <div>planning hub route</div>,
}));

import App from '../App';

describe('planning route', () => {
  beforeEach(() => {
    useAppStore.setState({
      currentProjectId: 'PROJ-001',
      currentProjectTitle: 'Test Project',
    });
  });

  it('renders the Planning Board hub at /planning', async () => {
    window.history.pushState({}, '', '/planning');
    render(<App />);

    expect(await screen.findByText('planning hub route')).toBeInTheDocument();
  });
});
