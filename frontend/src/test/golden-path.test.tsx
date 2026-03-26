import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { GoldenPathPage } from '../pages/GoldenPathPage';

// Mock the API client
vi.mock('../api/client', () => ({
  createGoldenPathRun: vi.fn(),
  greenlightGoldenPathConcept: vi.fn(),
  getExportCenter: vi.fn(),
}));

import { createGoldenPathRun, greenlightGoldenPathConcept, getExportCenter } from '../api/client';

const mockCreateRun = vi.mocked(createGoldenPathRun);
const mockGreenlight = vi.mocked(greenlightGoldenPathConcept);
const mockGetExportCenter = vi.mocked(getExportCenter);

function renderGoldenPath() {
  return renderWithProviders(<GoldenPathPage />, ['/new-run']);
}

const awaitingResponse = {
  run_id: 'test-run-002',
  status: 'awaiting_concept_greenlight',
  created_at: '2026-01-01',
  updated_at: '2026-01-01',
  input: {},
  stages: [],
  concept_candidates: [
    {
      concept: {
        metadata: { id: 'CPT-001', summary: 'Archive Siege' },
        logline: 'An archivist fights a memory startup rewriting town history.',
        target_audience: 'Adult commercial thriller readers',
        differentiation: 'Civic conspiracy through memory economics.',
        risk_flags: ['high-concept execution'],
        trope_bundle: { must: ['conspiracy'], prefer: ['small town'], avoid: ['aliens'] },
      },
      scores: { premise_clarity: 0.8 },
      total_score: 0.82,
      selection_reason: 'Top score',
    },
    {
      concept: {
        metadata: { id: 'CPT-002', summary: 'Proxy Past' },
        logline: 'Citizens rent curated past identities to survive.',
        target_audience: 'Adult speculative readers',
        differentiation: 'Identity rental economy thriller.',
        risk_flags: [],
        trope_bundle: { must: ['identity crisis'], prefer: [], avoid: [] },
      },
      scores: { premise_clarity: 0.7 },
      total_score: 0.74,
      selection_reason: '',
    },
  ],
  auto_selected_concept_id: 'CPT-001',
  selected_concept_id: null,
  artifact_ids: ['PKT-001', 'PKT-002', 'CPT-001', 'CPT-002'],
  spec_id: null,
  spec_locked: false,
  qa_passed: null,
  revision_applied: false,
  error: null,
  success: false,
};

describe('Golden Path — Launch Step', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockGetExportCenter.mockResolvedValue({ exports: [] });
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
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
    expect(screen.getByText('Greenlight a Concept')).toBeInTheDocument();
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

    renderGoldenPath();

    const input = screen.getByLabelText(/Project Name/);
    await user.type(input, 'My Test Novel');

    const button = screen.getByRole('button', { name: /Run NovelWriter/i });
    await user.click(button);

    expect(mockCreateRun).toHaveBeenCalled();
  });
});

describe('Golden Path — Concept Selection', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });
  });

  it('transitions to concept review after successful run creation', async () => {
    const user = userEvent.setup();

    renderGoldenPath();

    const input = screen.getByLabelText(/Project Name/);
    await user.type(input, 'Progress Test');

    const button = screen.getByRole('button', { name: /Run NovelWriter/i });
    await user.click(button);

    await waitFor(() => {
      expect(screen.getByText(/Review Concepts & Greenlight One/)).toBeInTheDocument();
      expect(screen.getByText('Archive Siege')).toBeInTheDocument();
    });
  });

  it('calls greenlight endpoint when a concept is chosen', async () => {
    const user = userEvent.setup();
    mockGreenlight.mockResolvedValue({
      ...awaitingResponse,
      status: 'completed',
      selected_concept_id: 'CPT-002',
      artifact_ids: ['CPT-001', 'CPT-002', 'SPEC-001', 'EXPORT-001'],
      spec_locked: true,
      success: true,
    } as never);

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Stages Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));
    await waitFor(() => {
      expect(screen.getByText('Proxy Past')).toBeInTheDocument();
    });

    await user.click(screen.getAllByRole('button', { name: /Greenlight This Concept/i })[1]);
    await waitFor(() => expect(mockGreenlight).toHaveBeenCalledWith('test-run-002', 'CPT-002'));
  });
});

