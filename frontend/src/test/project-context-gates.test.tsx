import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';
import { DashboardPage } from '../pages/DashboardPage';
import { PlanningHubPage } from '../pages/PlanningHubPage';
import { WorkstationPage } from '../pages/WorkstationPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn(),
  getArtifactDetail: vi.fn(),
  listChildDocuments: vi.fn(),
  saveArtifact: vi.fn(),
  saveChildDocument: vi.fn(),
  getPlanningBoards: vi.fn(),
  getPlanningGrid: vi.fn(),
  bootstrapChapterPackets: vi.fn(),
  approveChapterPacket: vi.fn(),
  createSpecChangeRequest: vi.fn(),
  draftChapterPacket: vi.fn(),
  exportWorkstationPackage: vi.fn(),
  getArtifactDiff: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  getArtifactHistory: vi.fn(),
  getArtifactLineage: vi.fn(),
  getChapterPackets: vi.fn(),
  getRuntimeControlDetail: vi.fn(),
  getWorkstationGraph: vi.fn(),
  getWorkflowState: vi.fn(),
  regenerateChapterPacket: vi.fn(),
  renameBinderNode: vi.fn(),
  reorderBinderNodes: vi.fn(),
  reorderPlanningRows: vi.fn(),
  rerunChapterPacketQa: vi.fn(),
  reviewChapterPacketContinuity: vi.fn(),
  reviseChapterPacket: vi.fn(),
  setProjectMode: vi.fn(),
  unlockArtifact: vi.fn(),
  updateChapterPacket: vi.fn(),
  updateCheckpointDecision: vi.fn(),
  updatePlanningRow: vi.fn(),
  updateRuntimeControl: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
  getProject: vi.fn(),
  getRuns: vi.fn(),
  getProjectHandoffState: vi.fn(),
  getGovernanceSummary: vi.fn(),
  getProjectPipelineAnalytics: vi.fn(),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: null,
    currentProjectTitle: null,
    currentProjectRecord: null,
    requestedProjectId: 'PROJ-MISSING',
    routeProjectId: 'PROJ-MISSING',
    resolution: 'invalid',
    isResolving: false,
    hasProject: false,
    setCurrentProject: vi.fn(),
    clearCurrentProject: vi.fn(),
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: null,
    surfaces: [],
    isLoading: false,
    isError: false,
    isSpecLocked: false,
    actions: {},
    blockers: [],
  }),
}));

describe('project context gates', () => {
  it.each([
    ['Blueprint', <BlueprintPage />],
    ['Planning Studio', <PlanningHubPage />],
    ['Writing Studio', <WorkstationPage />],
    ['Project Overview', <DashboardPage />],
  ])('shows the invalid-project gate for %s deep links', async (surface, page) => {
    renderWithProviders(page, ['/test?project_id=PROJ-MISSING'], { project: null });

    expect(surface).toBeTruthy();
    expect(await screen.findByText('This project could not be found.')).toBeInTheDocument();
    expect(
      screen.getByText(
        'The project "PROJ-MISSING" is no longer available or the link is incorrect. Choose an existing project to continue your work.',
      ),
    ).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Choose Project' })).toBeInTheDocument();
  });
});
