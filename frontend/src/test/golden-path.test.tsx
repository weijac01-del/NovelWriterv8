import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { GoldenPathPage } from '../pages/GoldenPathPage';

// Mock the API client
vi.mock('../api/client', () => ({
  createGoldenPathRun: vi.fn(),
  getGoldenPathRun: vi.fn(),
  greenlightGoldenPathConcept: vi.fn(),
  lockAndContinueGoldenPath: vi.fn(),
  getExportCenter: vi.fn(),
  getWorkflowState: vi.fn(),
  getProjectHandoffState: vi.fn(),
  getGovernanceExportReadiness: vi.fn(),
}));

import { createGoldenPathRun, getGoldenPathRun, greenlightGoldenPathConcept, lockAndContinueGoldenPath, getExportCenter, getWorkflowState, getProjectHandoffState, getGovernanceExportReadiness } from '../api/client';

const mockCreateRun = vi.mocked(createGoldenPathRun);
const mockGetGoldenPathRun = vi.mocked(getGoldenPathRun);
const mockGreenlight = vi.mocked(greenlightGoldenPathConcept);
const mockLockAndContinue = vi.mocked(lockAndContinueGoldenPath);
const mockGetExportCenter = vi.mocked(getExportCenter);
const mockGetWorkflowState = vi.mocked(getWorkflowState);
const mockGetProjectHandoffState = vi.mocked(getProjectHandoffState);
const mockGetGovernanceExportReadiness = vi.mocked(getGovernanceExportReadiness);

function renderGoldenPath() {
  return renderWithProviders(<GoldenPathPage />, ['/new-run']);
}

/** Set up default Phase 6 handoff mocks so ResultsStep renders without errors. */
function seedHandoffMocks() {
  mockGetProjectHandoffState.mockResolvedValue({
    project_id: '',
    title: '',
    status: 'active',
    workflow_mode: null,
    run_id: null,
    spec_id: null,
    workflow_status: 'completed',
    spec_locked: true,
    qa_passed: true,
    revision_applied: false,
    planning_ready: false,
    has_editorial_issues: false,
    export_ready: true,
    export_blockers: [],
    draft_ready: true,
    draft_blockers: [],
    governance_next_actions: [],
    recommended_surfaces: [],
    blockers: [],
    is_workflow_complete: true,
    is_export_ready: true,
  } as never);
  mockGetGovernanceExportReadiness.mockResolvedValue({
    ready: true,
    blocking_reasons: [],
  } as never);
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
  project_id: 'PROJ-001',
  project_title: 'Archive Siege',
  spec_id: null,
  spec_locked: false,
  qa_passed: null,
  revision_applied: false,
  error: null,
  success: false,
};

const specReviewResponse = {
  ...awaitingResponse,
  status: 'awaiting_spec_review',
  selected_concept_id: 'CPT-001',
  spec_id: 'SPEC-001',
  spec_summary: {
    spec_id: 'SPEC-001',
    lock_status: 'unlocked',
    workflow_mode: 'quick_draft',
    governing_state: 'unlocked',
    freshness_state: 'fresh',
    genre: 'Speculative Thriller',
    audience: 'Adult',
    promise: 'A desperate conspiracy thriller.',
    beat_model: '3-act',
    theme: 'Trust under pressure.',
    chapter_count: 6,
    target_word_count: 30000,
    characters: [{ name: 'Emma', role: 'protagonist', arc: 'Naive to determined' }],
    setting: 'Small town archive',
    valid: true,
    issues: [],
  },
};

const completedResponse = {
  run_id: 'test-run-002',
  status: 'completed',
  created_at: '2026-01-01',
  updated_at: '2026-01-01',
  input: {},
  stages: [],
  concept_candidates: [],
  auto_selected_concept_id: 'CPT-001',
  selected_concept_id: 'CPT-001',
  artifact_ids: ['CPT-001', 'SPEC-001', 'draft-ch1', 'qa-report'],
  project_id: 'PROJ-001',
  project_title: 'Archive Siege',
  spec_id: 'SPEC-001',
  spec_locked: true,
  spec_summary: null,
  planning_summary: {
    spec_id: 'SPEC-001',
    arc_summary: 'Emma turns the archive into a public memory trial.',
    total_planned_words: 30000,
    chapter_count: 6,
    narrative_beats: ['inciting incident', 'midpoint reversal'],
    chapters: [
      {
        chapter_id: 'CH-001',
        chapter_number: 1,
        title: 'Static in the Stacks',
        summary: 'Emma discovers the first altered record.',
        pov_character: 'Emma',
        word_count_target: 5000,
        key_events: ['altered archive found'],
        emotional_arc: 'Unease to resolve',
      },
    ],
  },
  qa_passed: true,
  revision_applied: false,
  error: null,
  success: true,
};

