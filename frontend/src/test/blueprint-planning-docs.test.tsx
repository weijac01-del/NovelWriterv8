import { describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [
      {
        artifact_id: 'SPEC-001',
        type: 'novel_spec',
        producer_step: 'spec',
        checkpoint_id: 'CP-1',
        lock_status: 'unlocked',
        revision_count: 2,
        updated_at: '2026-01-10T00:00:00Z',
      },
      // Two character_summary artifacts — both must be displayed
      {
        artifact_id: 'CHAR-001',
        type: 'character_summary',
        producer_step: 'planning',
        checkpoint_id: 'CP-2',
        lock_status: 'unlocked',
        revision_count: 1,
        updated_at: '2026-01-08T00:00:00Z',
      },
      {
        artifact_id: 'CHAR-002',
        type: 'character_summary',
        producer_step: 'planning',
        checkpoint_id: 'CP-3',
        lock_status: 'locked',
        revision_count: 3,
        updated_at: '2026-01-12T00:00:00Z',
      },
      {
        artifact_id: 'BEAT-001',
        type: 'beat_sheet',
        producer_step: 'planning',
        checkpoint_id: 'CP-4',
        lock_status: 'unlocked',
        revision_count: 1,
        updated_at: '2026-01-05T00:00:00Z',
      },
    ],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({
    artifact: { title: 'My Novel', genre: 'Fantasy' },
  }),
  saveArtifact: vi.fn().mockResolvedValue({
    artifact_id: 'SPEC-001',
    artifact: { title: 'My Novel', genre: 'Fantasy' },
  }),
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
    currentProjectTitle: 'Test Novel',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
    setCurrentProject: vi.fn(),
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({
    handoff: { spec_locked: false, draft_ready: false, draft_blockers: [] },
    isExportReady: false,
  }),
}));

describe('BlueprintPage planning documents', () => {
  it('displays all same-type artifacts without collapsing duplicates', async () => {
    renderWithProviders(<BlueprintPage />);

    // Wait for planning docs section
    const section = await screen.findByTestId('planning-docs-section');
    expect(section).toBeInTheDocument();

    // Both character_summary artifacts should have links with their artifact IDs
    const editLinks = await screen.findAllByRole('link', { name: /Edit in Writing Studio/ });
    const hrefs = editLinks.map((l) => l.getAttribute('href'));

    // Should include both CHAR-001 and CHAR-002
    expect(hrefs.some((h) => h?.includes('CHAR-001'))).toBe(true);
    expect(hrefs.some((h) => h?.includes('CHAR-002'))).toBe(true);
    // Also should include BEAT-001
    expect(hrefs.some((h) => h?.includes('BEAT-001'))).toBe(true);
  });

  it('shows short artifact ID when multiple docs of same type exist', async () => {
    renderWithProviders(<BlueprintPage />);

    // When multiple character_summary docs exist, we show abbreviated ID for disambiguation
    expect(await screen.findByText(/CHAR-001/)).toBeInTheDocument();
    expect(screen.getByText(/CHAR-002/)).toBeInTheDocument();
  });

  it('surfaces target_chapters from project seed context as Target Chapters', async () => {
    const { getArtifactDetail } = await import('../api/client');
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: { title: 'My Novel', genre: 'Fantasy', target_chapters: 24 },
    } as never);

    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText('Target Chapters')).toBeInTheDocument();
    expect(screen.getByText('24')).toBeInTheDocument();
  });

  it('shows Edit Design button when the Blueprint is editable', async () => {
    renderWithProviders(<BlueprintPage />);

    expect(await screen.findByText('Fantasy')).toBeInTheDocument();
    expect(screen.getByTestId('blueprint-edit-inline-btn')).toBeInTheDocument();
  });

  it('shows Create Document for missing planning doc types', async () => {
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('planning-docs-section');
    // "Create Document" buttons appear for all missing template types
    const createBtns = screen.getAllByRole('button', { name: 'Create Document' });
    expect(createBtns.length).toBeGreaterThan(0);
  });

  it('directly calls saveChildDocument API when Create Document is clicked — no workflow navigation', async () => {
    const { saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('planning-docs-section');

    // Click the first "Create Document" button
    const createBtns = screen.getAllByRole('button', { name: 'Create Document' });
    await user.click(createBtns[0]);

    // Must call the API directly — NOT navigate to /new-run or show workflow UI
    await waitFor(() => {
      expect(vi.mocked(saveChildDocument)).toHaveBeenCalledTimes(1);
    });

    // The guided workflow fallback text must NOT appear
    expect(screen.queryByRole('button', { name: 'Start Guided Workflow' })).not.toBeInTheDocument();
  });

  it('does NOT show a workflow-expansion sub-menu when Create Document is clicked', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('planning-docs-section');

    const createBtns = screen.getAllByRole('button', { name: 'Create Document' });
    await user.click(createBtns[0]);

    // The old "Start Guided Workflow" expansion must not be present for any template
    // that has a direct child-doc API mapping
    expect(screen.queryByRole('button', { name: 'Start Guided Workflow' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Cancel' })).not.toBeInTheDocument();
  });
});
