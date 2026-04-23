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

function buildRunDetail(overrides: Record<string, unknown> = {}) {
  return {
    project_title: 'Archive Siege',
    checkpoint: {
      status: 'completed',
      project_id: 'PROJ-777',
      spec_locked: true,
      planning_summary: {
        spec_id: 'SPEC-000001',
        arc_summary: 'A conspiracy hardens into open revolt.',
        total_planned_words: 30000,
        chapter_count: 3,
        narrative_beats: ['hook', 'reversal'],
        chapters: [
          {
            chapter_id: 'CH-001',
            chapter_number: 1,
            title: 'Signal Fire',
            summary: 'The archive burns and the investigation begins.',
            pov_character: 'Emma',
            word_count_target: 5000,
            key_events: ['archive burns'],
            emotional_arc: 'Shock to resolve',
          },
        ],
      },
    },
    timeline: [],
    graph: { nodes: [], edges: [] },
    issues: [],
    continuity: [],
    artifacts: ['SPEC-000001', 'CONCEPT-000001'],
    ...overrides,
  } as never;
}

function buildCheckpoint(overrides: Record<string, unknown> = {}) {
  return {
    status: 'completed',
    project_id: 'PROJ-777',
    spec_locked: true,
    planning_summary: {
      spec_id: 'SPEC-000001',
      arc_summary: 'A conspiracy hardens into open revolt.',
      total_planned_words: 30000,
      chapter_count: 3,
      narrative_beats: ['hook', 'reversal'],
      chapters: [
        {
          chapter_id: 'CH-001',
          chapter_number: 1,
          title: 'Signal Fire',
          summary: 'The archive burns and the investigation begins.',
          pov_character: 'Emma',
          word_count_target: 5000,
          key_events: ['archive burns'],
          emotional_arc: 'Shock to resolve',
        },
      ],
    },
    ...overrides,
  };
}