describe('Golden Path — Results Step', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
    mockGreenlight.mockResolvedValue({
      run_id: 'default-run',
      status: 'completed',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: 'CPT-001',
      artifact_ids: ['CPT-001', 'SPEC-001'],
      spec_id: 'SPEC-001',
      spec_locked: true,
      qa_passed: true,
      revision_applied: false,
      error: null,
      success: true,
    } as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });
  });

  it('transitions to results when run completes', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({
      run_id: 'test-run-done',
      status: 'awaiting_concept_greenlight',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [
        {
          concept: {
            metadata: { id: 'CPT-001', summary: 'Archive Siege' },
            logline: 'A memory-market conspiracy.',
            target_audience: 'Adults',
            differentiation: 'Conspiracy archive thriller',
            risk_flags: [],
            trope_bundle: { must: ['conspiracy'], prefer: [], avoid: [] },
          },
          scores: {},
          total_score: 0.9,
          selection_reason: 'Top score',
        },
      ],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: null,
      artifact_ids: ['CPT-001'],
      spec_id: null,
      spec_locked: false,
      qa_passed: null,
      revision_applied: false,
      error: null,
      success: false,
    } as never);
    mockGreenlight.mockResolvedValue({
      run_id: 'test-run-done',
      status: 'completed',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: 'CPT-001',
      artifact_ids: ['CPT-001', 'SPEC-001', 'draft-chapter-1'],
      spec_id: 'SPEC-001',
      spec_locked: true,
      qa_passed: true,
      revision_applied: false,
      error: null,
      success: true,
    } as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Results Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));
    await user.click((await screen.findAllByRole('button', { name: /Greenlight This Concept/i }))[0]);

    await waitFor(() => {
      expect(screen.getByText('Your Novel Output')).toBeInTheDocument();
    });
  });

  it('displays categorized artifacts in results', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockResolvedValue({
      run_id: 'test-run-arts',
      status: 'awaiting_concept_greenlight',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [{
        concept: {
          metadata: { id: 'CPT-001', summary: 'Archive Siege' },
          logline: 'A concept.',
          target_audience: 'Adults',
          differentiation: 'Fresh',
          risk_flags: [],
          trope_bundle: { must: ['conspiracy'], prefer: [], avoid: [] },
        },
        scores: {},
        total_score: 0.9,
        selection_reason: 'Top',
      }],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: null,
      artifact_ids: ['CPT-001'],
      spec_id: null,
      spec_locked: false,
      qa_passed: null,
      revision_applied: false,
      error: null,
      success: false,
    } as never);
    mockGreenlight.mockResolvedValue({
      run_id: 'test-run-arts',
      status: 'completed',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: 'CPT-001',
      artifact_ids: ['CPT-001', 'SPEC-001', 'draft-ch1', 'qa-report'],
      spec_id: 'SPEC-001',
      spec_locked: true,
      qa_passed: true,
      revision_applied: false,
      error: null,
      success: true,
    } as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Artifacts Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));
    await user.click((await screen.findAllByRole('button', { name: /Greenlight This Concept/i }))[0]);

    await waitFor(() => {
      expect(screen.getByText('CPT-001')).toBeInTheDocument();
      expect(screen.getByText('SPEC-001')).toBeInTheDocument();
      expect(screen.getByText('draft-ch1')).toBeInTheDocument();
      expect(screen.getByText('qa-report')).toBeInTheDocument();
    });
  });

  it('shows result section headers', async () => {
    const user = userEvent.setup();
    mockGreenlight.mockResolvedValue({
      run_id: 'test-run-headers',
      status: 'completed',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: 'CPT-001',
      artifact_ids: [],
      spec_id: null,
      spec_locked: true,
      qa_passed: true,
      revision_applied: false,
      error: null,
      success: true,
    } as never);

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Headers Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));
    await user.click((await screen.findAllByRole('button', { name: /Greenlight This Concept/i }))[0]);

    await waitFor(() => {
      expect(screen.getByText('Concept')).toBeInTheDocument();
      expect(screen.getByText('Novel Spec')).toBeInTheDocument();
      expect(screen.getByText('Draft')).toBeInTheDocument();
      expect(screen.getByText('Quality & Continuity')).toBeInTheDocument();
    });
  });

  it('shows export section', async () => {
    const user = userEvent.setup();
    mockGreenlight.mockResolvedValue({
      run_id: 'test-run-export',
      status: 'completed',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: 'CPT-001',
      artifact_ids: [],
      spec_id: null,
      spec_locked: true,
      qa_passed: true,
      revision_applied: false,
      error: null,
      success: true,
    } as never);
    mockGetExportCenter.mockResolvedValue({
      exports: [
        { name: 'novel.epub', path: '/exports/novel.epub', size: 51200, format: 'epub' },
      ],
    });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Export Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));
    await user.click((await screen.findAllByRole('button', { name: /Greenlight This Concept/i }))[0]);

    await waitFor(() => {
      expect(screen.getByText('novel.epub')).toBeInTheDocument();
      expect(screen.getByText(/EPUB/)).toBeInTheDocument();
    });
  });

  it('shows action buttons on results page', async () => {
    const user = userEvent.setup();
    mockGreenlight.mockResolvedValue({
      run_id: 'test-run-actions',
      status: 'completed',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: 'CPT-001',
      artifact_ids: [],
      spec_id: null,
      spec_locked: true,
      qa_passed: true,
      revision_applied: false,
      error: null,
      success: true,
    } as never);

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Actions Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));
    await user.click((await screen.findAllByRole('button', { name: /Greenlight This Concept/i }))[0]);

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
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });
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
    mockGreenlight.mockResolvedValue({
      run_id: 'test-run-fail',
      status: 'failed',
      created_at: '2026-01-01',
      updated_at: '2026-01-01',
      input: {},
      stages: [],
      concept_candidates: [],
      auto_selected_concept_id: 'CPT-001',
      selected_concept_id: 'CPT-001',
      artifact_ids: ['CPT-001'],
      spec_id: null,
      spec_locked: false,
      qa_passed: false,
      revision_applied: false,
      error: 'Pipeline crashed',
      success: false,
    } as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Project Name/), 'Fail Test');
    await user.click(screen.getByRole('button', { name: /Run NovelWriter/i }));
    await user.click((await screen.findAllByRole('button', { name: /Greenlight This Concept/i }))[0]);

    await waitFor(() => {
      expect(screen.getByText(/Partial Results/)).toBeInTheDocument();
      expect(screen.getByText('Pipeline crashed')).toBeInTheDocument();
    });
  });
});
