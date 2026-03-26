import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { GoldenPathPage } from '../pages/GoldenPathPage';

// Mock the API client
vi.mock('../api/client', () => ({
  createRun: vi.fn(),
  getRunDetail: vi.fn(),
  getExportCenter: vi.fn(),
}));

import { createRun, getRunDetail, getExportCenter } from '../api/client';

const mockCreateRun = vi.mocked(createRun);
const mockGetRunDetail = vi.mocked(getRunDetail);
const mockGetExportCenter = vi.mocked(getExportCenter);

function renderGoldenPath() {
  return renderWithProviders(<GoldenPathPage />, ['/new-run']);
}

describe('Golden Path — Launch Step', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders the launch form with all fields', () => {
    renderGoldenPath();

    expect(screen.getByText('Start a New Novel Run')).toBeInTheDocument();
    expect(screen.getByLabelText(/Project Name/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Genre/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Themes & Keywords/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Seed Inspiration/)).toBeInTheDocument();
  });

  it('shows step indicator with launch step active', () => {
    renderGoldenPath();

    expect(screen.getByText('Set Up Your Run')).toBeInTheDocument();
    expect(screen.getByText('Writing in Progress')).toBeInTheDocument();
    expect(screen.getByText('Your Novel Output')).toBeInTheDocument();
  });

  it('disables launch button when project name is empty', () => {
    renderGoldenPath();

    const button = screen.getByRole('button', { name: /Run NovelWriter/i });
    expect(button).toBeDisabled();
  });

  it('enables launch button when project name is provided', async () => {
    const user = userEvent.setup();
    renderGoldenPath();

    const input = screen.getByLabelText(/Project Name/);
    await user.type(input, 'My Test Novel');

    const button = screen.getByRole('button', { name: /Run NovelWriter/i });
    expect(button).toBeEnabled();
  });

  it('shows the explainer section about what happens next', () => {
    renderGoldenPath();

    expect(screen.getByText('What happens when you click Run?')).toBeInTheDocument();
    expect(screen.getByText(/Concept Generation/)).toBeInTheDocument();
    expect(screen.getByText(/Novel Spec/)).toBeInTheDocument();
    expect(screen.getByText(/Spec Lock/)).toBeInTheDocument();
    expect(screen.getByText(/Chapter Planning & Drafting/)).toBeInTheDocument();
    expect(screen.getByText(/Quality Assurance/)).toBeInTheDocument();
    expect(screen.getByText(/Export/)).toBeInTheDocument();
  });

  it('calls createRun when form is submitted', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-001', status: 'pending' });

    renderGoldenPath();

    const input = screen.getByLabelText(/Project Name/);
    await user.type(input, 'My Test Novel');

    const button = screen.getByRole('button', { name: /Run NovelWriter/i });
    await user.click(button);

    expect(mockCreateRun).toHaveBeenCalledWith('novel_pipeline', 'My Test Novel');
  });
});

describe('Golden Path — Progress Step', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('transitions to progress step after successful run creation', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-002', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'running' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    });

    renderGoldenPath();

    const input = screen.getByLabelText(/Project Name/);
    await user.type(input, 'Progress Test');

    const button = screen.getByRole('button', { name: /Run NovelWriter/i });
    await user.click(button);

    await waitFor(() => {
      // The progress title should appear (distinct from the step indicator label)
      expect(screen.getByText(/Writing in Progress…/)).toBeInTheDocument();
    });
  });

  it('shows pipeline stages in progress view', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-003', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'running' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Stages Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    await waitFor(() => {
      expect(screen.getByText('Input Normalization')).toBeInTheDocument();
      expect(screen.getByText('Concept Generation')).toBeInTheDocument();
      expect(screen.getByText('Concept Evaluation')).toBeInTheDocument();
      expect(screen.getByText('Chapter Planning')).toBeInTheDocument();
      expect(screen.getByText('Drafting')).toBeInTheDocument();
      expect(screen.getByText('Continuity Check')).toBeInTheDocument();
      expect(screen.getByText('Quality Evaluation')).toBeInTheDocument();
    });
  });

  it('shows run ID in progress view', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'run-abc-123', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'running' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'ID Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    await waitFor(() => {
      expect(screen.getByText('run-abc-123')).toBeInTheDocument();
    });
  });
});

describe('Golden Path — Results Step', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('transitions to results when run completes', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-done', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'completed' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: ['concept-001', 'spec-001', 'draft-chapter-1'],
    });
    mockGetExportCenter.mockResolvedValue({ exports: [] });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Results Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    await waitFor(() => {
      expect(screen.getByText('Your Novel Output')).toBeInTheDocument();
    });
  });

  it('displays categorized artifacts in results', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-arts', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'completed' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: ['concept-main', 'novel-spec-v1', 'draft-ch1', 'qa-report'],
    });
    mockGetExportCenter.mockResolvedValue({ exports: [] });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Artifacts Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    await waitFor(() => {
      expect(screen.getByText('concept-main')).toBeInTheDocument();
      expect(screen.getByText('novel-spec-v1')).toBeInTheDocument();
      expect(screen.getByText('draft-ch1')).toBeInTheDocument();
      expect(screen.getByText('qa-report')).toBeInTheDocument();
    });
  });

  it('shows result section headers', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-headers', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'completed' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    });
    mockGetExportCenter.mockResolvedValue({ exports: [] });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Headers Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    await waitFor(() => {
      expect(screen.getByText('Concept')).toBeInTheDocument();
      expect(screen.getByText('Novel Spec')).toBeInTheDocument();
      expect(screen.getByText('Draft')).toBeInTheDocument();
      expect(screen.getByText('Quality & Continuity')).toBeInTheDocument();
    });
  });

  it('shows export section', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-export', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'completed' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    });
    mockGetExportCenter.mockResolvedValue({
      exports: [
        { name: 'novel.epub', path: '/exports/novel.epub', size: 51200, format: 'epub' },
      ],
    });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Export Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    await waitFor(() => {
      expect(screen.getByText('novel.epub')).toBeInTheDocument();
      expect(screen.getByText(/EPUB/)).toBeInTheDocument();
    });
  });

  it('shows action buttons on results page', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-actions', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'completed' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [],
      continuity: [],
      artifacts: [],
    });
    mockGetExportCenter.mockResolvedValue({ exports: [] });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Actions Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    await waitFor(() => {
      expect(screen.getByText('View Full Run Details')).toBeInTheDocument();
      expect(screen.getByText('Browse All Artifacts')).toBeInTheDocument();
      expect(screen.getByText(/Start Another Run/)).toBeInTheDocument();
    });
  });
});

describe('Golden Path — Error States', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('shows error toast when run creation fails', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockRejectedValue(new Error('Server error'));

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Error Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    // Should stay on launch step
    await waitFor(() => {
      expect(screen.getByText('Start a New Novel Run')).toBeInTheDocument();
    });
  });

  it('shows partial results banner when run fails', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({ run_id: 'test-run-fail', status: 'pending' });
    mockGetRunDetail.mockResolvedValue({
      checkpoint: { status: 'failed' },
      timeline: [],
      graph: { nodes: [], edges: [] },
      issues: [{ id: 'i1', severity: 'error', description: 'Pipeline crashed' }],
      continuity: [],
      artifacts: ['concept-partial'],
    });
    mockGetExportCenter.mockResolvedValue({ exports: [] });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Fail Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));

    await waitFor(() => {
      expect(screen.getByText(/Partial Results/)).toBeInTheDocument();
      expect(screen.getByText('Pipeline crashed')).toBeInTheDocument();
    });
  });
});