describe('results step', () => {
  beforeEach(() => {
    vi.mocked(getExportCenter).mockResolvedValue({ exports: [] } as never);
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'PROJ-777',
      title: '',
      status: 'active',
      workflow_mode: null,
      run_id: null,
      spec_id: null,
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
      recommended_surfaces: [],
      blockers: [],
      is_workflow_complete: true,
      is_export_ready: true,
    } as never);
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
  });

  it('routes concept, blueprint, planning, and draft artifacts to owner surfaces with writer-facing labels', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-001"
        runDetail={buildRunDetail({ artifacts: ['SPEC-000001', 'CONCEPT-000001', 'PLAN-000001', 'MANU-000001'] })}
      />,
    );

    expect(await screen.findByRole('link', { name: 'Selected concept for Archive Siege' })).toHaveAttribute(
      'href',
      '/runs/RUN-001?project_id=PROJ-777',
    );
    expect(screen.getByRole('link', { name: 'Novel Blueprint' })).toHaveAttribute('href', '/blueprint?project_id=PROJ-777');
    expect(screen.getByRole('link', { name: /Open in Blueprint/i })).toHaveAttribute('href', '/blueprint?project_id=PROJ-777');
    expect(screen.getByRole('link', { name: 'Open Planning Studio' })).toHaveAttribute('href', '/planning?project_id=PROJ-777');
    expect(screen.getByRole('link', { name: 'Chapter draft 1' })).toHaveAttribute('href', '/workstation?project_id=PROJ-777');
    expect(screen.queryByText('SPEC-000001')).not.toBeInTheDocument();
    expect(screen.queryByText('MANU-000001')).not.toBeInTheDocument();
  });

  it('renders the current planning summary table and canonical planning links', async () => {
    renderWithProviders(<ResultsStep runId="RUN-PLAN" runDetail={buildRunDetail()} />);

    expect(await screen.findByText(/A conspiracy hardens into open revolt/)).toBeInTheDocument();
    expect(screen.getByText('Signal Fire')).toBeInTheDocument();
    expect(screen.getByText('Emma')).toBeInTheDocument();
    expect(screen.getByText('5,000')).toBeInTheDocument();
    const planningLinks = screen.getAllByRole('link', { name: /Open Planning Studio/i });
    planningLinks.forEach((link) => {
      expect(link).toHaveAttribute('href', '/planning?project_id=PROJ-777');
    });
  });

  it('describes unlocked blueprints with draft-stage copy', async () => {
    renderWithProviders(
      <ResultsStep runId="RUN-UNLOCKED" runDetail={buildRunDetail({ checkpoint: buildCheckpoint({ spec_locked: false }) })} />,
    );

    expect(await screen.findByText(/Your current Blueprint draft\. Lock it in Blueprint when ready\./i)).toBeInTheDocument();
  });

  it('describes locked blueprints as locked governing documents', async () => {
    renderWithProviders(
      <ResultsStep runId="RUN-LOCKED" runDetail={buildRunDetail({ checkpoint: buildCheckpoint({ spec_locked: true }) })} />,
    );

    expect(await screen.findByText(/The locked Blueprint for cast, plot, world, and structure\./i)).toBeInTheDocument();
  });

  it('renders project handoff recommendations plus export and new-project fallbacks', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'PROJ-777',
      title: '',
      status: 'active',
      workflow_mode: null,
      run_id: null,
      spec_id: null,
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
        { surface: 'writing-studio', label: 'Open Writing Studio', reason: 'Continue drafting', priority: 1, params: {} },
        { surface: 'planning-studio', label: 'Review Planning Studio', reason: 'Check planning', priority: 2, params: {} },
      ],
      blockers: [],
      is_workflow_complete: true,
      is_export_ready: true,
    } as never);

    renderWithProviders(<ResultsStep runId="RUN-HANDOFF" runDetail={buildRunDetail()} />);

    expect(await screen.findByTestId('recommended-surfaces')).toBeInTheDocument();
    expect(await screen.findByRole('link', { name: /Open Writing Studio/i })).toHaveAttribute('href', '/workstation?project_id=PROJ-777');
    expect(screen.getByRole('link', { name: /Review Planning Studio/i })).toHaveAttribute('href', '/planning?project_id=PROJ-777');
    expect(screen.getByTestId('handoff-export')).toHaveAttribute('href', '/export?project_id=PROJ-777');
    expect(screen.getByTestId('handoff-new-project')).toHaveAttribute('href', '/new-run?project_id=PROJ-777');
  });

  it('falls back to static owner-surface links when handoff recommendations are unavailable', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'PROJ-777',
      title: '',
      status: 'active',
      workflow_mode: null,
      run_id: null,
      spec_id: null,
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
      recommended_surfaces: [],
      blockers: [],
      is_workflow_complete: true,
      is_export_ready: true,
    } as never);

    renderWithProviders(<ResultsStep runId="RUN-FALLBACK" runDetail={buildRunDetail()} />);

    expect(await screen.findByText(/Continue in the owner surfaces/i)).toBeInTheDocument();
    expect(screen.getByTestId('open-blueprint')).toHaveAttribute('href', '/blueprint?project_id=PROJ-777');
    expect(screen.getByTestId('open-planning-studio')).toHaveAttribute('href', '/planning?project_id=PROJ-777');
    expect(screen.getByTestId('open-writing-studio')).toHaveAttribute('href', '/workstation?project_id=PROJ-777');
    expect(screen.getByTestId('open-export')).toHaveAttribute('href', '/export?project_id=PROJ-777');
  });

  it('keeps other artifact labels writer-facing and non-clickable', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-OTHER"
        runDetail={buildRunDetail({ artifacts: ['SPEC-000001', 'MISC-000001', 'LOG-000001'] })}
      />,
    );

    expect(await screen.findByText('Project document 1')).toBeInTheDocument();
    expect(screen.getByText('Project document 2')).toBeInTheDocument();
    expect(screen.getByText('Project document 1').closest('a')).toBeNull();
    expect(screen.queryAllByRole('link').some((link) => (link.getAttribute('href') || '').includes('/artifacts/'))).toBe(false);
  });

  it('uses the current failure header when guided setup stops early', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-FAIL"
        runDetail={buildRunDetail({ checkpoint: buildCheckpoint({ status: 'failed' }), artifacts: ['CONCEPT-000001'] })}
      />,
    );

    expect(await screen.findByText(/Guided setup needs attention/i)).toBeInTheDocument();
    expect(screen.getByText(/The guided pass did not complete/i)).toBeInTheDocument();
  });
});
