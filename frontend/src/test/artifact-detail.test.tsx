import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Route, Routes, useLocation } from 'react-router-dom';
import { ArtifactDetailPage } from '../pages/ArtifactDetailPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders, renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getArtifactDetail: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  validateArtifact: vi.fn(),
  lockArtifact: vi.fn(),
  unlockArtifact: vi.fn(),
  getArtifactHistory: vi.fn(),
  getArtifactLineage: vi.fn(),
  getArtifactDiff: vi.fn(),
  runEvaluation: vi.fn(),
  createRepairPlan: vi.fn(),
}));

import { getArtifactDetail, getArtifactEditorProfile, getArtifactHistory, getArtifactLineage, getArtifactDiff, runEvaluation, createRepairPlan } from '../api/client';

function LocationEcho() {
  const location = useLocation();
  return <div data-testid="location-echo">{location.pathname}{location.search}</div>;
}

describe('artifact detail page', () => {
  beforeEach(() => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'locked',
        artifact_type: 'novel_spec',
        text: 'Chapter text for editorial assessment.',
      },
    } as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'artifact-a',
      artifact_type: 'novel_spec',
      canonical_mode: 'structured',
      supported_modes: ['structured', 'raw'],
      guided_label: 'Blueprint Editor',
      guided_surface: 'blueprint',
      source_mode_label: 'Advanced Source',
      field_options: {
        'style_controls.palette_id': [{ id: 'STYLE-001', label: 'Suspense Clipped', summary: 'Pressure-forward style direction.' }],
        'runtime_controls.genre_bundle_id': [],
        'runtime_controls.style_preset_id': [],
      },
    } as never);
    vi.mocked(getArtifactHistory).mockResolvedValue({ artifact_id: 'artifact-a', revisions: ['rev-1', 'rev-2'] } as never);
    vi.mocked(getArtifactLineage).mockResolvedValue({ artifact_id: 'artifact-a', parent_revision: 'rev-1', children: [], revision_history: ['rev-1', 'rev-2'] } as never);
    vi.mocked(getArtifactDiff).mockResolvedValue({ diff: '+ change' } as never);
  });

  it('shows rendered and diff tabs', async () => {
    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-a');

    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument());

    await userEvent.click(screen.getByRole('tab', { name: 'Blueprint Summary' }));
    expect(screen.getByText('Story Structure')).toBeInTheDocument();

    await userEvent.click(screen.getByRole('tab', { name: 'Compare Versions' }));
    expect(screen.getByRole('option', { name: 'Select a version to compare…' })).toBeInTheDocument();
  });

  it('shows scorecard and repair plan after evaluation', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: {
        metadata: { id: 'artifact-a', type: 'manuscript', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'locked',
        artifact_type: 'manuscript',
        text: 'Chapter text for editorial assessment.',
      },
    } as never);
    vi.mocked(runEvaluation).mockResolvedValue({
      scorecard: {
        scorecard_id: 'sc-1',
        target_artifact_id: 'artifact-a',
        target_artifact_type: 'scene',
        overall_score: 0.75,
        passed: true,
        entries: [
          { category: 'style_fit', score: 0.8, passed: true, weight: 0.8, findings_count: 0, critical_count: 0, high_count: 0, evaluator_id: 'ev-style' },
        ],
        findings: [
          { finding_id: 'f-1', evaluator_id: 'ev-style', category: 'style_fit', title: 'Long sentences', description: 'Average sentence length is high', severity: 'medium', evidence: ['avg: 35 words'], location: null, recommendation: 'Shorten sentences', confidence: 0.8 },
        ],
        recommendations: ['Shorten sentences'],
        evaluated_at: '2026-01-01T00:00:00Z',
        evaluator_ids: ['ev-style'],
      },
    } as never);

    vi.mocked(createRepairPlan).mockResolvedValue({
      repair_plan: {
        plan_id: 'rp-1',
        source_scorecard_id: 'sc-1',
        target_artifact_id: 'artifact-a',
        recommendations: [
          {
            recommendation_id: 'rec-1',
            finding_id: 'f-1',
            target_artifact_id: 'artifact-a',
            issue_type: 'style_fit',
            severity: 'high',
            repair_strategy: 'patch_text',
            description: 'Fix long sentences',
            requires_regeneration: false,
            requires_manual_review: true,
            estimated_blast_radius: 'local',
            confidence: 0.7,
          },
        ],
        total_issues: 1,
        regeneration_needed: false,
        manual_review_needed: true,
        priority_order: ['rec-1'],
        created_at: '2026-01-01T00:00:00Z',
      },
    } as never);

    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-a');
    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument());

    // Switch to Readiness tab
    await userEvent.click(screen.getByRole('tab', { name: 'Readiness' }));

    // Run evaluation
    await userEvent.click(screen.getByRole('button', { name: '📊 Run Editorial Assessment' }));
    await waitFor(() => expect(screen.getByText(/Editorial Assessment —/)).toBeInTheDocument());
    expect(screen.getByText('Long sentences')).toBeInTheDocument();
    expect(screen.getByText(/Evidence:/)).toBeInTheDocument();

    // Generate revision plan button should now be visible
    const repairBtn = screen.getByRole('button', { name: '🔧 Generate Revision Plan' });
    expect(repairBtn).toBeInTheDocument();
    await userEvent.click(repairBtn);

    await waitFor(() => expect(screen.getByText(/Revision Plan —/)).toBeInTheDocument());
    expect(screen.getByText('Manual review recommended')).toBeInTheDocument();
    expect(screen.getByText('Fix long sentences')).toBeInTheDocument();
    expect(screen.getByText(/patch_text/)).toBeInTheDocument();
  });

  // WS-4C — RevisionTimeline shows "Version N: {rev}" labels in Version History tab
  it('shows Version History tab with labeled revision entries', async () => {
    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-a');

    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument());

    // Switch to the Version History tab
    await userEvent.click(screen.getByRole('tab', { name: 'Version History' }));

    // RevisionTimeline should render "Version 1: rev-1" and "Version 2: rev-2"
    expect(await screen.findByText('Version 1: rev-1')).toBeInTheDocument();
    expect(screen.getByText('Version 2: rev-2')).toBeInTheDocument();
  });

  it('keeps projectless artifact links project-agnostic', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      artifact: {
        metadata: { id: 'artifact-a', type: 'research_packet', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'locked',
      },
    } as never);
    renderWithProviders(
      <Routes>
        <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
        <Route path="/editor/:artifactId" element={<LocationEcho />} />
      </Routes>,
      ['/artifacts/artifact-a'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument());

    expect(screen.getByRole('link', { name: 'Search' })).toHaveAttribute('href', '/search');

    await user.click(screen.getByRole('button', { name: /edit/i }));

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/editor/artifact-a'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });

  it('shows compatibility inspection framing early for owned documents', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      project_title: 'Archive Siege',
      artifact: {
        metadata: { id: 'CHD-001', type: 'chapter_draft', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        chapter_id: 'CH-001',
        lock_status: 'unlocked',
      },
    } as never);

    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/CHD-001');
    await waitFor(() => expect(screen.getByText('Compatibility inspection route')).toBeInTheDocument());
    expect(screen.getByText(/Editing ownership remains in Writing Studio/i)).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: '✏️ Open Writing Studio' }).length).toBeGreaterThan(0);
  });

  it('uses search-origin return link when return_to is provided', async () => {
    renderWithRoute(
      <ArtifactDetailPage />,
      '/artifacts/:artifactId',
      '/artifacts/artifact-a?return_to=%2Fsearch%3Fproject_id%3DTEST-001%26q%3Dchapter&from=search',
    );

    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument());
    expect(screen.getByRole('link', { name: 'Back to Search Results' }))
      .toHaveAttribute('href', '/search?project_id=TEST-001&q=chapter');
  });

  it('routes projectless chapter-text artifacts to Writing Studio using chapter deep-link', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      project_id: null,
      artifact: {
        metadata: { id: 'CHD-001', type: 'chapter_draft', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        chapter_id: 'CH-001',
        packet_id: 'CHPK-001',
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'unlocked',
      },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
        <Route path="/workstation" element={<LocationEcho />} />
      </Routes>,
      ['/artifacts/CHD-001'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByRole('heading', { name: 'CHD-001' })).toBeInTheDocument());
    await user.click(screen.getAllByRole('button', { name: '✏️ Open Writing Studio' })[0]);

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/workstation?chapter_id=CH-001'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('/editor/');
  });

  it('routes projectless planning documents to Planning Studio instead of generic editor', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      project_id: null,
      artifact: {
        metadata: { id: 'CHPK-001', type: 'chapter_packet', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'unlocked',
      },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
        <Route path="/planning" element={<LocationEcho />} />
      </Routes>,
      ['/artifacts/CHPK-001'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByRole('heading', { name: 'CHPK-001' })).toBeInTheDocument());
    await user.click(screen.getAllByRole('button', { name: '✏️ Open Planning Studio' })[0]);

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/planning?artifact_id=CHPK-001'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('/editor/');
  });

  it('routes project-owned chapter packets back to Planning Studio instead of the generic editor', async () => {
    const user = userEvent.setup();
    vi.mocked(getArtifactDetail).mockResolvedValueOnce({
      project_id: 'PROJ-001',
      project_title: 'Archive Siege',
      artifact: {
        metadata: { id: 'artifact-a', type: 'chapter_packet', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'unlocked',
        artifact_type: 'chapter_packet',
      },
    } as never);

    renderWithProviders(
      <Routes>
        <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
        <Route path="/planning" element={<LocationEcho />} />
      </Routes>,
      ['/artifacts/artifact-a'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument());

    await user.click(screen.getAllByRole('button', { name: '✏️ Open Planning Studio' })[0]);

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/planning?artifact_id=artifact-a&project_id=PROJ-001'),
    );
  });
});
