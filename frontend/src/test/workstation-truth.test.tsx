/**
 * workstation-truth.test.tsx — Anti-fake-state guardrails for workstation UI.
 *
 * Invariant owned: workstation UI never invents Blueprint, framework, packet,
 * or selection truth.
 *
 * Must NOT test: full governed chapter factory happy-path, editor save flows,
 * or rich page choreography.
 *
 * Extracted from: workstation-page.test.tsx, runtime-control-detail-summary.test.tsx.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WorkstationPage } from '../pages/WorkstationPage';
import { DEFAULT_TEST_PROJECT, renderWithRoute } from './utils';
import type { WorkstationGraphResponse } from '../types/api';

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
  unlockArtifact: vi.fn(),
  updateChapterPacket: vi.fn(),
  updateCheckpointDecision: vi.fn(),
  updatePlanningRow: vi.fn(),
  updateRuntimeControl: vi.fn(),
  validateArtifact: vi.fn(),
  validateAndLockArtifact: vi.fn(),
}));

vi.mock('react-arborist', () => ({
  Tree: ({ data, onSelect }: { data: Array<{ id: string; name: string; children?: unknown[] }>; onSelect?: (nodes: Array<{ data: { id: string } }>) => void }) => (
    <div data-testid="binder-tree">
      {(data ?? []).map((n: { id: string; name: string }) => (
        <button key={n.id} onClick={() => onSelect?.([{ data: { id: n.id } }])}>{n.name}</button>
      ))}
    </div>
  ),
}));

vi.mock('@ag-grid-community/react', () => ({
  AgGridReact: () => <div data-testid="planning-grid" />,
}));

vi.mock('@monaco-editor/react', () => ({
  default: () => <div data-testid="monaco-editor" />,
}));

vi.mock('../components/editor/JsonFormsArtifactEditor', () => ({
  JsonFormsArtifactEditor: () => <div data-testid="json-forms-editor" />,
}));

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: () => <div data-testid="tiptap-editor" />,
}));

import {
  bootstrapChapterPackets,
  getChapterPackets,
  getRuntimeControlDetail,
  getWorkstationGraph,
} from '../api/client';

// ---------------------------------------------------------------------------
// Fixtures
// ---------------------------------------------------------------------------

const archiveSiegeProject = {
  ...DEFAULT_TEST_PROJECT,
  project_id: 'TEST-001',
  title: 'Archive Siege',
  run_id: 'GPRUN-ARCHIVE-001',
  spec_id: 'SPEC-000001',
  is_demo: true,
};

const emptyProjectGraphFixture: WorkstationGraphResponse = {
  project_id: 'TEST-EMPTY',
  project_title: 'Fresh Project',
  run_id: null,
  flagship_run_id: null,
  root_id: 'project::TEST-EMPTY',
  nodes: [
    {
      id: 'project::TEST-EMPTY',
      parent_id: null,
      title: 'Fresh Project',
      kind: 'folder',
      status: 'active',
      lock_status: 'unlocked',
      artifact_id: null,
      editor_route: null,
    },
  ],
  canonical_order: [],
  revision: 0,
  default_artifact_id: undefined,
  active_checkpoint_id: 'spec',
  checkpoint_states: [],
  surfaced_runtime_controls: [],
  runtime_control_catalog: {
    project_id: 'TEST-EMPTY',
    spec_id: null,
    framework_registry: [],
    selected_framework_id: null,
    controls: [],
    governance_note: 'Fresh Project does not have a surfaced Blueprint yet, so runtime controls will appear after spec generation.',
    downstream_effects: {},
  },
  chapter_packets: [],
  release_state: {
    ready: false,
    approved_count: 0,
    total_count: 0,
    blockers: ['Project Blueprint is not available yet.'],
    provenance_complete: false,
    provenance_blockers: ['Project Blueprint is not available yet.'],
    chapter_clearance: [],
    governing_spec_revision_id: null,
    predraft_revision_ids: {},
    runtime_control_audit: [],
  },
  export_actions: [],
  ambiguities: [
    'Fresh Project has not generated a governing Blueprint yet.',
    'Project-scoped workstation artifacts will appear after spec generation.',
  ],
};

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

describe('workstation truth', () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it('no_project_shows_project_context_gate', () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', {
      project: null,
    });

    expect(
      screen.getByText('Select a project to open Writing Studio.'),
    ).toBeInTheDocument();
  });

  it('no_blueprint_project_shows_truthful_no_blueprint_state', async () => {
    vi.mocked(getWorkstationGraph).mockResolvedValue(emptyProjectGraphFixture as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?focus=editorial', {
      project: {
        ...DEFAULT_TEST_PROJECT,
        project_id: 'TEST-EMPTY',
        title: 'Fresh Project',
        is_demo: false,
      },
    });

    await waitFor(() => {
      expect(
        screen.getByText(/Fresh Project has not generated a governing Blueprint yet\./i),
      ).toBeInTheDocument();
    });

    expect(screen.getByText('Select a document to continue in Writing Studio.')).toBeInTheDocument();

    // Chapter Queue disclosure is collapsed by default — open it before asserting its content
    await userEvent.click(screen.getByText('Chapter Queue'));
    expect(
      screen.getByText(/Chapter packets will appear after Blueprint generation\./i),
    ).toBeInTheDocument();
  });

  it('no_blueprint_project_skips_runtime_control_follow_on_queries', async () => {
    vi.mocked(getWorkstationGraph).mockResolvedValue(emptyProjectGraphFixture as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?focus=editorial', {
      project: {
        ...DEFAULT_TEST_PROJECT,
        project_id: 'TEST-EMPTY',
        title: 'Fresh Project',
        is_demo: false,
      },
    });

    await waitFor(() => {
      expect(
        screen.getByText(/Fresh Project has not generated a governing Blueprint yet\./i),
      ).toBeInTheDocument();
    });

    // GUARDRAIL: No follow-on queries for data that can't exist yet
    expect(getChapterPackets).not.toHaveBeenCalled();
    expect(getRuntimeControlDetail).not.toHaveBeenCalled();
  });

  it('empty_packet_queue_requires_explicit_initialization', async () => {
    const user = userEvent.setup();

    // Provide a graph fixture that has a spec (so chapter packets tab is reachable)
    const graphWithSpec: WorkstationGraphResponse = {
      project_id: 'TEST-001',
      project_title: 'Archive Siege',
      run_id: 'GPRUN-ARCHIVE-001',
      flagship_run_id: 'GPRUN-ARCHIVE-001',
      root_id: 'project::TEST-001',
      nodes: [
        {
          id: 'project::TEST-001',
          parent_id: null,
          title: 'Archive Siege',
          kind: 'folder',
          status: 'active',
          lock_status: 'unlocked',
          artifact_id: null,
          editor_route: null,
        },
      ],
      canonical_order: [],
      revision: 1,
      default_artifact_id: 'SPEC-000001',
      active_checkpoint_id: 'spec',
      checkpoint_states: [],
      surfaced_runtime_controls: [],
      runtime_control_catalog: {
        project_id: 'TEST-001',
        spec_id: 'SPEC-000001',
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
        blockers: ['Chapter packets have not been bootstrapped yet.'],
        provenance_complete: false,
        provenance_blockers: ['Chapter packets have not been bootstrapped yet.'],
        chapter_clearance: [],
        governing_spec_revision_id: null,
        predraft_revision_ids: {},
        runtime_control_audit: [],
      },
      export_actions: [],
      ambiguities: [],
    };
    vi.mocked(getWorkstationGraph).mockResolvedValue(graphWithSpec as never);

    // Chapter packets returns empty with blocker
    vi.mocked(getChapterPackets).mockResolvedValue({
      project_id: 'TEST-001',
      packets: [],
      selected_packet_id: null,
      release_state: {
        total_count: 0,
        blockers: ['Chapter packets have not been bootstrapped yet.'],
        provenance_blockers: ['Chapter packets have not been bootstrapped yet.'],
        chapter_clearance: [],
      },
    } as never);

    // Bootstrap returns empty to prevent follow-on render errors
    vi.mocked(bootstrapChapterPackets).mockResolvedValue({} as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', {
      project: archiveSiegeProject,
    });

    // Chapter Queue disclosure is collapsed by default — wait for page, then open it
    await userEvent.click(await screen.findByText('Chapter Queue'));

    await waitFor(() =>
      expect(
        screen.getByText('Chapter packets are not initialized yet. Initialize packets to begin chapter drafting.'),
      ).toBeInTheDocument(),
    );

    await user.click(screen.getAllByRole('button', { name: 'Initialize chapter packets' })[0]);

    await waitFor(() => expect(bootstrapChapterPackets).toHaveBeenCalledWith('TEST-001'));
  });

  it('empty_runtime_control_catalog_does_not_fabricate_framework_selection', async () => {
    vi.mocked(getWorkstationGraph).mockResolvedValue(emptyProjectGraphFixture as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', {
      project: {
        ...DEFAULT_TEST_PROJECT,
        project_id: 'TEST-EMPTY',
        title: 'Fresh Project',
        is_demo: false,
      },
    });

    await waitFor(() => {
      expect(
        screen.getByText(/Fresh Project has not generated a governing Blueprint yet\./i),
      ).toBeInTheDocument();
    });

    // No runtime control detail should be fetched for empty catalog
    expect(getRuntimeControlDetail).not.toHaveBeenCalled();
  });

  it('release_readiness_stays_gated_until_backend_is_ready', async () => {
    vi.mocked(getWorkstationGraph).mockResolvedValue(emptyProjectGraphFixture as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', {
      project: {
        ...DEFAULT_TEST_PROJECT,
        project_id: 'TEST-EMPTY',
        title: 'Fresh Project',
        is_demo: false,
      },
    });

    await waitFor(() => {
      expect(
        screen.getByText(/Fresh Project has not generated a governing Blueprint yet\./i),
      ).toBeInTheDocument();
    });

    // Handoff/export focus should not appear for projects without Blueprint
    expect(screen.queryByTestId('workstation-handoff-focus')).not.toBeInTheDocument();
  });
});
