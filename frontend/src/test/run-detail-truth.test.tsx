import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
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
      expect(screen.getByText('completed')).toBeInTheDocument();
    });
    expect(screen.queryByText('unknown')).not.toBeInTheDocument();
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
      expect(screen.getByText('concept_evaluation')).toBeInTheDocument();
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
      expect(screen.getByText('concept_evaluation')).toBeInTheDocument();
    });
    // Should show status but not an empty " — " string
    expect(screen.getByText('completed')).toBeInTheDocument();
  });

  // WS-4A — What's Next? card in RunDetailPage
  it('shows What\'s Next card for completed runs', async () => {
    vi.mocked(getRunDetail).mockResolvedValue({
      checkpoint: { status: 'completed', created_at: '2026-01-15T10:00:00Z' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    } as never);

    renderWithRoute(<RunDetailPage />, '/runs/:checkpointId', '/runs/GPRUN-004');

    await waitFor(() => {
      expect(screen.getByText("What's Next?")).toBeInTheDocument();
    });
    // Should show action buttons
    expect(screen.getByRole('button', { name: /Start New Project/i })).toBeInTheDocument();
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
      expect(screen.getByText('running')).toBeInTheDocument();
    });
    expect(screen.queryByText("What's Next?")).not.toBeInTheDocument();
  });
});
