import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithRoute } from './utils';
import { PlanningWorkspacePage } from '../pages/PlanningWorkspacePage';
import { reorderChapterIds } from '../utils/planning';

vi.mock('../api/client', () => ({
  getPlanningBoard: vi.fn(),
  reorderPlanningBoard: vi.fn(),
}));

import { getPlanningBoard, reorderPlanningBoard } from '../api/client';

const mockGetPlanningBoard = vi.mocked(getPlanningBoard);
const mockReorderPlanningBoard = vi.mocked(reorderPlanningBoard);

const board = {
  run_id: 'GPRUN-1',
  project_id: 'PROJ-001',
  spec_id: 'SPEC-1',
  artifact_id: 'PLAN-1',
  variant_key: 'default',
  branch_label: 'Default',
  selected_chapter_id: 'CH-001',
  chapter_order: ['CH-001', 'CH-002', 'CH-003'],
  chapters: [
    { chapter_id: 'CH-001', chapter_number: 1, title: 'First', summary: 'One', pov_character: 'A', word_count_target: 1000, key_events: ['a'], emotional_arc: 'rise' },
    { chapter_id: 'CH-002', chapter_number: 2, title: 'Second', summary: 'Two', pov_character: 'B', word_count_target: 1000, key_events: ['b'], emotional_arc: 'fall' },
    { chapter_id: 'CH-003', chapter_number: 3, title: 'Third', summary: 'Three', pov_character: 'C', word_count_target: 1000, key_events: ['c'], emotional_arc: 'resolve' },
  ],
};

describe('Planning workspace', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    mockGetPlanningBoard.mockResolvedValue(board as never);
    mockReorderPlanningBoard.mockResolvedValue({ ...board, selected_chapter_id: 'CH-002' } as never);
  });

  it('keeps binder/outliner coherent over one canonical board state', async () => {
    const user = userEvent.setup();
    renderWithRoute(<PlanningWorkspacePage />, '/runs/:runId/planning', '/runs/GPRUN-1/planning');

    expect(await screen.findByText('Planning Board')).toBeInTheDocument();

    await user.click(screen.getByRole('tab', { name: /binder:/i }));
    expect(screen.getByRole('button', { name: /^Chapter 1/i })).toBeInTheDocument();

    await user.click(screen.getByRole('tab', { name: /outliner:/i }));
    expect(screen.getByText(/Chapter 1: First/)).toBeInTheDocument();
    expect(screen.queryByRole('link', { name: 'Open chapter work' })).not.toBeInTheDocument();
  });

  it('calls reorder endpoint when selecting from binder', async () => {
    const user = userEvent.setup();
    renderWithRoute(<PlanningWorkspacePage />, '/runs/:runId/planning', '/runs/GPRUN-1/planning');
    await screen.findByText('Planning Board');
    await user.click(screen.getByRole('tab', { name: /binder:/i }));
    await user.click(screen.getByRole('button', { name: /Chapter 2/i }));

    expect(mockReorderPlanningBoard).toHaveBeenCalledWith('GPRUN-1', ['CH-001', 'CH-002', 'CH-003'], 'CH-002', 'PLAN-1');
  });

  it('does not render cross-surface add chapter navigation in header actions', async () => {
    renderWithRoute(<PlanningWorkspacePage />, '/runs/:runId/planning', '/runs/GPRUN-1/planning');
    await screen.findByText('Planning Board');
    expect(screen.queryByRole('link', { name: 'Add Chapter' })).not.toBeInTheDocument();
  });

  it('reorderChapterIds models drag-reorder semantics', () => {
    const reordered = reorderChapterIds(['CH-001', 'CH-002', 'CH-003'], 'CH-003', 'CH-001');
    expect(reordered).toEqual(['CH-003', 'CH-001', 'CH-002']);
  });
});
