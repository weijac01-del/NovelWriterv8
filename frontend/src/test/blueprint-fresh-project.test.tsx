import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';
import { provisionProjectBlueprint } from '../api/client';

// Fresh project: no spec artifact exists, empty artifacts list
vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({ artifacts: [] }),
  getArtifactDetail: vi.fn().mockResolvedValue({ artifact: {} }),
  provisionProjectBlueprint: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    spec_id: 'NEW-SPEC',
    created: true,
    artifact: { metadata: { id: 'NEW-SPEC', type: 'novel_spec' } },
  }),
  saveArtifact: vi.fn().mockResolvedValue({ artifact_id: 'NEW-SPEC', artifact: {} }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [], total: 0 }),
  saveChildDocument: vi.fn().mockResolvedValue({
    project_id: 'PROJ-001',
    document_type: 'character_document',
    document: {
      metadata: {
        id: 'CD-001', type: 'character_document', status: 'draft', version: '1',
        created: '', updated: '', depends_on: [], tags: [],
        provenance: { source: '', rights: '' }, summary: '',
      },
      characters: [],
    },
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
    actions: {},
    isSpecLocked: false,
    blueprintPersistence: undefined,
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
  it('creates a Blueprint shell on the Blueprint surface', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');

    await user.click(screen.getByRole('button', { name: /Create Blueprint/i }));
    expect(vi.mocked(provisionProjectBlueprint)).toHaveBeenCalledWith('PROJ-001');
  });

  it('shows the fresh project state card', async () => {
    renderWithProviders(<BlueprintPage />);
    const freshState = await screen.findByTestId('blueprint-fresh-state');
    expect(freshState).toBeInTheDocument();
  });

  it('shows project name in the fresh project state', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');
    const matches = screen.getAllByText('My Fresh Novel');
    expect(matches.length).toBeGreaterThan(0);
  });

  it('provides a Blueprint creation path directly on Blueprint page', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');

    expect(screen.getByRole('button', { name: /Create Blueprint/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Generate in Guided Workflow/i })).toBeInTheDocument();
  });

  it('clicking Generate navigates to /new-run', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');

    await user.click(screen.getByRole('button', { name: /Generate in Guided Workflow/i }));
    expect(mockNavigate).toHaveBeenCalledWith(expect.stringContaining('/new-run'));
  });

  it('still shows Blueprint Sections grid for fresh project', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-fresh-state');
    expect(screen.getByTestId('blueprint-sections')).toBeInTheDocument();
  });

  it('shows explicit create-blueprint gating for child-doc sections when no spec exists', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    expect(screen.getAllByText(/Create Blueprint first from the Blueprint header card/i).length).toBeGreaterThan(0);

    // "Create Section" buttons must NOT appear without a Blueprint
    expect(screen.queryByRole('button', { name: /Create Section/i })).not.toBeInTheDocument();
  });

  it('uses "Blueprint Sections" language (not "Foundation Documents")', async () => {
    renderWithProviders(<BlueprintPage />);
    await screen.findByTestId('blueprint-sections');

    expect(screen.getByText('Blueprint Sections')).toBeInTheDocument();
    expect(screen.queryByText(/Foundation Documents/i)).not.toBeInTheDocument();
  });
});
