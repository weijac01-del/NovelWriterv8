import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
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
    expect(screen.getAllByRole('button', { name: 'Create Document' }).length).toBeGreaterThan(0);
    expect(screen.queryByText('Initialize via Workflow')).not.toBeInTheDocument();
  });

  it('expands init choices for a missing planning document', async () => {
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);

    await screen.findByTestId('planning-docs-section');
    await user.click(screen.getAllByRole('button', { name: 'Create Document' })[0]);

    expect(screen.getByRole('button', { name: 'Start Guided Workflow' })).toBeInTheDocument();
    // "Write Manually in Studio" was removed — no client-side API to create planning artifacts
    expect(screen.queryByRole('button', { name: 'Write Manually in Studio' })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Cancel' })).toBeInTheDocument();
  });
});
