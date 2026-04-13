import { describe, it, expect, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [] }),
  getPlanningGrid: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', spec_id: '', rows: [] }),
  getChapterPackets: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', spec_id: '', packets: [], release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] } }),
  bootstrapChapterPackets: vi.fn(),
  updatePlanningRow: vi.fn(),
  updateChapterPacketPlanning: vi.fn(),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Archive Siege',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({ isSpecLocked: false }),
}));

describe('Planning Studio mode guidance', () => {
  it('renders the Planning Studio surface label', async () => {
    renderWithProviders(<PlanningHubPage />);
    expect(await screen.findByText('Planning Studio')).toBeInTheDocument();
  });
});
