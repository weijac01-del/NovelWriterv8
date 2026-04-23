/**
 * Phase 6 — Project Handoff Lifecycle Tests
 *
 * Current contract: ResultsStep is a routing summary that surfaces project-bound
 * owner-surface links, not an operational editorial/export console.
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen } from '@testing-library/react';
import { ResultsStep } from '../components/golden-path/ResultsStep';
import { renderWithProviders } from './utils';

vi.mock('../api/client', () => ({
  getExportCenter: vi.fn(),
  getProjectHandoffState: vi.fn(),
  getGovernanceExportReadiness: vi.fn(),
}));

import { getExportCenter, getProjectHandoffState, getGovernanceExportReadiness } from '../api/client';

function defaultHandoffState(overrides: Record<string, unknown> = {}) {
  return {
    project_id: 'PROJ-HANDOFF',
    title: 'Handoff Test Project',
    status: 'active',
    workflow_mode: 'hybrid',
    run_id: 'RUN-HANDOFF',
    spec_id: 'SPEC-001',
    workflow_status: 'completed',
    spec_locked: true,
    qa_passed: true,
    revision_applied: false,
    planning_ready: true,
    has_editorial_issues: false,
    export_ready: true,
    export_blockers: [],
    draft_ready: true,
    draft_blockers: [],
    governance_next_actions: [],
    recommended_surfaces: [
      { surface: 'export', label: 'Export Project', reason: 'Project is ready for export', priority: 2, params: {} },
      { surface: 'planning-studio', label: 'Review Planning Studio', reason: 'Planning is complete', priority: 3, params: {} },
      { surface: 'writing-studio', label: 'Open Writing Studio', reason: 'Continue working on chapter prose and read-only reference context', priority: 4, params: {} },
    ],
    blockers: [],
    is_workflow_complete: true,
    is_export_ready: true,
    ...overrides,
  } as never;
}

function defaultRunDetail(overrides: Record<string, unknown> = {}) {
  return {
    checkpoint: {
      status: 'completed',
      project_id: 'PROJ-HANDOFF',
      spec_locked: true,
      qa_passed: true,
      planning_summary: {
        spec_id: 'SPEC-001',
        arc_summary: 'A test arc.',
        total_planned_words: 30000,
        chapter_count: 3,
        narrative_beats: ['hook'],
        chapters: [{ chapter_id: 'CH-001', chapter_number: 1, title: 'Ch 1', summary: 'First chapter', pov_character: 'Hero', word_count_target: 5000, key_events: [], emotional_arc: 'Rising' }],
      },
      ...overrides,
    },
    timeline: [],
    graph: { nodes: [], edges: [] },
    issues: [],
    continuity: [],
    artifacts: ['SPEC-001', 'MANU-001'],
  };
}

describe('Phase 6 — Project Handoff Lifecycle', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    vi.mocked(getExportCenter).mockResolvedValue({ exports: [] } as never);
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
  });

  it('renders recommended surfaces with project-bound links', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState());

    renderWithProviders(<ResultsStep runId="RUN-HANDOFF" runDetail={defaultRunDetail() as never} />);

    expect(await screen.findByTestId('project-handoff')).toBeInTheDocument();
    expect(await screen.findByRole('link', { name: /Open Writing Studio/i })).toHaveAttribute('href', '/workstation?project_id=PROJ-HANDOFF');
    expect(screen.getByRole('link', { name: /Export Project/i })).toHaveAttribute('href', '/export?project_id=PROJ-HANDOFF');
  });

  it('shows planning studio in recommended surfaces', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
      recommended_surfaces: [
        { surface: 'planning-studio', label: 'Review Planning Studio', reason: 'Planning is complete', priority: 1, params: {} },
        { surface: 'writing-studio', label: 'Open Writing Studio', reason: 'Continue working on chapter prose and read-only reference context', priority: 2, params: {} },
      ],
    }));

    renderWithProviders(<ResultsStep runId="RUN-PLAN" runDetail={defaultRunDetail() as never} />);

    expect(await screen.findByTestId('handoff-surface-planning-studio')).toHaveAttribute('href', '/planning?project_id=PROJ-HANDOFF');
  });

  it('routes writing-studio recommendations without tab=planning leakage', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
      recommended_surfaces: [
        { surface: 'writing-studio', label: 'Continue drafting', reason: 'Resume writing', priority: 1, params: { tab: 'planning' } },
      ],
    }));

    renderWithProviders(<ResultsStep runId="RUN-STUDIO-CLEAN" runDetail={defaultRunDetail() as never} />);

    const studioLink = await screen.findByTestId('handoff-surface-writing-studio');
    expect(studioLink).toHaveAttribute('href', '/workstation?project_id=PROJ-HANDOFF');
  });

  it('renders static owner-surface options when API returns no recommendations', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({ recommended_surfaces: [] }));

    renderWithProviders(<ResultsStep runId="RUN-FALLBACK" runDetail={defaultRunDetail() as never} />);

    expect(await screen.findByTestId('open-blueprint')).toHaveAttribute('href', '/blueprint?project_id=PROJ-HANDOFF');
    expect(screen.getByTestId('open-planning-studio')).toHaveAttribute('href', '/planning?project_id=PROJ-HANDOFF');
    expect(screen.getByTestId('open-writing-studio')).toHaveAttribute('href', '/workstation?project_id=PROJ-HANDOFF');
    expect(screen.getByTestId('open-export')).toHaveAttribute('href', '/export?project_id=PROJ-HANDOFF');
  });

  it('always shows begin a new project link regardless of state', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({ recommended_surfaces: [] }));

    renderWithProviders(<ResultsStep runId="RUN-NEW" runDetail={defaultRunDetail() as never} />);

    expect(await screen.findByTestId('handoff-new-project')).toHaveAttribute('href', '/new-run?project_id=PROJ-HANDOFF');
  });

  it('shows the current failed-workflow heading instead of the old next-steps panel contract', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState());

    renderWithProviders(
      <ResultsStep
        runId="RUN-FAILED"
        runDetail={{ ...defaultRunDetail(), checkpoint: { ...defaultRunDetail().checkpoint, status: 'failed' } } as never}
      />,
    );

    expect(await screen.findByText(/Guided setup needs attention/i)).toBeInTheDocument();
    expect(screen.getByText(/Review available outputs below and continue in the owner surfaces/i)).toBeInTheDocument();
  });
});
