import { describe, it, expect, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { PlanningHubPage } from '../pages/PlanningHubPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [] }),
  getPlanningGrid: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', spec_id: '', rows: [] }),
  getChapterPackets: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', spec_id: '', packets: [], release_state: { ready: false, approved_count: 0, total_count: 0, blockers: [] } }),
  getPlanningStaleQueue: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', count: 0, chapters: [] }),
  getRefreshPreflight: vi.fn().mockResolvedValue({ requires_manual_edit_loss_warning: false, reason: 'n/a', project_id: 'PROJ-001', chapter_id: 'CH-1', packet_id: 'PKT-1', manual_word_count: 0 }),
  composeChapter: vi.fn(),
  refreshChapter: vi.fn(),
  getChapterComposeRun: vi.fn(),
  getChapterRefreshRun: vi.fn(),
  bootstrapChapterPackets: vi.fn(),
  updatePlanningRow: vi.fn(),
  updateChapterPacketPlanning: vi.fn(),
  updatePlanningDocumentNotes: vi.fn(),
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
