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

  it('routes Blueprint edits to the Blueprint surface from results', async () => {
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

    const reviewLinks = await screen.findAllByRole('link', { name: /Edit in Blueprint/i });
    expect(reviewLinks).toHaveLength(1);
    expect(reviewLinks[0]).toHaveAttribute('href', '/blueprint?project_id=PROJ-777');
    expect(screen.getByRole('link', { name: 'Novel Blueprint' })).toHaveAttribute('href', '/blueprint?project_id=PROJ-777');
    expect(await screen.findByText(/A conspiracy hardens into open revolt/)).toBeInTheDocument();
    expect(screen.getByText('5,000')).toBeInTheDocument();
    const downloadBtn = screen.getByTestId('export-download-novel.epub');
    expect(downloadBtn).toHaveAttribute(
      'href',
      '/api/export-center/download?path=06_EXPORTS%2Fproj-777%2Fnovel.epub',
    );
    expect(downloadBtn).toHaveAttribute('download', 'novel.epub');
    const planningLinks = screen.getAllByRole('link', { name: /Open Planning Studio/i });
    // All "Open Planning Studio" links must route to the canonical /planning surface
    planningLinks.forEach((link) => {
      expect(link).toHaveAttribute('href', '/planning?project_id=PROJ-777');
    });
  });

  it('recognizes MANU-* artifacts as draft output with writer-facing labels', async () => {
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

    expect(await screen.findByRole('link', { name: 'Chapter draft 1' })).toHaveAttribute('href', '/workstation');
    expect(screen.queryByText('MANU-000001')).not.toBeInTheDocument();
  });

  it('routes results to owning surfaces and removes Document Library as a default CTA', async () => {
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
      revision_applied: true,
      planning_ready: true,
      has_editorial_issues: true,
      export_ready: false,
      export_blockers: ['Editorial issues require review before export'],
      draft_ready: true,
      draft_blockers: [],
      governance_next_actions: [],
      recommended_surfaces: [],
      blockers: [{ type: 'export', message: 'Editorial issues require review before export' }],
      is_workflow_complete: true,
      is_export_ready: false,
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-OWNERSHIP"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: false, spec_locked: true, revision_applied: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [{ id: 'ISSUE-1', severity: 'error', description: 'Tighten the midpoint turn.' }],
          continuity: [],
          artifacts: ['CONCEPT-000001', 'SPEC-000001', 'PLAN-000001', 'MANU-000001', 'QA-000001', 'REV-000001', 'MISC-000001'],
        }}
      />,
    );

    expect(await screen.findByRole('link', { name: /Selected story concept/i })).toHaveAttribute(
      'href',
      '/runs/RUN-OWNERSHIP?project_id=PROJ-777',
    );
    expect(screen.getByRole('link', { name: 'Novel Blueprint' })).toHaveAttribute('href', '/blueprint?project_id=PROJ-777');
    expect(screen.getByRole('link', { name: 'Planning Studio document 1' })).toHaveAttribute('href', '/planning?project_id=PROJ-777');
    expect(screen.getByRole('link', { name: 'Chapter draft 1' })).toHaveAttribute('href', '/workstation?project_id=PROJ-777');
    expect(screen.getByRole('link', { name: /Editorial assessment 1/i })).toHaveAttribute(
      'href',
      '/workstation?project_id=PROJ-777&focus=editorial',
    );
    expect(screen.getByRole('link', { name: 'Revision Plan' })).toHaveAttribute(
      'href',
      '/workstation?project_id=PROJ-777&focus=revision',
    );
    expect(screen.getByTestId('open-writing-studio')).toHaveAttribute('href', '/workstation?project_id=PROJ-777');
    expect(screen.getByTestId('open-blueprint')).toHaveAttribute('href', '/blueprint?project_id=PROJ-777');
    expect(screen.getByTestId('open-planning-studio')).toHaveAttribute('href', '/planning?project_id=PROJ-777');
    expect(screen.getByTestId('open-release-readiness')).toHaveAttribute(
      'href',
      '/workstation?project_id=PROJ-777&focus=export&inspector=export',
    );
    expect(screen.queryByRole('link', { name: /View in Document Library/i })).not.toBeInTheDocument();
    expect(screen.queryByText('CONCEPT-000001')).not.toBeInTheDocument();
    expect(screen.queryByText('SPEC-000001')).not.toBeInTheDocument();
    expect(screen.queryByText('PLAN-000001')).not.toBeInTheDocument();
    expect(screen.queryByText('MANU-000001')).not.toBeInTheDocument();
    expect(screen.queryByText('QA-000001')).not.toBeInTheDocument();
    expect(screen.queryByText('REV-000001')).not.toBeInTheDocument();
    expect(screen.queryByText('MISC-000001')).not.toBeInTheDocument();

    const allLinks = screen.getAllByRole('link');
    expect(allLinks.some((link) => (link.getAttribute('href') || '').includes('/artifacts/'))).toBe(false);
    expect(screen.getByText('Project document 1').closest('a')).toBeNull();
  });

  it('does not show ready celebration when workflow completed but export is not ready', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'PROJ-777',
      title: '',
      status: 'active',
      workflow_mode: null,
      run_id: null,
      spec_id: null,
      workflow_status: 'completed',
      spec_locked: false,
      qa_passed: false,
      revision_applied: false,
      planning_ready: false,
      has_editorial_issues: true,
      export_ready: false,
      export_blockers: ['Blueprint must be locked'],
      draft_ready: true,
      draft_blockers: [],
      governance_next_actions: [],
      recommended_surfaces: [],
      blockers: [{ type: 'export', message: 'Blueprint must be locked' }],
      is_workflow_complete: true,
      is_export_ready: false,
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-NEEDS-ATTN"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: false, spec_locked: false },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [{ id: 'i1', severity: 'error', description: 'Editorial issue' }],
          continuity: [],
          artifacts: ['SPEC-000001'],
        }}
      />,
    );

    expect(await screen.findByText(/Guided pass complete — review before export/i)).toBeInTheDocument();
    expect(screen.queryByText(/Your guided draft is ready/i)).not.toBeInTheDocument();
  });

  it('shows ready celebration only when export-ready', async () => {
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

    renderWithProviders(
      <ResultsStep
        runId="RUN-READY"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true, spec_locked: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['SPEC-000001'],
        }}
      />,
    );

    expect(await screen.findByText(/Your guided draft is ready/i)).toBeInTheDocument();
    expect(screen.getAllByText(/continue in the writer surfaces or export when you/i).length).toBeGreaterThan(0);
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

  it('does not infer Editorial Review passed when qa_passed is missing', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'PROJ-777',
      title: '',
      status: 'active',
      workflow_mode: null,
      run_id: null,
      spec_id: null,
      workflow_status: 'completed',
      spec_locked: true,
      qa_passed: null,
      revision_applied: false,
      planning_ready: true,
      has_editorial_issues: false,
      export_ready: false,
      export_blockers: ['Editorial status unavailable'],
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
        runId="RUN-QA-UNKNOWN"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', spec_locked: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    expect(await screen.findByText(/Editorial Review Pending/i)).toBeInTheDocument();
    expect(screen.queryByText(/Editorial Review Passed/i)).not.toBeInTheDocument();
  });

  it('does not become export-ready solely from workflow completion when qa_passed is missing', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue({
      project_id: 'PROJ-777',
      title: '',
      status: 'active',
      workflow_mode: null,
      run_id: null,
      spec_id: null,
      workflow_status: 'completed',
      spec_locked: true,
      qa_passed: null,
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

    renderWithProviders(
      <ResultsStep
        runId="RUN-QA-UNKNOWN-2"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', spec_locked: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: [],
        }}
      />,
    );

    expect(await screen.findByText(/Guided pass complete — review before export/i)).toBeInTheDocument();
    expect(screen.queryByText(/Your guided draft is ready/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Project is ready for export/i)).not.toBeInTheDocument();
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

  // Recommended next-step scenarios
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
    expect(screen.getByText(/Clear export blockers before downloading the final package/i)).toBeInTheDocument();
    // The editorial action should appear before the export action in the list
    const checklist = (await screen.findByText(/Recommended next steps/i))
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

    expect(await screen.findByText(/Lock your Blueprint before final export decisions/i)).toBeInTheDocument();
  });

  it('describes unlocked Blueprint without claiming it is locked', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-UNLOCKED-BP"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true, spec_locked: false },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['SPEC-000001'],
        }}
      />,
    );

    expect(await screen.findByText(/Your current blueprint draft for cast, plot, world, and structure\./i)).toBeInTheDocument();
    expect(screen.queryByText(/The locked blueprint for cast, plot, world, and structure\./i)).not.toBeInTheDocument();
  });

  it('describes locked Blueprint as locked', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-LOCKED-BP"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true, spec_locked: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['SPEC-000001'],
        }}
      />,
    );

    expect(await screen.findByText(/The locked blueprint for cast, plot, world, and structure\./i)).toBeInTheDocument();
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

  it('uses canonical Planning Studio taxonomy in results copy', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-014"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['plan-001'],
        }}
      />,
    );

    expect(await screen.findByText(/Chapter Packets, Scene Cards, Sequence Notes, and Planning Notes/i)).toBeInTheDocument();
  });

  it('shows export-ready success message only once', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-015"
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

    expect(await screen.findByText(/Proceed to final export package and archive project outputs/i)).toBeInTheDocument();
    expect(screen.getAllByText(/All checks have passed\. Download your finished project below\./i)).toHaveLength(1);
  });

  it('keeps multiple artifact labels writer-facing and distinguishable', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-LABELS"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true, spec_locked: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['CONCEPT-AAA', 'CONCEPT-BBB', 'REV-1', 'REV-2'],
        }}
      />,
    );

    expect(await screen.findByRole('link', { name: 'Concept option 1' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Concept option 2' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Revision Plan 1' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Revision Plan 2' })).toBeInTheDocument();
    expect(screen.queryByText('CONCEPT-AAA')).not.toBeInTheDocument();
    expect(screen.queryByText('REV-1')).not.toBeInTheDocument();
  });

  it('renders multiple planning artifacts with distinct writer-facing labels', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-PLANNING-LABELS"
        runDetail={{
          checkpoint: {
            status: 'completed',
            project_id: 'PROJ-777',
            qa_passed: true,
            spec_locked: true,
          },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['plan-a', 'plan-b'],
        }}
      />,
    );

    expect(await screen.findByRole('link', { name: 'Planning Studio document 1' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Planning Studio document 2' })).toBeInTheDocument();
  });

  it('ready celebration avoids misleading drafted-count stat when no chapter draft count is provable', async () => {
    vi.mocked(getExportCenter).mockResolvedValue({
      exports: [
        { name: 'manuscript.epub', path: '06_EXPORTS/RUN-READY-MANU/manuscript.epub', size: 51200, format: 'epub' },
      ],
    } as never);

    renderWithProviders(
      <ResultsStep
        runId="RUN-READY-MANU"
        runDetail={{
          checkpoint: { status: 'completed', project_id: 'PROJ-777', qa_passed: true, spec_locked: true },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['SPEC-000001'],
        }}
      />,
    );

    expect(await screen.findByText(/Your guided draft is ready/i)).toBeInTheDocument();
    expect(screen.queryByText(/^Chapter Drafts$/i)).not.toBeInTheDocument();
    expect(screen.getByText(/Manuscript Output/i)).toBeInTheDocument();
  });
});
