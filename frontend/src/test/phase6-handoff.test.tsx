/**
 * Phase 6 — Project Handoff Lifecycle Tests
 *
 * Tests cross-surface project continuity, handoff correctness,
 * governance-aware routing, export readiness, and editorial/revision flow.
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

  describe('Scenario 1: Happy-path workflow completion into Writing Studio', () => {
    it('renders recommended surfaces with project-bound links', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState());

      renderWithProviders(
        <ResultsStep runId="RUN-HANDOFF" runDetail={defaultRunDetail() as never} />,
      );

      // Project handoff section should render
      expect(await screen.findByTestId('project-handoff')).toBeInTheDocument();
      // Writing Studio action should be present with correct project context
      const studioBtn = screen.getByTestId('open-writing-studio');
      expect(studioBtn).toHaveAttribute('href', '/workstation?project_id=PROJ-HANDOFF');
    });
  });

  describe('Scenario 2: Workflow completion into planning review', () => {
    it('shows planning studio in recommended surfaces', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        recommended_surfaces: [
          { surface: 'planning-studio', label: 'Review Planning Studio', reason: 'Planning is complete', priority: 1, params: {} },
          { surface: 'writing-studio', label: 'Open Writing Studio', reason: 'Continue working on chapter prose and read-only reference context', priority: 2, params: {} },
        ],
      }));

      renderWithProviders(
        <ResultsStep runId="RUN-PLAN" runDetail={defaultRunDetail() as never} />,
      );

      expect(await screen.findByTestId('recommended-surfaces')).toBeInTheDocument();
      const planningLink = await screen.findByTestId('handoff-surface-planning-studio');
      expect(planningLink).toHaveAttribute('href', '/planning?project_id=PROJ-HANDOFF');
    });
  });

  describe('Scenario 3: Result with editorial issues requiring review', () => {
    it('shows editorial checkpoint and handoff guidance for issues', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        has_editorial_issues: true,
        qa_passed: false,
        is_export_ready: false,
        export_ready: false,
        recommended_surfaces: [
          { surface: 'writing-studio', label: 'Review Editorial Issues', reason: 'Editorial review found issues', priority: 1, params: { tab: 'editorial' } },
        ],
      }));

      renderWithProviders(
        <ResultsStep
          runId="RUN-EDITORIAL"
          runDetail={{
            ...defaultRunDetail({ qa_passed: false }),
            issues: [{ id: 'ISS-001', severity: 'error', description: 'Plot hole found', recommendation: 'Fix plot hole', location: 'Chapter 3' }],
          } as never}
        />,
      );

      // Editorial checkpoint should show attention state
      expect(await screen.findByTestId('editorial-checkpoint')).toBeInTheDocument();
      expect(screen.getByText(/Plot hole found/)).toBeInTheDocument();
      // Actionable editorial entry point
      expect(screen.getByTestId('editorial-open-studio')).toHaveAttribute(
        'href',
        '/workstation?project_id=PROJ-HANDOFF&focus=editorial',
      );
      // Handoff should show editorial alert (async - waits for handoff state to load)
      expect(await screen.findByTestId('handoff-summary')).toBeInTheDocument();
      expect(screen.getByTestId('handoff-surface-writing-studio')).toHaveAttribute(
        'href',
        '/workstation?project_id=PROJ-HANDOFF&focus=editorial',
      );
    });
  });

  describe('Scenario 3b: stale writing-studio planning tab params are stripped', () => {
    it('routes writing-studio recommendations without tab=planning leakage', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        recommended_surfaces: [
          { surface: 'writing-studio', label: 'Continue drafting', reason: 'Resume writing', priority: 1, params: { tab: 'planning' } },
        ],
      }));

      renderWithProviders(
        <ResultsStep runId="RUN-STUDIO-CLEAN" runDetail={defaultRunDetail() as never} />,
      );

      const studioLink = await screen.findByTestId('handoff-surface-writing-studio');
      expect(studioLink).toHaveAttribute('href', '/workstation?project_id=PROJ-HANDOFF');
    });
  });

  describe('Scenario 4: Revision-required posture', () => {
    it('shows revision plan indication in handoff state', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        revision_applied: true,
        recommended_surfaces: [
          { surface: 'writing-studio', label: 'Review Revision Plan', reason: 'A revision plan is ready', priority: 1, params: {} },
        ],
      }));

      renderWithProviders(
        <ResultsStep
          runId="RUN-REVISION"
          runDetail={defaultRunDetail({ revision_applied: true }) as never}
        />,
      );

      expect(await screen.findByTestId('editorial-checkpoint')).toBeInTheDocument();
      expect(screen.getByText(/Revision Plan Ready/)).toBeInTheDocument();
    });
  });

  describe('Scenario 5: Export not ready due to governance blockers', () => {
    it('shows export blocked state with governance reasons', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        export_ready: false,
        is_export_ready: false,
        export_blockers: ['Unresolved governance impact on SPEC-001'],
        blockers: [{ type: 'export', message: 'Unresolved governance impact on SPEC-001' }],
      }));
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
        ready: false,
        blocking_reasons: ['Unresolved governance impact on SPEC-001'],
      } as never);

      renderWithProviders(
        <ResultsStep runId="RUN-BLOCKED" runDetail={defaultRunDetail() as never} />,
      );

      // Export readiness section should show blocked state
      expect(await screen.findByTestId('export-readiness')).toBeInTheDocument();
      expect(screen.getByText(/Open release readiness in Writing Studio/)).toBeInTheDocument();
    });
  });

  describe('Scenario 6: Export ready with governance clearance', () => {
    it('shows export ready state when all checks pass', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        recommended_surfaces: [
          {
            surface: 'export',
            label: 'Export Project',
            reason: 'Project is ready for export',
            priority: 1,
            params: { focus: 'export', inspector: 'export' },
          },
        ],
      }));

      renderWithProviders(
        <ResultsStep runId="RUN-READY" runDetail={defaultRunDetail() as never} />,
      );

      expect(await screen.findByTestId('export-readiness')).toBeInTheDocument();
      const readyMatches = await screen.findAllByText(/Project is ready for export/);
      expect(readyMatches.length).toBeGreaterThanOrEqual(1);
      expect(await screen.findByTestId('handoff-surface-export')).toHaveAttribute(
        'href',
        '/export?project_id=PROJ-HANDOFF&focus=export&inspector=export',
      );
    });
  });

  describe('Scenario 7: Multi-project isolation', () => {
    it('handoff links contain correct project_id for the active project', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        project_id: 'PROJ-AAA',
      }));

      renderWithProviders(
        <ResultsStep
          runId="RUN-AAA"
          runDetail={{
            ...defaultRunDetail(),
            checkpoint: { ...defaultRunDetail().checkpoint, project_id: 'PROJ-AAA' },
          } as never}
        />,
      );

      const studioBtn = await screen.findByTestId('open-writing-studio');
      expect(studioBtn).toHaveAttribute('href', '/workstation?project_id=PROJ-AAA');
    });
  });

  describe('Scenario 8: Governance next actions visible', () => {
    it('displays governance actions when they exist', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        governance_next_actions: ['Reconcile 2 stale document(s)', 'Resolve 1 blocking impact(s) before export'],
      }));

      renderWithProviders(
        <ResultsStep runId="RUN-GOV" runDetail={defaultRunDetail() as never} />,
      );

      expect(await screen.findByTestId('governance-actions')).toBeInTheDocument();
      expect(screen.getByText(/Reconcile 2 stale document/)).toBeInTheDocument();
      expect(screen.getByText(/Resolve 1 blocking impact/)).toBeInTheDocument();
    });
  });

  describe('Scenario 9: Fallback when handoff state unavailable', () => {
    it('renders static handoff options when API returns no surfaces', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        recommended_surfaces: [],
      }));

      renderWithProviders(
        <ResultsStep runId="RUN-FALLBACK" runDetail={defaultRunDetail() as never} />,
      );

      // Fallback options should be present — multiple elements with the same text may exist
      const writingLinks = await screen.findAllByText(/Continue in Writing Studio/);
      expect(writingLinks.length).toBeGreaterThanOrEqual(1);
      // Multiple Planning Studio elements exist (card + fallback link) — just verify at least one
      const planningLinks = screen.getAllByText(/Open Planning Studio/);
      expect(planningLinks.length).toBeGreaterThanOrEqual(1);
    });
  });

  describe('Scenario 10: New project link always present', () => {
    it('always shows begin a new project link regardless of state', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState());

      renderWithProviders(
        <ResultsStep runId="RUN-NEWPROJECT" runDetail={defaultRunDetail() as never} />,
      );

      expect(await screen.findByTestId('handoff-new-project')).toBeInTheDocument();
      expect(screen.getByRole('link', { name: /Begin a new project/i })).toBeInTheDocument();
    });
  });

  describe('Scenario 11: Failed workflow shows recommended next steps', () => {
    it('shows "Recommended Next Steps" heading for failed workflows', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState({
        workflow_status: 'failed',
        recommended_surfaces: [
          { surface: 'writing-studio', label: 'Review Partial Results', reason: 'Review what was completed', priority: 1, params: {} },
        ],
      }));

      renderWithProviders(
        <ResultsStep
          runId="RUN-FAILED"
          runDetail={{
            ...defaultRunDetail({ status: 'failed' }),
          } as never}
        />,
      );

      expect(await screen.findByTestId('recommended-surfaces')).toBeInTheDocument();
    });
  });

  describe('Scenario 12: Progress & Quality action available', () => {
    it('shows Progress & Quality link in the action bar', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoffState());

      renderWithProviders(
        <ResultsStep runId="RUN-PQ" runDetail={defaultRunDetail() as never} />,
      );

      expect(await screen.findByTestId('open-progress-quality')).toBeInTheDocument();
      expect(screen.getByTestId('open-progress-quality')).toHaveAttribute('href', '/analytics?project_id=PROJ-HANDOFF');
    });
  });
});
