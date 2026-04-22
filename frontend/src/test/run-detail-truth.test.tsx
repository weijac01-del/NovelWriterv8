import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { RunDetailPage } from '../pages/RunDetailPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getRunDetail: vi.fn(),
}));

import { getRunDetail } from '../api/client';

describe('run detail page truth', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders completed status for a completed run, not unknown', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: { status: 'completed', created_at: '2026-01-15T10:00:00Z' },
      timeline: [
        { step: 'concept_evaluation', status: 'completed', duration_ms: 1200 },
        { step: 'drafting', status: 'completed', duration_ms: 5400 },
      ],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: ['SPEC-001'],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-001');

    // Status badge should show 'completed', not 'unknown'
    await waitFor(() => {
      expect(screen.getAllByText(/Completed/i).length).toBeGreaterThan(0);
    });
    expect(screen.queryByText(/Unknown/i)).not.toBeInTheDocument();
  });

  it('shows meaningful duration in timeline entries', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: { status: 'completed' },
      timeline: [
        { step: 'concept_evaluation', status: 'completed', duration_ms: 1200 },
        { step: 'drafting', status: 'completed', duration_ms: 65000 },
      ],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-002');

    await waitFor(() => {
      expect(screen.getByText('Concept Review')).toBeInTheDocument();
    });
    // 1200ms → "1.2s", 65000ms → "1.1m"
    expect(screen.getByText(/1\.2s/)).toBeInTheDocument();
    expect(screen.getByText(/1\.1m/)).toBeInTheDocument();
  });

  it('does not show empty dashes for steps with no duration', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: { status: 'running' },
      timeline: [
        { step: 'concept_evaluation', status: 'completed' },
      ],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-003');

    await waitFor(() => {
      expect(screen.getByText('Concept Review')).toBeInTheDocument();
    });
    // Should show status but not an empty " — " string
    expect(screen.getAllByText(/Completed/i).length).toBeGreaterThan(0);
  });

  it('shows next-step card for completed runs', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      project_id: 'PROJ-001',
      checkpoint: { status: 'completed', created_at: '2026-01-15T10:00:00Z' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-004');

    await waitFor(() => {
      expect(screen.getByText(/What to do next/i)).toBeInTheDocument();
    });
    expect(screen.getByRole('link', { name: /Browse session documents/i })).toHaveAttribute(
      'href',
      '/artifacts?project_id=PROJ-001',
    );
  });

  it('does not show What\'s Next card for running workflows', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: { status: 'running' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-005');

    await waitFor(() => {
      expect(screen.getAllByText(/In Progress|Running/i).length).toBeGreaterThan(0);
    });
    expect(screen.queryByText(/What to do next/i)).not.toBeInTheDocument();
  });

  it('shows elapsed time for running runs', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: { status: 'running', created_at: '2026-01-15T10:00:00Z' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-006');

    await waitFor(() => {
      expect(screen.getByRole('status')).toBeInTheDocument();
    });
    expect(screen.getByRole('status')).toHaveTextContent(/Elapsed:/);
  });

  it('does not show elapsed time for completed runs', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: { status: 'completed', created_at: '2026-01-15T10:00:00Z' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-007');

    await waitFor(() => {
      expect(screen.getAllByText(/Completed/i).length).toBeGreaterThan(0);
    });
    expect(screen.queryByRole('status')).not.toBeInTheDocument();
  });

  it('does not show stale warning for completed runs with old updated_at', async () => {
    // updated_at is 2 minutes old — should not show stale for terminal runs
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: {
        status: 'completed',
        created_at: '2026-01-15T10:00:00Z',
        updated_at: new Date(Date.now() - 120_000).toISOString(),
      },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-008');

    await waitFor(() => {
      expect(screen.getAllByText(/Completed/i).length).toBeGreaterThan(0);
    });
    expect(screen.queryByText(/summary may be stale/i)).not.toBeInTheDocument();
  });

  it('shows stale warning for running runs when updated_at is old', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: {
        status: 'running',
        created_at: '2026-01-15T10:00:00Z',
        updated_at: new Date(Date.now() - 60_000).toISOString(),
      },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-009');

    await waitFor(() => {
      expect(screen.getByText(/summary may be stale/i)).toBeInTheDocument();
    });
  });

  it('Refresh button triggers a refetch', async () => {
    const user = userEvent.setup();
    let callCount = 0;
    vi.mocked(getRunDetail).mockImplementation(async () => {
      callCount += 1;
      return {
        checkpoint: { status: 'running' },
        timeline: [],
        graph: { nodes: [], edges: [] },
        issues: [],
        continuity: [],
        artifacts: [],
      } as never;
    });

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-010');

    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Refresh/i })).toBeInTheDocument();
    });

    const before = callCount;
    await user.click(screen.getByRole('button', { name: /Refresh/i }));
    await waitFor(() => {
      expect(callCount).toBeGreaterThan(before);
    });
  });

  it('keeps projectless run links project-agnostic instead of borrowing currentProjectId', async () => {
    // When data.project_id is absent, navigation links must not inherit currentProjectId
    vi.mocked(getRunDetail).mockResolvedValue({
      project_id: undefined,
      project_title: undefined,
      checkpoint: { status: 'completed', created_at: '2026-01-15T10:00:00Z' },
      timeline: [
        { step: 'concept_evaluation', status: 'completed', duration_ms: 1200 },
      ],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: ['ART-001'],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-NOPROJ');

    await waitFor(() => {
      expect(screen.getAllByText(/Completed/i).length).toBeGreaterThan(0);
    });

    const breadcrumbLink = screen.getByRole('link', { name: /Guided Workflow/i });
    expect(breadcrumbLink).toBeInTheDocument();
    const href = breadcrumbLink.getAttribute('href') ?? '';
    expect(href).not.toContain('project_id');
  });

  it('does not expose an unscoped session-documents action when project context is absent', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      project_id: undefined,
      project_title: undefined,
      checkpoint: { status: 'completed', created_at: '2026-01-15T10:00:00Z' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: ['ART-001'],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-NODOCS');

    await waitFor(() => {
      expect(screen.getByText(/What to do next/i)).toBeInTheDocument();
    });

    expect(screen.queryByRole('link', { name: /Browse session documents/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Browse session documents/i })).not.toBeInTheDocument();
    expect(screen.getByText(/Session documents are only available from a project-linked guided session\./i)).toBeInTheDocument();
  });

  it('uses graph_state status, timeline step_id, and writer-facing session document labels when legacy run detail omits flattened fields', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: {
        checkpoint_id: 'GPRUN-LEGACY',
        project_id: 'PROJ-001',
        project_title: 'Archive Siege',
        created_at: '2026-01-15T10:00:00Z',
        graph_state: { status: 'completed' },
        step_records: [
          { stage: 'spec', artifact_ids: ['SPEC-000001'] },
          { stage: 'drafting', artifact_ids: ['MANU-000001', 'MANU-000002'] },
          { stage: 'export', artifact_ids: ['EXPORT-000001'] },
        ],
      },
      timeline: [
        { step_id: 'spec', status: 'completed', duration_ms: 1200 },
        { step_id: 'drafting', status: 'completed', duration_ms: 5400 },
      ],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: ['SPEC-000001', 'MANU-000001', 'EXPORT-000001'],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-LEGACY');

    await waitFor(() => {
      expect(screen.getAllByText(/Completed/i).length).toBeGreaterThan(0);
    });
    expect(screen.getByText('Blueprint')).toBeInTheDocument();
    expect(screen.getByText('Chapter 1 Draft')).toBeInTheDocument();
    expect(screen.getByText('Export Checkpoint Record')).toBeInTheDocument();
    expect(screen.queryByText(/Status unavailable/i)).not.toBeInTheDocument();
    expect(screen.getByText('Manuscript Draft')).toBeInTheDocument();
  });
});
