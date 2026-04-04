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
    vi.resetAllMocks();
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        artifact_type: 'novel_spec',
        draft_text: 'The archive doors sealed behind Mara.',
        revision_id: 'rev-2',
        revision_history: ['rev-1', 'rev-2'],
        lock_status: 'locked',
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
    await waitFor(() => expect(screen.getByText(/Scorecard/)).toBeInTheDocument());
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

  it('allows editorial assessment when artifact_type is present and manuscript_html provides text', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-html-text', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        artifact_type: 'novel_spec',
        manuscript_html: '<p>Rendered manuscript body.</p>',
        revision_id: 'rev-2',
        lock_status: 'locked',
      },
    } as never);
    vi.mocked(runEvaluation).mockResolvedValue({
      scorecard: {
        scorecard_id: 'sc-html',
        target_artifact_id: 'artifact-html-text',
        target_artifact_type: 'novel_spec',
        overall_score: 0.86,
        passed: true,
        entries: [],
        findings: [],
        recommendations: [],
        evaluated_at: '2026-01-01T00:00:00Z',
        evaluator_ids: [],
      },
    } as never);

    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-html-text');
    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-html-text' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('tab', { name: 'Readiness' }));
    await userEvent.click(screen.getByRole('button', { name: '📊 Run Editorial Assessment' }));

    await waitFor(() => expect(runEvaluation).toHaveBeenCalled());
    expect(runEvaluation).toHaveBeenCalledWith(
      expect.objectContaining({
        artifact_id: 'artifact-html-text',
        artifact_type: 'novel_spec',
        text: '<p>Rendered manuscript body.</p>',
      }),
    );
  });

  it('allows editorial assessment when artifact_type is present and text provides content', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-text-field', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        artifact_type: 'novel_spec',
        text: 'Fallback plain-text content is present.',
        revision_id: 'rev-2',
        lock_status: 'locked',
      },
    } as never);
    vi.mocked(runEvaluation).mockResolvedValue({
      scorecard: {
        scorecard_id: 'sc-text',
        target_artifact_id: 'artifact-text-field',
        target_artifact_type: 'novel_spec',
        overall_score: 0.8,
        passed: true,
        entries: [],
        findings: [],
        recommendations: [],
        evaluated_at: '2026-01-01T00:00:00Z',
        evaluator_ids: [],
      },
    } as never);

    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-text-field');
    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-text-field' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('tab', { name: 'Readiness' }));
    await userEvent.click(screen.getByRole('button', { name: '📊 Run Editorial Assessment' }));

    await waitFor(() => expect(runEvaluation).toHaveBeenCalled());
    expect(runEvaluation).toHaveBeenCalledWith(
      expect.objectContaining({
        artifact_id: 'artifact-text-field',
        artifact_type: 'novel_spec',
        text: 'Fallback plain-text content is present.',
      }),
    );
  });

  it('blocks editorial assessment when artifact_type is missing', async () => {
    vi.mocked(getArtifactDetail).mockImplementation(async (artifactId: string) => {
      if (artifactId === 'artifact-missing-type') {
        return {
          artifact: {
            metadata: { id: 'artifact-missing-type', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
            draft_text: 'Valid text but no artifact_type should fail closed.',
            revision_id: 'rev-2',
            lock_status: 'locked',
          },
        } as never;
      }
      return {
        artifact: {
          metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
          artifact_type: 'novel_spec',
          draft_text: 'The archive doors sealed behind Mara.',
          revision_id: 'rev-2',
          revision_history: ['rev-1', 'rev-2'],
          lock_status: 'locked',
        },
      } as never;
    });

    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-missing-type');
    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-missing-type' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('tab', { name: 'Readiness' }));
    await userEvent.click(screen.getByRole('button', { name: '📊 Run Editorial Assessment' }));

    await waitFor(() => {
      expect(runEvaluation).not.toHaveBeenCalled();
    });
    expect(screen.queryByText(/Scorecard/)).not.toBeInTheDocument();
  });

  it('blocks editorial assessment when text field exists but is non-string', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue({
      artifact: {
        metadata: { id: 'artifact-object-text', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
        artifact_type: 'novel_spec',
        text: { body: 'unexpected object payload' },
        revision_id: 'rev-2',
        lock_status: 'locked',
      },
    } as never);

    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-object-text');
    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-object-text' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('tab', { name: 'Readiness' }));
    await userEvent.click(screen.getByRole('button', { name: '📊 Run Editorial Assessment' }));

    await waitFor(() => {
      expect(runEvaluation).not.toHaveBeenCalled();
    });
    expect(screen.queryByText(/Scorecard/)).not.toBeInTheDocument();
  });

  it('blocks editorial assessment when text is missing or empty', async () => {
    vi.mocked(getArtifactDetail).mockImplementation(async (artifactId: string) => {
      if (artifactId === 'artifact-empty-text') {
        return {
          artifact: {
            metadata: { id: 'artifact-empty-text', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
            artifact_type: 'novel_spec',
            draft_text: '   ',
            revision_id: 'rev-2',
            lock_status: 'locked',
          },
        } as never;
      }
      return {
        artifact: {
          metadata: { id: 'artifact-a', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-02' },
          artifact_type: 'novel_spec',
          draft_text: 'The archive doors sealed behind Mara.',
          revision_id: 'rev-2',
          revision_history: ['rev-1', 'rev-2'],
          lock_status: 'locked',
        },
      } as never;
    });

    renderWithRoute(<ArtifactDetailPage />, '/artifacts/:artifactId', '/artifacts/artifact-empty-text');
    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-empty-text' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('tab', { name: 'Readiness' }));
    await userEvent.click(screen.getByRole('button', { name: '📊 Run Editorial Assessment' }));

    await waitFor(() => {
      expect(runEvaluation).not.toHaveBeenCalled();
    });
    expect(screen.queryByText(/Scorecard/)).not.toBeInTheDocument();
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
    renderWithProviders(
      <Routes>
        <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
        <Route path="/editor/:artifactId" element={<LocationEcho />} />
      </Routes>,
      ['/artifacts/artifact-a'],
      { project: DEFAULT_TEST_PROJECT },
    );

    await waitFor(() => expect(screen.getByRole('heading', { name: 'artifact-a' })).toBeInTheDocument());

    expect(screen.getByRole('link', { name: 'Documents' })).toHaveAttribute('href', '/artifacts');

    await user.click(screen.getByRole('button', { name: /edit/i }));

    await waitFor(() =>
      expect(screen.getByTestId('location-echo')).toHaveTextContent('/editor/artifact-a'),
    );
    expect(screen.getByTestId('location-echo')).not.toHaveTextContent('project_id=');
  });
});
