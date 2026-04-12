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

describe('results step', () => {
  beforeEach(() => {
    vi.mocked(getExportCenter).mockResolvedValue({
      exports: [
        {
          name: 'novel.epub',
          path: '06_EXPORTS/proj-777/novel.epub',
          size: 51200,
          format: 'epub',
          download_url: '/api/export-center/download?path=06_EXPORTS%2Fproj-777%2Fnovel.epub',
        },
      ],
    } as never);
    vi.mocked(getProjectHandoffState).mockResolvedValue({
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
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
      ready: true,
      blocking_reasons: [],
    } as never);
  });

  it('links spec artifacts into the review-and-lock workflow', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-001"
        runDetail={{
          checkpoint: {
            status: 'completed',
            project_id: 'PROJ-777',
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
        }}
      />,
    );

    const reviewLinks = await screen.findAllByRole('link', { name: /Review Blueprint/i });
    expect(reviewLinks).toHaveLength(1);
    expect(reviewLinks[0]).toHaveAttribute(
      'href',
      '/editor/SPEC-000001?project_id=PROJ-777&workflow=spec-review',
    );
    expect(await screen.findByText(/A conspiracy hardens into open revolt/)).toBeInTheDocument();
    expect(screen.getByText('5,000')).toBeInTheDocument();
    const downloadBtn = screen.getByTestId('export-download-novel.epub');
    expect(downloadBtn).toHaveAttribute(
      'href',
      '/api/export-center/download?path=06_EXPORTS%2Fproj-777%2Fnovel.epub',
    );
    expect(downloadBtn).toHaveAttribute('download', 'novel.epub');
    const planningBoardLinks = screen.getAllByRole('link', { name: /Open Planning Board/i });
    // All "Open Planning Board" links must route to the canonical /planning surface
    planningBoardLinks.forEach((link) => {
      expect(link).toHaveAttribute('href', '/planning?project_id=PROJ-777');
    });
  });

  it('recognizes MANU-* artifacts as draft output', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-002"
        runDetail={{
          checkpoint: { status: 'completed', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['MANU-000001', 'SPEC-000001'],
        }}
      />,
    );

    // MANU-000001 should appear as a draft artifact link, not in "No draft artifacts found"
    expect(await screen.findByText('MANU-000001')).toBeInTheDocument();
    expect(screen.queryByText('No draft artifacts found')).not.toBeInTheDocument();
  });

  it('shows manuscript presence from export files when no artifact IDs match', async () => {
    vi.mocked(getExportCenter).mockResolvedValue({
      exports: [
        { name: 'manuscript.md', path: '06_EXPORTS/RUN-003/manuscript.md', size: 20000, format: 'md' },
      ],
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-003"
        runDetail={{
          checkpoint: { status: 'completed', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['SPEC-000001'],
        }}
      />,
    );

    // Should show export-backed manuscript notice, not "No draft artifacts found"
    expect(await screen.findByText(/Manuscript available in the Export Package below/)).toBeInTheDocument();
    expect(screen.queryByText('No draft artifacts found')).not.toBeInTheDocument();
  });

  it('surfaces editorial status from qa_passed=false', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-004"
        runDetail={{
          checkpoint: { status: 'completed', qa_passed: false },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    expect(await screen.findByTestId('editorial-checkpoint')).toBeInTheDocument();
    expect(screen.getByText(/Editorial Review Failed/)).toBeInTheDocument();
  });

  it('surfaces editorial status from qa_passed=true', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-005"
        runDetail={{
          checkpoint: { status: 'completed', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    expect(await screen.findByTestId('editorial-checkpoint')).toBeInTheDocument();
    expect(screen.getByText(/Editorial Review Passed/)).toBeInTheDocument();
  });

  it('shows governed handoff actions regardless of manuscript artifact shape', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-006"
        runDetail={{
          checkpoint: { status: 'completed', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['MANU-000001', 'SPEC-000001'],
        }}
      />,
    );

    expect(await screen.findByTestId('project-handoff')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Begin a new project/i })).toBeInTheDocument();
    expect(screen.getByTestId('open-writing-studio')).toHaveAttribute('href', '/workstation');
  });

  // WS-4B — Export grouping into Primary Deliverables / Supporting Files
  it('separates exports into Primary Deliverables and Supporting Files sections', async () => {
    vi.mocked(getExportCenter).mockResolvedValue({
      exports: [
        { name: 'manuscript.epub', path: '06_EXPORTS/RUN-008/manuscript.epub', size: 51200, format: 'epub', download_url: '/api/export-center/download?path=06_EXPORTS%2FRUN-008%2Fmanuscript.epub' },
        { name: 'analytics.json', path: '06_EXPORTS/RUN-008/analytics.json', size: 2048, format: 'json', download_url: '/api/export-center/download?path=06_EXPORTS%2FRUN-008%2Fanalytics.json' },
      ],
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-008"
        runDetail={{
          checkpoint: { status: 'completed', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    // Both section headings should be visible
    expect(await screen.findByText('Primary Deliverables')).toBeInTheDocument();
    expect(screen.getByText('Supporting Files')).toBeInTheDocument();
  });

  it('does not show Primary Deliverables or Supporting Files headings when only non-primary files exist', async () => {
    vi.mocked(getExportCenter).mockResolvedValue({
      exports: [
        { name: 'analytics.json', path: '06_EXPORTS/RUN-009/analytics.json', size: 2048, format: 'json', download_url: '/api/export-center/download?path=06_EXPORTS%2FRUN-009%2Fanalytics.json' },
      ],
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-009"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    // No primary deliverables → only Supporting Files heading
    expect(await screen.findByText('Supporting Files')).toBeInTheDocument();
    expect(screen.queryByText('Primary Deliverables')).not.toBeInTheDocument();
  });

  it('does not surface exports from a different project when the current run has no matching files', async () => {
    vi.mocked(getExportCenter).mockResolvedValue({
      exports: [
        {
          name: 'other-project.epub',
          path: '06_EXPORTS/proj-other/other-project.epub',
          size: 1024,
          format: 'epub',
        },
      ],
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-010"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    expect(await screen.findByText('No export files available yet')).toBeInTheDocument();
    expect(screen.queryByText('other-project.epub')).not.toBeInTheDocument();
  });

  // Prioritized action checklist scenarios
  it('shows editorial issue action first when hasEditorialIssues is true', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'PROJ-777',
      title: '',
      status: 'active',
      workflow_mode: null,
      run_id: null,
      spec_id: null,
      workflow_status: 'completed',
      spec_locked: true,
      qa_passed: false,
      revision_applied: false,
      planning_ready: false,
      has_editorial_issues: true,
      export_ready: false,
      export_blockers: [],
      draft_ready: true,
      draft_blockers: [],
      governance_next_actions: [],
      recommended_surfaces: [],
      blockers: [],
      is_workflow_complete: true,
      is_export_ready: false,
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-011"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: false },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [{ id: 'i1', severity: 'error', description: 'Issue found' }],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    // The editorial resolution action should be present
    expect(await screen.findByText(/Resolve editorial findings in Writing Studio/i)).toBeInTheDocument();
    // Export blocker action should also be present
    expect(screen.getByText(/Clear export blockers and governance prerequisites/i)).toBeInTheDocument();
    // The editorial action should appear before the export action in the list
    const checklist = (await screen.findByText(/Prioritized action checklist/i))
      .closest('div')?.textContent ?? '';
    const editorialIdx = checklist.indexOf('Resolve editorial findings');
    const exportIdx = checklist.indexOf('Clear export blockers');
    expect(editorialIdx).toBeGreaterThanOrEqual(0);
    expect(editorialIdx).toBeLessThan(exportIdx);
  });

  it('shows spec-lock action when spec is not locked', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'PROJ-777',
      title: '',
      status: 'active',
      workflow_mode: null,
      run_id: null,
      spec_id: null,
      workflow_status: 'completed',
      spec_locked: false,
      qa_passed: true,
      revision_applied: false,
      planning_ready: false,
      has_editorial_issues: false,
      export_ready: false,
      export_blockers: [],
      draft_ready: false,
      draft_blockers: [],
      governance_next_actions: [],
      recommended_surfaces: [],
      blockers: [],
      is_workflow_complete: false,
      is_export_ready: false,
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-012"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['SPEC-000001'],
        }}
      />,
    );

    expect(await screen.findByText(/Complete blueprint readiness and lock/i)).toBeInTheDocument();
  });

  it('shows export-ready action when no blockers exist', async () => {
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
      ready: true,
      blocking_reasons: [],
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-013"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true, spec_locked: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    expect(await screen.findByText(/Proceed to final export package/i)).toBeInTheDocument();
  });
});
