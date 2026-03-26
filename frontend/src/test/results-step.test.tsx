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
    vi.mocked(getExportCenter).mockResolvedValue({ exports: [] } as never);
  });

  it('links spec artifacts into the review-and-lock workflow', async () => {
    renderWithProviders(
      <ResultsStep
        runId="RUN-001"
        runDetail={{
          checkpoint: { status: 'completed' },
          timeline: [],
          graph: { nodes: [], edges: [] },
          issues: [],
          continuity: [],
          artifacts: ['SPEC-000001', 'CONCEPT-000001'],
        }}
      />,
    );

    const reviewLinks = await screen.findAllByRole('link', { name: /review & lock/i });
    expect(reviewLinks).toHaveLength(1);
    expect(reviewLinks[0]).toHaveAttribute(
      'href',
      '/editor/SPEC-000001?workflow=spec-review',
    );
  });
});