const runningResponse = {
  ...specReviewResponse,
  status: 'running',
  spec_locked: false,
  planning_summary: null,
};

describe('Golden Path — Launch Step', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    seedHandoffMocks();
    mockGetExportCenter.mockResolvedValue({ exports: [] });
    mockGetWorkflowState.mockResolvedValue({
      run_id: 'test-run-002',
      status: 'running',
      semantic_stages: [],
      stage_completion: { completed: 0, total: 0 },
      artifact_links: [],
      warnings: [],
      next_required_action: 'Wait',
      updated_at: '2026-01-01',
    } as never);
    mockGetGoldenPathRun.mockResolvedValue(completedResponse as never);
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
  });

  it('renders the launch form with all fields', () => {
    renderGoldenPath();

    expect(screen.getByText('Start a New Novel Project')).toBeInTheDocument();
    expect(screen.getByLabelText(/Working Title/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Genre/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Themes & Keywords/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Story Seed/)).toBeInTheDocument();
    expect(screen.getByLabelText(/AI Drafting/)).toBeInTheDocument();
  });

  it('shows step indicator with launch step active', () => {
    renderGoldenPath();

    expect(screen.getByText('Set Up Your Project')).toBeInTheDocument();
    expect(screen.getByText('Choose a Concept')).toBeInTheDocument();
    expect(screen.getByText('Review & Lock Blueprint')).toBeInTheDocument();
    expect(screen.getByText('Manuscript in Progress')).toBeInTheDocument();
    expect(screen.getByText('Project Files')).toBeInTheDocument();
  });

  it('disables launch button when project name is empty', () => {
    renderGoldenPath();

    const button = screen.getByRole('button', { name: /Start Guided Workflow/i });
    expect(button).toBeDisabled();
  });

  it('enables launch button when project name is provided', async () => {
    const user = userEvent.setup();
    renderGoldenPath();

    const input = screen.getByLabelText(/Working Title/);
    await user.type(input, 'My Test Novel');

    const button = screen.getByRole('button', { name: /Start Guided Workflow/i });
    expect(button).toBeEnabled();
  });

  it('shows the explainer section about what happens next', () => {
    renderGoldenPath();

    expect(screen.getByText('What happens next?')).toBeInTheDocument();
    expect(screen.getByText(/Concept Development/)).toBeInTheDocument();
    expect(screen.getByText(/Novel Blueprint/)).toBeInTheDocument();
    expect(screen.getByText(/Blueprint Lock/)).toBeInTheDocument();
    expect(screen.getByText(/Chapter Planning & Drafting/)).toBeInTheDocument();
    expect(screen.getByText(/Editorial Review/)).toBeInTheDocument();
    expect(screen.getByText(/Export Package/)).toBeInTheDocument();
  });

  it('calls createRun when form is submitted with AI drafting enabled by default', async () => {
    const user = userEvent.setup();

    renderGoldenPath();

    const input = screen.getByLabelText(/Working Title/);
    await user.type(input, 'My Test Novel');

    const button = screen.getByRole('button', { name: /Start Guided Workflow/i });
    await user.click(button);

    expect(mockCreateRun).toHaveBeenCalledWith(expect.objectContaining({
      title: 'My Test Novel',
      use_ai_drafting: true,
    }));
  });
});

describe('Golden Path — Concept Selection', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    seedHandoffMocks();
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
    mockGetGoldenPathRun.mockResolvedValue(completedResponse as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });
  });  it('transitions to concept review after successful run creation', async () => {
    const user = userEvent.setup();

    renderGoldenPath();

    const input = screen.getByLabelText(/Working Title/);
    await user.type(input, 'Progress Test');

    const button = screen.getByRole('button', { name: /Start Guided Workflow/i });
    await user.click(button);

    await waitFor(() => {
      expect(screen.getByText(/Review Concepts & Choose One/)).toBeInTheDocument();
      expect(screen.getByText('Archive Siege')).toBeInTheDocument();
    });
  });

  it('calls greenlight endpoint when a concept is chosen', async () => {
    const user = userEvent.setup();
    mockGreenlight.mockResolvedValue(specReviewResponse as never);

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Stages Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await waitFor(() => {
      expect(screen.getByText('Proxy Past')).toBeInTheDocument();
    });

    await user.click(screen.getAllByRole('button', { name: /Choose This Concept/i })[1]);
    await waitFor(() => expect(mockGreenlight).toHaveBeenCalledWith('test-run-002', 'CPT-002'));
  });
});

