/**
 * workstation-editor-contract.test.tsx
 *
 * B8 — Cross-surface editor contract parity tests for WorkstationPage.
 *
 * The same contract rules that apply to EditorPage must apply to
 * WorkstationPage's inline editor panel.  Specifically:
 *
 *   - Family decision must come from the profile, not artifact type
 *   - manuscript_html must not be hardcoded; the profile's manuscript_field is authoritative
 *   - Non-string manuscript content must block the editor, not render a blank surface
 *   - Profile errors must prevent guided editing, not fall through silently
 *   - Structured editing must require a real schema contract (json_schema + ui_schema)
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WorkstationPage } from '../pages/WorkstationPage';
import { renderWithRoute } from './utils';
import { useAppStore } from '../store/appStore';

vi.mock('../api/client', () => ({
  bootstrapChapterPackets: vi.fn(),
  approveChapterPacket: vi.fn(),
  createSpecChangeRequest: vi.fn(),
  draftChapterPacket: vi.fn(),
  exportWorkstationPackage: vi.fn(),
  getArtifactDetail: vi.fn(),
  getArtifactDiff: vi.fn(),
  getArtifactEditorProfile: vi.fn(),
  getArtifactHistory: vi.fn(),
  getArtifactLineage: vi.fn(),
  getChapterPackets: vi.fn(),
  getPlanningGrid: vi.fn(),
  getRuntimeControlDetail: vi.fn(),
  getWorkstationGraph: vi.fn(),
  getWorkflowState: vi.fn(),
  regenerateChapterPacket: vi.fn(),
  renameBinderNode: vi.fn(),
  reorderBinderNodes: vi.fn(),
  reorderPlanningRows: vi.fn(),
  rerunChapterPacketQa: vi.fn(),
  reviewChapterPacketContinuity: vi.fn(),
  reviseChapterPacket: vi.fn(),
  saveArtifact: vi.fn(),
  setProjectMode: vi.fn(),
  unlockArtifact: vi.fn(),
  updateChapterPacket: vi.fn(),
  updateCheckpointDecision: vi.fn(),
  updatePlanningRow: vi.fn(),
  updateRuntimeControl: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
}));

vi.mock('react-arborist', () => ({
  Tree: ({
    data,
    onSelect,
  }: {
    data?: Array<{ id: string; title: string; children?: Array<{ id: string; title: string; children?: unknown[] }> }>;
    onSelect: (nodes: Array<{ data: { id: string; title: string } }>) => void;
  }) => {
    type TreeNode = { id: string; title: string; children?: TreeNode[] };
    const flatten = (nodes: TreeNode[]): TreeNode[] =>
      nodes.flatMap((node) => [node, ...(node.children ? flatten(node.children) : [])]);
    const flattened = flatten((data ?? []) as TreeNode[]);
    return (
      <div>
        {flattened.map((node) => (
          <button key={node.id} onClick={() => onSelect([{ data: node }])}>
            {node.title}
          </button>
        ))}
      </div>
    );
  },
}));

vi.mock('@ag-grid-community/react', () => ({
  AgGridReact: () => <div />,
}));

vi.mock('@monaco-editor/react', () => ({
  default: ({ value, onChange }: { value: string; onChange: (value: string) => void }) => (
    <textarea aria-label="monaco" value={value} onChange={(e) => onChange(e.target.value)} />
  ),
}));

vi.mock('../components/editor/JsonFormsArtifactEditor', () => ({
  JsonFormsArtifactEditor: ({ data, onChange }: { data: Record<string, unknown>; onChange: (data: Record<string, unknown>) => void }) => (
    <div>
      <div>json-forms-editor</div>
      <button onClick={() => onChange({ ...data, _test: 'changed' })}>update-structured</button>
    </div>
  ),
}));

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: ({ content, onChange }: { content: string; onChange: (content: string) => void }) => (
    <div>
      <div data-testid="manuscript-editor-surface">{content}</div>
      <button onClick={() => onChange('<p>Edited manuscript</p>')}>update-manuscript</button>
    </div>
  ),
}));

import {
  getArtifactDetail,
  getArtifactEditorProfile,
  getWorkstationGraph,
  getWorkflowState,
  getChapterPackets,
  getPlanningGrid,
  validateArtifact,
  saveArtifact,
  validateAndLockArtifact,
  getArtifactHistory,
  getArtifactLineage,
  getArtifactDiff,
  getRuntimeControlDetail,
} from '../api/client';

// ── Minimal fixtures ──────────────────────────────────────────────────────────

const PROJECT_ID = 'CONTRACT-TEST-001';

const minimalGraph = {
  project_id: PROJECT_ID,
  project_title: 'Contract Test Project',
  run_id: 'RUN-001',
  flagship_run_id: 'RUN-001',
  root_id: `project::${PROJECT_ID}`,
  nodes: [
    {
      id: `project::${PROJECT_ID}`,
      parent_id: null,
      title: 'Contract Test Project',
      kind: 'folder',
      status: 'active',
      lock_status: 'unlocked',
      artifact_id: null,
      editor_route: null,
    },
    {
      id: 'artifact::SPEC-TEST-001',
      parent_id: `project::${PROJECT_ID}`,
      title: 'Novel Blueprint',
      kind: 'spec',
      status: 'ready',
      lock_status: 'unlocked',
      artifact_id: 'SPEC-TEST-001',
      editor_route: '/editor/SPEC-TEST-001',
      metadata: { type: 'novel_spec' },
    },
    {
      id: 'artifact::MANU-TEST-001',
      parent_id: `project::${PROJECT_ID}`,
      title: 'Manuscript',
      kind: 'document',
      status: 'ready',
      lock_status: 'unlocked',
      artifact_id: 'MANU-TEST-001',
      editor_route: '/editor/MANU-TEST-001',
      metadata: { type: 'manuscript' },
    },
    {
      id: 'artifact::STRUCT-TEST-001',
      parent_id: `project::${PROJECT_ID}`,
      title: 'Structure Model',
      kind: 'document',
      status: 'ready',
      lock_status: 'unlocked',
      artifact_id: 'STRUCT-TEST-001',
      editor_route: '/editor/STRUCT-TEST-001',
      metadata: { type: 'structure_model' },
    },
  ],
  canonical_order: [],
  revision: 0,
  default_artifact_id: undefined,
  active_checkpoint_id: 'spec',
  checkpoint_states: [],
  surfaced_runtime_controls: [],
  runtime_control_catalog: {
    project_id: PROJECT_ID,
    spec_id: null,
    framework_registry: [],
    selected_framework_id: null,
    controls: [],
    governance_note: '',
    downstream_effects: {},
  },
  chapter_packets: [],
  release_state: {
    ready: false,
    approved_count: 0,
    total_count: 0,
    blockers: [],
    provenance_complete: false,
    provenance_blockers: [],
    chapter_clearance: [],
    governing_spec_revision_id: null,
    predraft_revision_ids: {},
    runtime_control_audit: [],
  },
  export_actions: [],
  ambiguities: [],
};

const specArtifact = {
  metadata: { id: 'SPEC-TEST-001', type: 'novel_spec', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-01', summary: 'Test spec' },
  lock_status: 'unlocked',
};

const manuscriptArtifact = {
  metadata: { id: 'MANU-TEST-001', type: 'manuscript', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-01', summary: '' },
  manuscript_html: '<p>Chapter prose.</p>',
  lock_status: 'unlocked',
};

const structureArtifact = {
  metadata: { id: 'STRUCT-TEST-001', type: 'structure_model', status: 'ready', version: '1', created: '2026-01-01', updated: '2026-01-01', summary: '' },
  lock_status: 'unlocked',
};

const realStructuredProfile = {
  artifact_id: 'SPEC-TEST-001',
  artifact_type: 'novel_spec',
  canonical_mode: 'structured' as const,
  supported_modes: ['structured', 'raw'] as ['structured', 'raw'],
  guided_label: 'Blueprint Editor',
  json_schema: {
    type: 'object',
    properties: {
      metadata: { type: 'object', properties: { summary: { type: 'string' } } },
    },
  },
  ui_schema: { type: 'VerticalLayout', elements: [] },
  manuscript_field: null,
};

const manuscriptProfile = {
  artifact_id: 'MANU-TEST-001',
  artifact_type: 'manuscript',
  canonical_mode: 'manuscript' as const,
  supported_modes: ['manuscript', 'raw'] as ['manuscript', 'raw'],
  guided_label: 'Manuscript Editor',
  json_schema: null,
  ui_schema: null,
  manuscript_field: 'manuscript_html',
};

const testProject = {
  project_id: PROJECT_ID,
  title: 'Contract Test Project',
  status: 'active',
  workflow_mode: 'hybrid' as const,
  run_id: 'RUN-001',
  spec_id: 'SPEC-TEST-001',
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
  is_demo: false,
};

function buildDetailResponse(artifact: typeof specArtifact | typeof manuscriptArtifact | typeof structureArtifact) {
  return { artifact, project_id: PROJECT_ID, project_title: 'Contract Test Project' };
}

// ── Test setup ────────────────────────────────────────────────────────────────

function setupMinimalMocks() {
  vi.mocked(getWorkstationGraph).mockResolvedValue(minimalGraph as never);
  vi.mocked(getWorkflowState).mockResolvedValue({
    run_id: 'RUN-001',
    status: 'completed',
    checkpoints: [],
    stages: [],
    concept_candidates: [],
  } as never);
  vi.mocked(getChapterPackets).mockResolvedValue({ project_id: PROJECT_ID, spec_id: 'SPEC-TEST-001', packets: [], release_state: null } as never);
  vi.mocked(getPlanningGrid).mockResolvedValue({ rows: [], planning_validation_state: null } as never);
  vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
  vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: specArtifact, lock: { status: 'locked' } } as never);
  vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'SPEC-TEST-001', artifact: specArtifact } as never);
  vi.mocked(getArtifactHistory).mockResolvedValue({ artifact_id: 'SPEC-TEST-001', current_revision: 'SPEC-TEST-001', revisions: [] } as never);
  vi.mocked(getArtifactLineage).mockResolvedValue({ artifact_id: 'SPEC-TEST-001', parent_revision: null, children: [], revision_history: [] } as never);
  vi.mocked(getArtifactDiff).mockResolvedValue({ artifact_id: 'SPEC-TEST-001', diff: '', changed_fields: [] } as never);
  vi.mocked(getRuntimeControlDetail).mockResolvedValue({} as never);
}

// ── B8: Cross-surface parity — structured editing ─────────────────────────────

describe('B8 — WorkstationPage structured editor contract', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({ currentProjectId: PROJECT_ID, currentProjectTitle: 'Contract Test Project' });
    setupMinimalMocks();
  });

  it('renders the JsonForms structured editor when profile has real schema + ui_schema', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(specArtifact) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(realStructuredProfile as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Novel Blueprint')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Novel Blueprint'));
    await waitFor(() => expect(screen.getByText('json-forms-editor')).toBeInTheDocument());

    // Guided editing renders only when schema contract is present
    expect(screen.queryByText(/Editing is not currently available/)).not.toBeInTheDocument();
  });

  it('does not render the structured editor when profile has null json_schema', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(specArtifact) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      ...realStructuredProfile,
      json_schema: null,
      ui_schema: null,
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Novel Blueprint')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Novel Blueprint'));

    await waitFor(() => {
      // Without a real schema, JsonForms editor must NOT render
      expect(screen.queryByText('json-forms-editor')).not.toBeInTheDocument();
      // A schema-unavailable notice must appear
      expect(screen.getByText(/guided editor could not load|does not have a guided editor/i)).toBeInTheDocument();
    });
  });

  it('does not render the structured editor when only json_schema is present but ui_schema is absent', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(specArtifact) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      ...realStructuredProfile,
      ui_schema: null,
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Novel Blueprint')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Novel Blueprint'));

    await waitFor(() => {
      expect(screen.queryByText('json-forms-editor')).not.toBeInTheDocument();
      expect(screen.getByText(/guided editor could not load|does not have a guided editor/i)).toBeInTheDocument();
    });
  });
});

// ── B8: Cross-surface parity — manuscript editing ─────────────────────────────

describe('B8 — WorkstationPage manuscript editor contract', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({ currentProjectId: PROJECT_ID, currentProjectTitle: 'Contract Test Project' });
    setupMinimalMocks();
    vi.mocked(getArtifactHistory).mockResolvedValue({ artifact_id: 'MANU-TEST-001', current_revision: 'MANU-TEST-001', revisions: [] } as never);
    vi.mocked(getArtifactLineage).mockResolvedValue({ artifact_id: 'MANU-TEST-001', parent_revision: null, children: [], revision_history: [] } as never);
    vi.mocked(getArtifactDiff).mockResolvedValue({ artifact_id: 'MANU-TEST-001', diff: '', changed_fields: [] } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'MANU-TEST-001', artifact: manuscriptArtifact } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: manuscriptArtifact, lock: { status: 'locked' } } as never);
  });

  it('renders the TiptapManuscriptEditor when manuscript artifact has valid string manuscript_html', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(manuscriptArtifact) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Manuscript')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Manuscript'));

    await waitFor(() => {
      const manuscriptSurface = screen.queryByTestId('manuscript-editor-surface');
      expect(manuscriptSurface).not.toBeNull();
    });

    expect(screen.queryByText(/Manuscript content could not be displayed/i)).not.toBeInTheDocument();
  });

  it('shows manuscript cannot render when manuscript_html is missing from payload', async () => {
    const artifactMissingHtml = { ...manuscriptArtifact, manuscript_html: undefined };
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(artifactMissingHtml as never) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Manuscript')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Manuscript'));

    await waitFor(() => {
      const errorMsg = screen.queryByText(/Manuscript content could not be displayed/i)
        ?? screen.queryByText(/manuscript_html.*missing/i);
      expect(errorMsg).not.toBeNull();
    });

    expect(screen.queryByTestId('manuscript-editor-surface')).not.toBeInTheDocument();
  });

  it('shows manuscript cannot render when manuscript_html is an object, not a string', async () => {
    const artifactWithObjectHtml = { ...manuscriptArtifact, manuscript_html: { nested: '<p>wrong shape</p>' } };
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(artifactWithObjectHtml as never) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Manuscript')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Manuscript'));

    await waitFor(() => {
      const errorMsg = screen.queryByText(/Manuscript content could not be displayed/i)
        ?? screen.queryByText(/not a string/i);
      expect(errorMsg).not.toBeNull();
    });

    expect(screen.queryByTestId('manuscript-editor-surface')).not.toBeInTheDocument();
  });

  it('shows manuscript cannot render when manuscript_html is an array', async () => {
    const artifactWithArrayHtml = { ...manuscriptArtifact, manuscript_html: ['<p>part one</p>', '<p>part two</p>'] };
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(artifactWithArrayHtml as never) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue(manuscriptProfile as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Manuscript')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Manuscript'));

    await waitFor(() => {
      const errorMsg = screen.queryByText(/Manuscript content could not be displayed/i)
        ?? screen.queryByText(/not a string/i);
      expect(errorMsg).not.toBeNull();
    });

    expect(screen.queryByTestId('manuscript-editor-surface')).not.toBeInTheDocument();
  });
});

// ── B8: Profile-driven family selection ───────────────────────────────────────

describe('B8 — WorkstationPage must use profile canonical_mode, not artifact type', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({ currentProjectId: PROJECT_ID, currentProjectTitle: 'Contract Test Project' });
    setupMinimalMocks();
    vi.mocked(getArtifactHistory).mockResolvedValue({ artifact_id: 'MANU-TEST-001', current_revision: 'MANU-TEST-001', revisions: [] } as never);
    vi.mocked(getArtifactLineage).mockResolvedValue({ artifact_id: 'MANU-TEST-001', parent_revision: null, children: [], revision_history: [] } as never);
    vi.mocked(getArtifactDiff).mockResolvedValue({ artifact_id: 'MANU-TEST-001', diff: '', changed_fields: [] } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'MANU-TEST-001', artifact: manuscriptArtifact } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: manuscriptArtifact, lock: { status: 'locked' } } as never);
  });

  it('does not render manuscript editor for a manuscript artifact when profile errors — must not infer family from artifact type', async () => {
    // BUG: current WorkstationPage sets isManuscript = artifactType === 'manuscript'
    // without checking the profile. When the profile errors, it still falls through
    // to the manuscript editor path for type='manuscript' artifacts.
    // After demolition, the family decision must come from the profile, not type.
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(manuscriptArtifact) as never);
    vi.mocked(getArtifactEditorProfile).mockRejectedValue(new Error('422 Unsupported'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Manuscript')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Manuscript'));

    await waitFor(() => {
      // After demolition: profile error → editing must be blocked entirely, not fall through
      // to the manuscript editor path driven by artifact type inference.
      // Pre-demolition: the code renders the manuscript editor or "not available" depending
      // on whether isManuscript is true and parsedPayload exists.
      // The correct post-demolition behavior: show a contract-unavailable error state.
      const editingNotAvailable = screen.queryByText(/guided editor could not load|does not have a guided editor/i);
      const manuscriptCannotRender = screen.queryByText(/Manuscript content could not be displayed/i);
      const contractInvalid = screen.queryByText(/Guided editor unavailable/i)
        ?? screen.queryByText(/guided editor could not load/i);

      // At least one of these error states must be shown — no silent manuscript rendering
      const hasBlockingNotice = editingNotAvailable || manuscriptCannotRender || contractInvalid;
      expect(hasBlockingNotice).not.toBeNull();
    });

    // The manuscript editor must NOT silently render
    expect(screen.queryByTestId('manuscript-editor-surface')).not.toBeInTheDocument();
  });

  it('does not render manuscript editor when profile canonical_mode is structured (family mismatch for manuscript artifact type)', async () => {
    // BUG: current WorkstationPage uses isManuscript = artifactType === 'manuscript'
    // and isStructuredArtifact = profile.canonical_mode === 'structured'.
    // If both are true (manuscript artifact + structured profile), the structured check
    // fails (no schema) and then isManuscript renders the manuscript editor — ignoring
    // the explicit profile instruction that the artifact is structured, not manuscript.
    // After demolition: profile canonical_mode=structured with no schema → block entirely,
    // do NOT fall through to manuscript editor path.
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(manuscriptArtifact) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'MANU-TEST-001',
      artifact_type: 'manuscript',
      canonical_mode: 'structured' as const,
      supported_modes: ['structured', 'raw'] as ['structured', 'raw'],
      guided_label: 'Structured Editor',
      json_schema: null,  // No schema — structured contract is incomplete
      ui_schema: null,
      manuscript_field: null,
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Manuscript')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Manuscript'));

    await waitFor(() => {
      // After demolition: profile says structured (no schema) → must block entirely,
      // NOT fall through to the manuscript editor just because artifact type is 'manuscript'.
      expect(screen.queryByTestId('manuscript-editor-surface')).not.toBeInTheDocument();

      // Must show a schema/contract unavailable notice
      const editingNotAvailable = screen.queryByText(/guided editor could not load|does not have a guided editor/i);
      const schemaNotice = screen.queryByText(/schema/i);
      const contractError = screen.queryByText(/Guided editor unavailable/i);
      const hasBlockingNotice = editingNotAvailable || schemaNotice || contractError;
      expect(hasBlockingNotice).not.toBeNull();
    });
  });
});

// ── B8: Profile loading state parity ─────────────────────────────────────────

describe('B8 — WorkstationPage profile loading state handling', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    useAppStore.setState({ currentProjectId: PROJECT_ID, currentProjectTitle: 'Contract Test Project' });
    setupMinimalMocks();
    vi.mocked(getArtifactHistory).mockResolvedValue({ artifact_id: 'STRUCT-TEST-001', current_revision: 'STRUCT-TEST-001', revisions: [] } as never);
    vi.mocked(getArtifactLineage).mockResolvedValue({ artifact_id: 'STRUCT-TEST-001', parent_revision: null, children: [], revision_history: [] } as never);
    vi.mocked(getArtifactDiff).mockResolvedValue({ artifact_id: 'STRUCT-TEST-001', diff: '', changed_fields: [] } as never);
    vi.mocked(saveArtifact).mockResolvedValue({ artifact_id: 'STRUCT-TEST-001', artifact: structureArtifact } as never);
    vi.mocked(validateAndLockArtifact).mockResolvedValue({ ok: true, errors: [], artifact: structureArtifact, lock: { status: 'locked' } } as never);
  });

  it('shows editing not available for a structured artifact when profile has null json_schema', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(structureArtifact) as never);
    vi.mocked(getArtifactEditorProfile).mockResolvedValue({
      artifact_id: 'STRUCT-TEST-001',
      artifact_type: 'structure_model',
      canonical_mode: 'structured' as const,
      supported_modes: ['structured', 'raw'] as ['structured', 'raw'],
      guided_label: 'Structure Editor',
      json_schema: null,
      ui_schema: null,
      manuscript_field: null,
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Structure Model')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Structure Model'));

    await waitFor(() => {
      // Without a schema contract, structured editing must be unavailable
      expect(screen.queryByText('json-forms-editor')).not.toBeInTheDocument();
      expect(screen.getByText(/guided editor could not load|does not have a guided editor/i)).toBeInTheDocument();
    });
  });

  it('shows editing not available for a structured artifact when profile errors', async () => {
    vi.mocked(getArtifactDetail).mockResolvedValue(buildDetailResponse(structureArtifact) as never);
    vi.mocked(getArtifactEditorProfile).mockRejectedValue(new Error('422 Unsupported'));

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: testProject });

    await waitFor(() => expect(screen.getByText('Structure Model')).toBeInTheDocument());
    await userEvent.click(screen.getByText('Structure Model'));

    await waitFor(() => {
      // Profile error for a non-manuscript artifact → must not render the JsonForms editor
      expect(screen.queryByText('json-forms-editor')).not.toBeInTheDocument();
    });
  });
});
