import { describe, it, expect, vi, beforeEach } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';

vi.mock('../api/client', () => ({
  getWorkstationGraph: vi.fn(),
  getPlanningGrid: vi.fn(),
  getArtifactDetail: vi.fn(),
  renameBinderNode: vi.fn(),
  reorderBinderNodes: vi.fn(),
  updatePlanningRow: vi.fn(),
  reorderPlanningRows: vi.fn(),
  validateArtifact: vi.fn(),
  saveArtifact: vi.fn(),
}));

vi.mock('react-arborist', () => ({
  Tree: ({ data, onSelect, onRename, onMove }: any) => (
    <div>
      <button onClick={() => onSelect([{ data: data[0] }])}>select-first</button>
      <button onClick={() => onRename({ id: data[0].id, name: 'Renamed from test' })}>rename-first</button>
      <button onClick={() => onMove({ dragIds: [data[0].id], parentId: 'project::PROJ-001', index: 0 })}>move-first</button>
    </div>
  ),
}));

vi.mock('@ag-grid-community/react', () => ({
  AgGridReact: ({ onCellValueChanged }: any) => (
    <button onClick={() => onCellValueChanged({ data: { id: 'PLAN-SPEC-000001-001' }, colDef: { field: 'status' }, newValue: 'drafting' })}>edit-cell</button>
  ),
}));

vi.mock('@monaco-editor/react', () => ({
  default: ({ value, onChange }: any) => <textarea aria-label="monaco" value={value} onChange={(e) => onChange(e.target.value)} />,
}));

import {
  getWorkstationGraph,
  getPlanningGrid,
  getArtifactDetail,
  renameBinderNode,
  reorderBinderNodes,
  updatePlanningRow,
  reorderPlanningRows,
  validateArtifact,
  saveArtifact,
} from '../api/client';

describe('workstation page', () => {
  beforeEach(() => {
    vi.mocked(getWorkstationGraph).mockResolvedValue({
      project_id: 'PROJ-001',
      root_id: 'project::PROJ-001',
      canonical_order: ['SPEC-000001'],
      revision: 1,
      nodes: [
        { id: 'artifact::SPEC-000001', parent_id: 'project::PROJ-001', title: 'Spec', kind: 'chapter', status: 'active', lock_status: 'unlocked', artifact_id: 'SPEC-000001' },
      ],
    } as never);
    vi.mocked(getPlanningGrid).mockResolvedValue({
      project_id: 'PROJ-001',
      spec_id: 'SPEC-000001',
      planning_artifact_id: 'PLAN-SPEC-000001',
      reorder_enabled: false,
      reorder_disabled_reason: 'Disable sorting/filtering to edit canonical manuscript order.',
      lock_status: 'unlocked',
      canonical_order: ['PLAN-SPEC-000001-001'],
      rows: [
        { id: 'PLAN-SPEC-000001-001', order: 0, spec_id: 'SPEC-000001', chapter_number: 1, title: 'Ch 1', structure_role: 'Hook', pov: 'Single', target_words: 1000, status: 'planned', notes: '' },
      ],
    } as never);
    vi.mocked(getArtifactDetail).mockResolvedValue({
      lock: { status: 'locked' },
      revision: { revision_id: 'SPEC-000001', history: ['SPEC-000001'] },
      artifact: { metadata: { id: 'SPEC-000001', type: 'novel_spec', status: 'active', version: 'v1', created: '', updated: '' }, lock_status: 'unlocked' },
    } as never);
    vi.mocked(renameBinderNode).mockResolvedValue({ ok: true, node_id: 'artifact::SPEC-000001', title: 'x' } as never);
    vi.mocked(reorderBinderNodes).mockResolvedValue({ ok: true } as never);
    vi.mocked(updatePlanningRow).mockResolvedValue({ ok: true } as never);
    vi.mocked(reorderPlanningRows).mockResolvedValue({ ok: true } as never);
    vi.mocked(validateArtifact).mockResolvedValue({ ok: true } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'SPEC-000001', artifact: { metadata: { id: 'SPEC-000001', type: 'novel_spec', status: 'active', version: 'v1', created: '', updated: '' } } } as never);
  });

  it('handles binder selection, rename, reorder and planning persistence actions', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');

    await waitFor(() => expect(screen.getByText('Binder')).toBeInTheDocument());

    await userEvent.click(screen.getByText('select-first'));
    await userEvent.click(screen.getByText('rename-first'));
    await userEvent.click(screen.getByText('move-first'));
    await userEvent.click(screen.getByText('edit-cell'));

    expect(renameBinderNode).toHaveBeenCalled();
    expect(reorderBinderNodes).toHaveBeenCalled();
    expect(updatePlanningRow).toHaveBeenCalled();
    expect(screen.getByText(/Disable sorting\/filtering/i)).toBeInTheDocument();
  });

  it('validates and saves raw artifact edits', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation');
    await waitFor(() => expect(screen.getByLabelText('monaco')).toBeInTheDocument());

    await userEvent.click(screen.getByLabelText(/Save as revision/i));
    fireEvent.change(screen.getByLabelText('monaco'), { target: { value: '{"metadata":{"id":"SPEC-000001","type":"novel_spec","status":"active","version":"v1","created":"","updated":""}}' } });
    await userEvent.click(screen.getByText('Save raw artifact'));

    expect(validateArtifact).toHaveBeenCalled();
    expect(saveArtifact).toHaveBeenCalled();
  });
});