describe('Golden Path — Results Step', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    seedHandoffMocks();
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
    mockGreenlight.mockResolvedValue(specReviewResponse as never);
    mockLockAndContinue.mockResolvedValue(runningResponse as never);
    mockGetGoldenPathRun.mockResolvedValue(completedResponse as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });
  });

  it('transitions to spec review then results', async () => {
    const user = userEvent.setup();

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Results Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);

    // Should transition to blueprint review
    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });
    expect(screen.getByText('🧭 Mode: Quick Draft')).toBeInTheDocument();

    // Approve blueprint review before locking
    await user.click(screen.getByTestId('spec-review-approval-checkbox'));

    // Lock and continue
    await user.click(screen.getByRole('button', { name: /Lock Blueprint & Continue/i }));

    await waitFor(() => {
      expect(mockGetGoldenPathRun).toHaveBeenCalledWith('test-run-002');
    });

    await waitFor(() => {
      expect(screen.getByText('📖 Project Files')).toBeInTheDocument();
    });
  });

  it('displays categorized artifacts in results', async () => {
    const user = userEvent.setup();
    mockLockAndContinue.mockResolvedValue({
      ...runningResponse,
      run_id: 'test-run-arts',
      artifact_ids: ['CPT-001', 'SPEC-001', 'draft-ch1', 'qa-report'],
    } as never);
    mockGetGoldenPathRun.mockResolvedValue({
      ...completedResponse,
      run_id: 'test-run-arts',
      artifact_ids: ['CPT-001', 'SPEC-001', 'draft-ch1', 'qa-report'],
    } as never);

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Artifacts Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);
    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });
    await user.click(screen.getByTestId('spec-review-approval-checkbox'));
    await user.click(screen.getByRole('button', { name: /Lock Blueprint & Continue/i }));

    await waitFor(() => {
      expect(screen.getByText('CPT-001')).toBeInTheDocument();
      expect(screen.getByText('SPEC-001')).toBeInTheDocument();
      expect(screen.getByText('draft-ch1')).toBeInTheDocument();
      expect(screen.getByText(/qa-report/)).toBeInTheDocument();
    });
  });

  it('shows result section headers', async () => {
    const user = userEvent.setup();

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Headers Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);
    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });
    await user.click(screen.getByTestId('spec-review-approval-checkbox'));
    await user.click(screen.getByRole('button', { name: /Lock Blueprint & Continue/i }));

    await waitFor(() => {
      expect(screen.getByText('Story Concept')).toBeInTheDocument();
      expect(screen.getByText('Novel Blueprint')).toBeInTheDocument();
      expect(screen.getByText('Manuscript Draft')).toBeInTheDocument();
      expect(screen.getByText('Editorial Review Checkpoint')).toBeInTheDocument();
    });
  });

  it('shows export section', async () => {
    const user = userEvent.setup();
    mockGetExportCenter.mockResolvedValue({
      exports: [
        {
          name: 'novel.epub',
          path: '06_EXPORTS/proj-001/novel.epub',
          size: 51200,
          format: 'epub',
          download_url: '/api/export-center/download?path=06_EXPORTS%2Fproj-001%2Fnovel.epub',
        },
      ],
    });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Export Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);
    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });
    await user.click(screen.getByTestId('spec-review-approval-checkbox'));
    await user.click(screen.getByRole('button', { name: /Lock Blueprint & Continue/i }));

    await waitFor(() => {
      expect(screen.getByTestId('export-download-novel.epub')).toHaveAttribute(
        'href',
        '/api/export-center/download?path=06_EXPORTS%2Fproj-001%2Fnovel.epub',
      );
      expect(screen.getByText(/EPUB/)).toBeInTheDocument();
    });
  });

  it('shows action buttons on results page', async () => {
    const user = userEvent.setup();

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Actions Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);
    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });
    await user.click(screen.getByTestId('spec-review-approval-checkbox'));
    await user.click(screen.getByRole('button', { name: /Lock Blueprint & Continue/i }));

    await waitFor(() => {
      expect(screen.getByText('View Workflow Details')).toBeInTheDocument();
      expect(screen.getByText('Browse All Documents')).toBeInTheDocument();
      // Phase 6: action bar now shows "Progress & Quality" instead of "Start Another Project"
      expect(screen.getByTestId('open-progress-quality')).toBeInTheDocument();
    });
  });
});

describe('Golden Path — Spec Review Approval Gate', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    seedHandoffMocks();
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
    mockGreenlight.mockResolvedValue(specReviewResponse as never);
    mockLockAndContinue.mockResolvedValue(runningResponse as never);
    mockGetGoldenPathRun.mockResolvedValue(completedResponse as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });
  });

  it('lock button is disabled until review approval checkbox is checked', async () => {
    const user = userEvent.setup();

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Launch Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);

    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });

    // Lock button should be disabled before approval
    const lockButton = screen.getByRole('button', { name: /Lock Blueprint & Continue/i });
    expect(lockButton).toBeDisabled();

    // Check the approval checkbox
    await user.click(screen.getByTestId('spec-review-approval-checkbox'));

    // Lock button should now be enabled
    expect(lockButton).toBeEnabled();
  });

  it('shows hint text when review not yet approved', async () => {
    const user = userEvent.setup();

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Hint Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);

    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });

    expect(screen.getByText(/You must confirm your review above before locking/)).toBeInTheDocument();
  });
});

