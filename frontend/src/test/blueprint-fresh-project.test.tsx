import { describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

// Fresh project: no spec artifact exists, empty artifacts list
vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [] }),
  getArtifactDetail: vi.fn().mockResolvedValue({ artifact: {} }),
  saveArtifact: vi.fn().mockResolvedValue({ artifact_id: 'NEW-SPEC', artifact: {} }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [], total: 0 }),
  saveChildDocument: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    document_type: 'character_document',
    document: { metadata: { id: 'CD-001', type: 'character_document', status: 'draft', version: '1', created: '', updated: '', depends_on: [], tags: [], provenance: { source: '', rights: '' }, summary: '' }, characters: [] },
  }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'My Fresh Novel',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
    setCurrentProject: vi.fn(),
    currentProjectRecord: {
      project_id: 'PROJ-001',
      title: 'My Fresh Novel',
      status: 'draft',
      workflow_mode: 'hybrid',
      created_at: '2026-01-01T00:00:00Z',
      updated_at: '2026-01-01T00:00:00Z',
    },
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: null,
    isExportReady: false,
  }),
}));

const mockNavigate = vi.fn();
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual<typeof import('react-router-dom')>('react-router-dom');
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

describe('BlueprintPage fresh project (no spec artifact)', () => {
  it('shows the fresh project state instead of empty-state EmptyState', async () => {
    renderWithProviders(<BlueprintPage />);

    // Should show the fresh-project section
    const freshState = await screen.findByTestId('blueprint-fresh-state');
    expect(freshState).toBeInTheDocument();
  });

  it('shows project name in the fresh project state', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');
    // There may be multiple elements showing the project title (e.g., heading + stat card)
    const matches = screen.getAllByText('My Fresh Novel');
    expect(matches.length).toBeGreaterThan(0);
  });

  it('provides only the Generate path (no Write Manually shortcut)', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');

    expect(screen.getByRole('button', { name: /Generate Blueprint with AI/i })).toBeInTheDocument();
    // "Write Blueprint in Studio" button must NOT be present — it was removed as an unfulfilled promise
    expect(screen.queryByRole('button', { name: /Write Blueprint in Studio/i })).not.toBeInTheDocument();
  });

  it('clicking Generate navigates to /new-run', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');

    await user.click(screen.getByRole('button', { name: /Generate Blueprint with AI/i }));
    expect(mockNavigate).toHaveBeenCalledWith(expect.stringContaining('/new-run'));
  });

  it('still shows planning documents section for fresh project', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');

    // Planning docs section should always be shown
    expect(screen.getByTestId('planning-docs-section')).toBeInTheDocument();
  });

  it('Create Document calls saveChildDocument API directly — no workflow sub-menu', async () => {
    const { saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    // Wait for planning docs section
    await screen.findByTestId('planning-docs-section');

    // Find a "Create Document" button (any not-started planning doc with API mapping)
    const createBtn = screen.getAllByRole('button', { name: /Create Document/i })[0];
    expect(createBtn).toBeInTheDocument();
    await user.click(createBtn);

    // Must call the API directly — NOT show a sub-menu with "Start Guided Workflow"
    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledTimes(1);
    });
    expect(screen.queryByRole('button', { name: /Start Guided Workflow/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Write Manually in Studio/i })).not.toBeInTheDocument();
  });
});
