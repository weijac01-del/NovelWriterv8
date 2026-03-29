import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen } from '@testing-library/react';
import { ResultsStep } from '../components/golden-path/ResultsStep';
import { renderWithProviders } from './utils';

vi.mock('../api/client', () => ({
  getExportCenter: vi.fn(),
}));

import { getExportCenter } from '../api/client';

describe('results step', () => {
  beforeEach(() => {
    vi.mocked(getExportCenter).mockResolvedValue({
      exports: [
        {
          name: 'novel.epub',
          path: '06_EXPORTS/novel.epub',
          size: 51200,
          format: 'epub',
          download_url: '/api/export-center/download?path=06_EXPORTS%2Fnovel.epub',
        },
      ],
    } as never);
  });

  it('links spec artifacts into the review-and-lock workflow', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-001"
        runDetail={{
          checkpoint: {
            status: 'completed',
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
      '/editor/SPEC-000001?workflow=spec-review',
    );
    expect(await screen.findByText(/A conspiracy hardens into open revolt/)).toBeInTheDocument();
    const downloadBtn = screen.getByTestId('export-download-novel.epub');
    expect(downloadBtn).toHaveAttribute(
      'href',
      '/api/export-center/download?path=06_EXPORTS%2Fnovel.epub',
    );
    expect(downloadBtn).toHaveAttribute('download', 'novel.epub');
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

  it('shows Editorial Review Failed when qa_passed is false', async () => {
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

    expect(await screen.findByText(/Editorial Review Failed/)).toBeInTheDocument();
    expect(screen.queryByText(/Editorial Review Passed/)).not.toBeInTheDocument();
  });

  it('shows Editorial Review Passed when qa_passed is true', async () => {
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

    expect(await screen.findByText(/Editorial Review Passed/)).toBeInTheDocument();
    expect(screen.queryByText(/Editorial Review Failed/)).not.toBeInTheDocument();
    expect(screen.queryByText(/Editorial Review Pending/)).not.toBeInTheDocument();
  });
});