describe('Golden Path — Export Download Button', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    seedHandoffMocks();
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
    mockGreenlight.mockResolvedValue(specReviewResponse as never);
    mockLockAndContinue.mockResolvedValue(runningResponse as never);
    mockGetGoldenPathRun.mockResolvedValue(completedResponse as never);
  });

  it('renders download buttons for each export file', async () => {
    const user = userEvent.setup();
    mockGetExportCenter.mockResolvedValue({
      exports: [
        {
          name: 'manuscript.md',
          path: '06_EXPORTS/golden-path-test-run-002/manuscript.md',
          size: 102400,
          format: 'md',
          download_url: '/api/export-center/download?path=06_EXPORTS%2Fgolden-path-test-run-002%2Fmanuscript.md',
        },
        {
          name: 'spec.json',
          path: '06_EXPORTS/golden-path-test-run-002/spec.json',
          size: 8192,
          format: 'json',
        },
      ],
    });

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Download Btn Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);
    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });
    await user.click(screen.getByTestId('spec-review-approval-checkbox'));
    await user.click(screen.getByRole('button', { name: /Lock Blueprint & Continue/i }));

    await waitFor(() => {
      const mdBtn = screen.getByTestId('export-download-manuscript.md');
      expect(mdBtn).toHaveAttribute('download', 'manuscript.md');
      expect(mdBtn).toHaveAttribute(
        'href',
        '/api/export-center/download?path=06_EXPORTS%2Fgolden-path-test-run-002%2Fmanuscript.md',
      );
      expect(mdBtn.textContent).toContain('Download');

      const jsonBtn = screen.getByTestId('export-download-spec.json');
      expect(jsonBtn).toHaveAttribute('download', 'spec.json');
      expect(jsonBtn.textContent).toContain('Download');
    });
  });
});

describe('Golden Path — Error States', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    seedHandoffMocks();
    mockCreateRun.mockResolvedValue(awaitingResponse as never);
    mockGreenlight.mockResolvedValue(specReviewResponse as never);
    mockGetGoldenPathRun.mockResolvedValue(completedResponse as never);
    mockGetExportCenter.mockResolvedValue({ exports: [] });
  });

  it('shows error toast when run creation fails', async () => {
    const user = userEvent.setup();
    mockCreateRun.mockRejectedValue(new Error('Server error'));

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Error Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));

    // Should stay on launch step
    await waitFor(() => {
      expect(screen.getByText('Start a New Novel Project')).toBeInTheDocument();
    });
  });

  it('shows partial results banner when run fails', async () => {
    const user = userEvent.setup();
    mockLockAndContinue.mockResolvedValue({
      ...runningResponse,
      run_id: 'test-run-fail',
    } as never);
    mockGetGoldenPathRun.mockResolvedValue({
      ...completedResponse,
      run_id: 'test-run-fail',
      status: 'failed',
      artifact_ids: ['CPT-001'],
      spec_locked: false,
      qa_passed: false,
      error: 'Pipeline crashed',
      success: false,
    } as never);

    renderGoldenPath();

    await user.type(screen.getByLabelText(/Working Title/), 'Fail Test');
    await user.click(screen.getByRole('button', { name: /Start Guided Workflow/i }));
    await user.click((await screen.findAllByRole('button', { name: /Choose This Concept/i }))[0]);
    await waitFor(() => {
      expect(screen.getByText('Review Novel Blueprint')).toBeInTheDocument();
    });
    await user.click(screen.getByTestId('spec-review-approval-checkbox'));
    await user.click(screen.getByRole('button', { name: /Lock Blueprint & Continue/i }));

    await waitFor(() => {
      expect(screen.getByText(/Partial Project Files/)).toBeInTheDocument();
      expect(screen.getByText('Pipeline crashed')).toBeInTheDocument();
    });
  });

  it('blocks resume when the workflow belongs to a different project than the route context', async () => {
    mockGetGoldenPathRun.mockResolvedValue({
      ...completedResponse,
      run_id: 'RUN-MISMATCH',
      project_id: 'PROJ-OTHER',
      project_title: 'Other Project',
    } as never);

    renderWithProviders(
      <GoldenPathPage />,
      ['/new-run?project_id=PROJ-001&run_id=RUN-MISMATCH&resume=1'],
    );

    expect(await screen.findByText('This workflow belongs to a different project.')).toBeInTheDocument();
    expect(screen.getByText(/RUN-MISMATCH/)).toBeInTheDocument();
    expect(screen.getByText(/PROJ-OTHER/)).toBeInTheDocument();
  });
});
