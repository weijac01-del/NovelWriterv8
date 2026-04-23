/**
 * Export & Release-Flow Tests
 *
 * Proves:
 * - Export blocker routing is deterministic and correct
 * - Blocker ownership routes to the correct surface
 * - project_id context is preserved in routes
 * - Release readiness is honest (true blockers ≠ warnings)
 * - Export action fallback checkpoint logic is correct
 * - Dashboard progress reflects governed chapter/release truth
 * - No regressions to Blueprint, Writing Studio, or demoted routes
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { Route, Routes } from 'react-router-dom';
import { ExportPage } from '../pages/ExportPage';
import { DashboardPage } from '../pages/DashboardPage';
import { DEFAULT_TEST_PROJECT, renderWithProviders } from './utils';
import { useAppStore } from '../store/appStore';
import {
  classifyBlocker,
  buildExportBlockerList,
  resolveExportCheckpointId,
} from '../utils/exportBlockerModel';
import type { ExportBlockerEntry } from '../utils/exportBlockerModel';

// ---------------------------------------------------------------------------
// Mocks
// ---------------------------------------------------------------------------

vi.mock('../api/client', () => ({
  getProject: vi.fn(),
  getProjectHandoffState: vi.fn(),
  getGovernanceExportReadiness: vi.fn(),
  getWorkstationGraph: vi.fn(),
  getChapterPackets: vi.fn(),
  exportWorkstationPackage: vi.fn(),
  getArtifacts: vi.fn(),
  getRuns: vi.fn(),
  getGovernanceSummary: vi.fn().mockResolvedValue({
    warning_count: 0,
    informational_count: 0,
    unresolved_reconcile_count: 0,
    open_impact_reports: 0,
    next_actions: [],
  }),
  getProjectPipelineAnalytics: vi.fn().mockResolvedValue(null),
}));

import {
  getProject,
  getProjectHandoffState,
  getGovernanceExportReadiness,
  getWorkstationGraph,
  getChapterPackets,
  getArtifacts,
  getGovernanceSummary,
  getProjectPipelineAnalytics,
  getRuns,
} from '../api/client';

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

const PROJECT_ID = 'PROJ-EXPORT-TEST';
const PROJECT_TITLE = 'Export Test Novel';

function seedSharedApiDefaults() {
  vi.mocked(getGovernanceSummary).mockResolvedValue({
    warning_count: 0,
    informational_count: 0,
    unresolved_reconcile_count: 0,
    open_impact_reports: 0,
    next_actions: [],
  } as never);
  vi.mocked(getProjectPipelineAnalytics).mockResolvedValue(null as never);
}

function defaultHandoff(overrides: Record<string, unknown> = {}) {
  return {
    project_id: PROJECT_ID,
    title: PROJECT_TITLE,
    status: 'active',
    workflow_mode: 'hybrid',
    run_id: 'RUN-001',
    spec_id: 'SPEC-001',
    workflow_status: 'completed',
    spec_locked: true,
    qa_passed: true,
    revision_applied: true,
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
    ...overrides,
  } as never;
}

function defaultGraph(overrides: Record<string, unknown> = {}) {
  return {
    project_id: PROJECT_ID,
    project_title: PROJECT_TITLE,
    root_id: 'ROOT-001',
    nodes: [],
    canonical_order: [],
    revision: 1,
    active_checkpoint_id: 'ACTIVE-CP-001',
    checkpoint_states: [
      {
        checkpoint_id: 'FIRST-CP-000',
        label: 'First',
        summary: 'First checkpoint',
        default_behavior: 'none',
        artifact_ids: [],
        default_artifact_id: null,
        lock_status: 'unlocked',
        stage_status: 'ready',
      },
    ],
    export_actions: [
      {
        scope: 'release' as const,
        label: 'Export Release',
        description: 'Full release export',
        checkpoint_id: null,
        artifact_id: null,
        available: true,
      },
      {
        scope: 'project' as const,
        label: 'Export Project',
        description: 'Project export',
        checkpoint_id: 'EXPLICIT-CP-002',
        artifact_id: null,
        available: true,
      },
    ],
    release_state: {
      ready: true,
      approved_count: 3,
      total_count: 3,
      blockers: [],
      provenance_complete: true,
    },
    ...overrides,
  } as never;
}

function defaultPackets(overrides: Record<string, unknown> = {}) {
  return {
    project_id: PROJECT_ID,
    spec_id: 'SPEC-001',
    packets: [
      {
        artifact_id: 'ART-CH-1',
        packet_id: 'PKT-1',
        chapter_id: 'CH-1',
        chapter_number: 1,
        title: 'Chapter 1',
        queue_state: 'approved',
        approval_status: 'approved',
        spec_id: 'SPEC-001',
        spec_revision_id: 'SPEC-REV-1',
        planning_row_id: 'PLAN-1',
        planning_snapshot: {},
        trace_metadata: {},
        manuscript_html: '<p>Chapter 1</p>',
        manuscript_revision_ids: [],
        continuity_proposals: [],
        qa_gate_results: [],
        revision_tasks: [],
        revision_lane_summary: [],
        blocking_reasons: [],
        regeneration_budget: 3,
        regeneration_used: 0,
        state_history: [],
        checkpoint_id: 'CP-001',
        release_ready: true,
        release_blockers: [],
      },
      {
        artifact_id: 'ART-CH-2',
        packet_id: 'PKT-2',
        chapter_id: 'CH-2',
        chapter_number: 2,
        title: 'Chapter 2',
        queue_state: 'drafting',
        approval_status: 'pending',
        spec_id: 'SPEC-001',
        spec_revision_id: 'SPEC-REV-1',
        planning_row_id: 'PLAN-2',
        planning_snapshot: {},
        trace_metadata: {},
        manuscript_html: '<p>Chapter 2</p>',
        manuscript_revision_ids: [],
        continuity_proposals: [],
        qa_gate_results: [],
        revision_tasks: [],
        revision_lane_summary: [],
        blocking_reasons: [],
        regeneration_budget: 3,
        regeneration_used: 0,
        state_history: [],
        checkpoint_id: 'CP-001',
        release_ready: false,
        release_blockers: ['Not approved yet'],
      },
      {
        artifact_id: 'ART-CH-3',
        packet_id: 'PKT-3',
        chapter_id: 'CH-3',
        chapter_number: 3,
        title: 'Chapter 3',
        queue_state: 'planned',
        approval_status: 'pending',
        spec_id: 'SPEC-001',
        spec_revision_id: 'SPEC-REV-1',
        planning_row_id: 'PLAN-3',
        planning_snapshot: {},
        trace_metadata: {},
        manuscript_html: '',
        manuscript_revision_ids: [],
        continuity_proposals: [],
        qa_gate_results: [],
        revision_tasks: [],
        revision_lane_summary: [],
        blocking_reasons: [],
        regeneration_budget: 3,
        regeneration_used: 0,
        state_history: [],
        checkpoint_id: 'CP-001',
        release_ready: false,
        release_blockers: ['Not drafted'],
      },
    ],
    release_state: {
      ready: false,
      approved_count: 1,
      total_count: 3,
      blockers: ['2 chapters not yet approved'],
    },
    ...overrides,
  } as never;
}

function seedExportContext() {
  seedSharedApiDefaults();
  useAppStore.setState({
    currentProjectId: PROJECT_ID,
    currentProjectTitle: PROJECT_TITLE,
    currentProjectRecord: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE },
    lastProjectId: PROJECT_ID,
  });
  vi.mocked(getProject).mockResolvedValue({
    ...DEFAULT_TEST_PROJECT,
    project_id: PROJECT_ID,
    title: PROJECT_TITLE,
  } as never);
}

// ===========================================================================
// UNIT TESTS: Export blocker classification model
// ===========================================================================

describe('Export Blocker Classification Model (unit)', () => {
  describe('classifyBlocker', () => {
    it('classifies blueprint-related handoff blockers to blueprint surface', () => {
      const entry = classifyBlocker('Blueprint spec must be locked', 'handoff', PROJECT_ID);
      expect(entry.category).toBe('blueprint');
      expect(entry.owningSurface).toBe('blueprint');
      expect(entry.resolveRoute).toContain('/blueprint');
      expect(entry.resolveRoute).toContain(PROJECT_ID);
      expect(entry.isHardBlocker).toBe(true);
    });

    it('classifies governance blockers to blueprint surface', () => {
      const entry = classifyBlocker('Unresolved governance impact on SPEC-001', 'governance', PROJECT_ID);
      expect(entry.category).toBe('governance');
      expect(entry.owningSurface).toBe('blueprint');
      expect(entry.resolveRoute).toContain('/blueprint');
    });

    it('classifies chapter approval blockers from release_state to writing-studio', () => {
      const entry = classifyBlocker('2 chapters not yet approved', 'release_state', PROJECT_ID);
      expect(entry.category).toBe('chapter_approval');
      expect(entry.owningSurface).toBe('writing-studio');
      expect(entry.resolveRoute).toContain('/workstation');
    });

    it('classifies provenance blockers to writing-studio', () => {
      const entry = classifyBlocker('Provenance incomplete for chapter 3', 'handoff', PROJECT_ID);
      expect(entry.category).toBe('provenance');
      expect(entry.owningSurface).toBe('writing-studio');
    });

    it('classifies editorial/QA blockers to writing-studio', () => {
      const entry = classifyBlocker('Editorial review has unresolved findings', 'handoff', PROJECT_ID);
      expect(entry.category).toBe('editorial');
      expect(entry.owningSurface).toBe('writing-studio');
    });

    it('classifies revision blockers to writing-studio', () => {
      const entry = classifyBlocker('Revision required for chapter 2', 'handoff', PROJECT_ID);
      expect(entry.category).toBe('revision');
      expect(entry.owningSurface).toBe('writing-studio');
    });

    it('classifies unknown blockers to writing-studio with unknown category', () => {
      const entry = classifyBlocker('Something completely unexpected', 'handoff', PROJECT_ID);
      expect(entry.category).toBe('unknown');
      expect(entry.owningSurface).toBe('writing-studio');
      expect(entry.resolveRoute).toContain('/workstation');
    });

    it('preserves project_id in all resolve routes', () => {
      const messages = [
        'Blueprint must be locked',
        'Governance issue',
        '2 chapters not approved',
        'Provenance missing',
        'Something unknown',
      ];
      const sources: Array<'handoff' | 'release_state' | 'governance'> = [
        'handoff',
        'governance',
        'release_state',
        'handoff',
        'handoff',
      ];
      messages.forEach((msg, i) => {
        const entry = classifyBlocker(msg, sources[i], PROJECT_ID);
        expect(entry.resolveRoute).toContain(`project_id=${PROJECT_ID}`);
      });
    });

    it('no classification relies on fragile wording alone — all use source metadata', () => {
      // A governance source always classifies as governance regardless of message text
      const govEntry = classifyBlocker('This is a totally random message', 'governance', PROJECT_ID);
      expect(govEntry.category).toBe('governance');
      expect(govEntry.owningSurface).toBe('blueprint');
    });
  });

  describe('buildExportBlockerList', () => {
    it('deduplicates blockers by message text', () => {
      const result = buildExportBlockerList({
        handoffBlockers: [{ type: 'export', message: 'Blueprint must be locked' }],
        handoffExportBlockers: ['Blueprint must be locked'],
        releaseBlockers: [],
        governanceBlockingReasons: [],
        projectId: PROJECT_ID,
      });
      expect(result.blockers).toHaveLength(1);
    });

    it('classifies governance blocking_reasons as hard blockers, never warnings', () => {
      const result = buildExportBlockerList({
        handoffBlockers: [],
        handoffExportBlockers: [],
        releaseBlockers: [],
        governanceBlockingReasons: ['Unresolved governance impact'],
        projectId: PROJECT_ID,
      });
      expect(result.blockers).toHaveLength(1);
      expect(result.warnings).toHaveLength(0);
      expect(result.blockers[0].isHardBlocker).toBe(true);
      expect(result.blockers[0].category).toBe('governance');
    });

    it('includes blockers from all sources with correct categories', () => {
      const result = buildExportBlockerList({
        handoffBlockers: [{ type: 'export', message: 'Spec not locked' }],
        handoffExportBlockers: [],
        releaseBlockers: ['2 chapters not approved'],
        governanceBlockingReasons: ['Governance issue'],
        projectId: PROJECT_ID,
      });
      expect(result.blockers).toHaveLength(3);
      const categories = result.blockers.map((b: ExportBlockerEntry) => b.category);
      expect(categories).toContain('blueprint');
      expect(categories).toContain('chapter_approval');
      expect(categories).toContain('governance');
    });

    it('returns empty lists when no blockers exist', () => {
      const result = buildExportBlockerList({
        handoffBlockers: [],
        handoffExportBlockers: [],
        releaseBlockers: [],
        governanceBlockingReasons: [],
        projectId: PROJECT_ID,
      });
      expect(result.blockers).toHaveLength(0);
      expect(result.warnings).toHaveLength(0);
    });

    // --- Source-precedence dedup tests ---

    it('same message in handoff and release_state resolves to release_state classification', () => {
      // 'release_state' has higher authority than 'handoff'.
      // With message '2 chapters not approved':
      //   handoff → 'chapter_approval' (draft/chapter rule)
      //   release_state → 'chapter_approval' (source=release_state + chapter keyword)
      // Both land at chapter_approval here, but the source-precedence model must
      // resolve to the release_state entry.
      const msg = '2 chapters not approved';
      const result = buildExportBlockerList({
        handoffBlockers: [{ type: 'export', message: msg }],
        handoffExportBlockers: [],
        releaseBlockers: [msg],
        governanceBlockingReasons: [],
        projectId: PROJECT_ID,
      });
      expect(result.blockers).toHaveLength(1);
      // Verify exactly one entry, classified from the release_state source (higher authority)
      expect(result.blockers[0].message).toBe(msg);
      expect(result.blockers[0].category).toBe('chapter_approval');
    });

    it('same message in handoff and governance resolves to governance classification', () => {
      // 'governance' has highest authority (3 > 1).
      // The message 'Spec not locked' from handoff → blueprint (spec/lock keyword).
      // The same message from governance → governance category regardless of text.
      // Governance must win.
      const msg = 'Spec not locked';
      const handoffResult = classifyBlocker(msg, 'handoff', PROJECT_ID);
      const govResult = classifyBlocker(msg, 'governance', PROJECT_ID);
      expect(handoffResult.category).toBe('blueprint');
      expect(govResult.category).toBe('governance');

      const combined = buildExportBlockerList({
        handoffBlockers: [{ type: 'export', message: msg }],
        handoffExportBlockers: [],
        releaseBlockers: [],
        governanceBlockingReasons: [msg],
        projectId: PROJECT_ID,
      });
      expect(combined.blockers).toHaveLength(1);
      // Governance source wins → governance category, routes to Blueprint
      expect(combined.blockers[0].category).toBe('governance');
      expect(combined.blockers[0].owningSurface).toBe('blueprint');
    });

    it('same message in release_state and governance resolves to governance classification', () => {
      const msg = 'Chapter 1 not cleared';
      const releaseResult = classifyBlocker(msg, 'release_state', PROJECT_ID);
      const govResult = classifyBlocker(msg, 'governance', PROJECT_ID);
      // These may classify differently from each source
      expect(releaseResult.isHardBlocker).toBe(true);
      expect(govResult.category).toBe('governance');

      const combined = buildExportBlockerList({
        handoffBlockers: [],
        handoffExportBlockers: [],
        releaseBlockers: [msg],
        governanceBlockingReasons: [msg],
        projectId: PROJECT_ID,
      });
      expect(combined.blockers).toHaveLength(1);
      // governance authority (3) beats release_state (2)
      expect(combined.blockers[0].category).toBe('governance');
    });

    it('duplicate raw messages never silently preserve the weaker classification', () => {
      // Ensure first-source-wins is NOT the algorithm.
      // Invert the order: handoff first, then governance.
      // If first-source-wins, we'd get 'blueprint'. With authority precedence, we get 'governance'.
      const msg = 'Blueprint spec out of date';
      const result = buildExportBlockerList({
        handoffBlockers: [{ type: 'export', message: msg }], // handoff first, authority=1
        handoffExportBlockers: [],
        releaseBlockers: [],
        governanceBlockingReasons: [msg], // governance last, authority=3
        projectId: PROJECT_ID,
      });
      expect(result.blockers).toHaveLength(1);
      // Even though handoff came first, governance wins because it has higher authority
      expect(result.blockers[0].category).toBe('governance');
      expect(result.blockers[0].owningSurface).toBe('blueprint');
    });
  });

  describe('resolveExportCheckpointId', () => {
    it('returns explicit checkpoint_id when provided', () => {
      expect(resolveExportCheckpointId('EXPLICIT-001', 'ACTIVE-002')).toBe('EXPLICIT-001');
    });

    it('falls back to active_checkpoint_id when action has no checkpoint', () => {
      expect(resolveExportCheckpointId(null, 'ACTIVE-002')).toBe('ACTIVE-002');
      expect(resolveExportCheckpointId(undefined, 'ACTIVE-002')).toBe('ACTIVE-002');
    });

    it('returns null when neither source provides a checkpoint', () => {
      expect(resolveExportCheckpointId(null, null)).toBeNull();
      expect(resolveExportCheckpointId(undefined, undefined)).toBeNull();
    });

    it('never falls back to array position — only uses explicit sources', () => {
      // The function signature doesn't accept an array at all
      expect(resolveExportCheckpointId(null, null)).toBeNull();
    });
  });
});

// ===========================================================================
// INTEGRATION TESTS: ExportPage rendering
// ===========================================================================

describe('ExportPage integration', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    seedExportContext();
  });

  describe('Export routing / blocker ownership', () => {
    it('routes Blueprint-owned blockers to /blueprint with correct project_id', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: false,
          export_ready: false,
          blockers: [{ type: 'export', message: 'Blueprint spec must be locked before export' }],
          export_blockers: ['Blueprint spec must be locked before export'],
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph() as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({ release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] } }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      const blockerItem = await screen.findByTestId('blocker-resolve-blueprint');
      expect(blockerItem).toHaveAttribute('href', `/blueprint?project_id=${PROJECT_ID}`);
    });

    it('routes chapter approval blockers to /workstation with correct project_id', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: false,
          export_ready: false,
          blockers: [],
          export_blockers: [],
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 1,
          total_count: 3,
          blockers: ['2 chapters not yet approved'],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      const blockerItem = await screen.findByTestId('blocker-resolve-chapter_approval');
      expect(blockerItem).toHaveAttribute('href', `/workstation?project_id=${PROJECT_ID}`);
    });

    it('routes governance blockers to /blueprint', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: false,
          export_ready: false,
          blockers: [],
          export_blockers: [],
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
        ready: false,
        blocking_reasons: ['Unresolved governance impact on SPEC-001'],
      } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({ release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] } }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({ release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] } }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      // Governance blockers must appear as hard blockers, not warnings
      const blockerSection = await screen.findByTestId('export-unblock-primary');
      expect(blockerSection).toBeInTheDocument();
      const blockerItem = screen.getByTestId('blocker-resolve-governance');
      expect(blockerItem).toHaveAttribute('href', `/blueprint?project_id=${PROJECT_ID}`);
    });

    it('does not rely on fragile wording for blocker routing', async () => {
      // Even a blocker with misleading text routes correctly based on source
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: false,
          export_ready: false,
          blockers: [],
          export_blockers: [],
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
        ready: false,
        blocking_reasons: ['This message contains chapter and draft words but is a governance issue'],
      } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({ release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] } }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({ release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] } }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      // Despite the misleading text, this is from governance source → routes to Blueprint
      const blockerItem = await screen.findByTestId('blocker-resolve-governance');
      expect(blockerItem).toHaveAttribute('href', `/blueprint?project_id=${PROJECT_ID}`);
    });
  });

  describe('Export readiness honesty', () => {
    it('shows blockers and disables export when truly blocked — no disabled theater buttons', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: false,
          export_ready: false,
          blockers: [{ type: 'export', message: 'Blueprint spec not locked' }],
          export_blockers: ['Blueprint spec not locked'],
          spec_locked: false,
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph() as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({ release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] } }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      // Blockers section must be visible
      expect(await screen.findByTestId('export-unblock-primary')).toBeInTheDocument();
      // Badge should show Not Ready
      const badges = screen.getAllByText('Blocked');
      expect(badges.length).toBeGreaterThanOrEqual(1);
      // Primary export action should NOT be visible
      expect(screen.queryByTestId('export-primary-action')).not.toBeInTheDocument();
      // Export Actions card must NOT render when blocked (no theater buttons)
      expect(screen.queryByTestId('export-actions')).not.toBeInTheDocument();
      expect(screen.queryByRole('button', { name: /show blocked export actions/i })).not.toBeInTheDocument();
    });

    it('export action buttons use normalized user-facing labels, not raw backend labels', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        active_checkpoint_id: 'ACTIVE-CP-001',
        export_actions: [
          {
            scope: 'release',
            label: 'Export Release',
            description: 'Full release export',
            checkpoint_id: null,
            artifact_id: null,
            available: true,
          },
          {
            scope: 'project',
            label: 'Export Project',
            description: 'Project export',
            checkpoint_id: 'EXPLICIT-CP-002',
            artifact_id: null,
            available: true,
          },
        ],
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      // Normalized labels must appear; raw backend labels must not
      await waitFor(() => {
        expect(screen.getByTestId('export-actions')).toBeInTheDocument();
      });
      // Both buttons use normalized labels (one may also appear as primary action)
      const manuscriptBtns = screen.getAllByRole('button', { name: 'Export Manuscript' });
      expect(manuscriptBtns.length).toBeGreaterThanOrEqual(1);
      const packageBtns = screen.getAllByRole('button', { name: 'Export Project Package' });
      expect(packageBtns.length).toBeGreaterThanOrEqual(1);
      // Raw backend labels must never surface
      expect(screen.queryByText('Export Release')).not.toBeInTheDocument();
      expect(screen.queryByText('Export Project')).not.toBeInTheDocument();
    });

    it('governance blocking conditions appear as blockers, not warnings', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: true,
          export_ready: true,
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
        ready: false,
        blocking_reasons: ['Impact report SPEC-001 unresolved'],
      } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({ release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] } }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({ release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] } }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      // Must appear in blockers section, NOT warnings
      expect(await screen.findByTestId('export-unblock-primary')).toBeInTheDocument();
      expect(screen.getByText('Story plan conflicts')).toBeInTheDocument();
      // The page should not say Ready when governance blocks
      const notReadyBadges = screen.getAllByText('Blocked');
      expect(notReadyBadges.length).toBeGreaterThanOrEqual(1);
    });

    it('keeps governance blockers visible when release blockers also exist', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: false,
          export_ready: false,
          blockers: [],
          export_blockers: [],
          release_state: {
            ready: false,
            approved_count: 1,
            total_count: 3,
            blockers: ['2 chapters not yet approved'],
          },
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
        ready: false,
        blocking_reasons: ['Impact report SPEC-999 unresolved'],
      } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 1,
          total_count: 3,
          blockers: ['2 chapters not yet approved'],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      const unblock = await screen.findByTestId('export-unblock-primary');
      expect(unblock).toBeInTheDocument();
      expect(screen.getByTestId('blocker-resolve-governance')).toHaveAttribute('href', `/blueprint?project_id=${PROJECT_ID}`);
      expect(screen.getByTestId('blocker-resolve-chapter_approval')).toHaveAttribute('href', `/workstation?project_id=${PROJECT_ID}`);
    });

    it('shows Ready and primary export action when all checks pass', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph() as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      await waitFor(() => {
        const readyBadges = screen.getAllByText('Ready');
        expect(readyBadges.length).toBeGreaterThanOrEqual(1);
      });
      // Primary export button should be visible
      expect(screen.getByTestId('export-primary-action')).toBeInTheDocument();
      expect(screen.getByTestId('export-primary-action')).not.toBeDisabled();
      // No blockers section
      expect(screen.queryByTestId('export-unblock-primary')).not.toBeInTheDocument();
    });

    it('editorial-only warnings do not masquerade as blockers', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({ has_editorial_issues: true }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph() as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      await waitFor(() => {
        const readyBadges = screen.getAllByText('Ready');
        expect(readyBadges.length).toBeGreaterThanOrEqual(1);
      });
      // Warnings section visible
      expect(screen.getByTestId('export-warnings')).toBeInTheDocument();
      // But no blockers
      expect(screen.queryByTestId('export-unblock-primary')).not.toBeInTheDocument();
      // Export action still available
      expect(screen.getByTestId('export-primary-action')).not.toBeDisabled();
    });

    it('shows a graceful next-step state when there are no drafted chapters yet', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: false,
          export_ready: false,
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 0,
          total_count: 0,
          blockers: [],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        packets: [],
        release_state: {
          ready: false,
          approved_count: 0,
          total_count: 0,
          blockers: [],
        },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      expect(await screen.findByTestId('export-not-meaningful')).toBeInTheDocument();
      expect(screen.getByText('Continue in Writing Studio')).toBeInTheDocument();
      expect(screen.queryByTestId('export-primary-action')).not.toBeInTheDocument();
      expect(screen.queryByText('Export Manuscript')).not.toBeInTheDocument();
      expect(screen.queryByText('Export Project Package')).not.toBeInTheDocument();
    });

    it('shows "Not Ready Yet" (not "Blocked") when progress is simply incomplete', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: false,
          export_ready: false,
          blockers: [],
          export_blockers: [],
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 0,
          total_count: 1,
          blockers: [],
          chapter_clearance: [{ chapter_number: 1, queue_state: 'planned', packet_id: 'PKT-1', provenance_complete: false, blockers: [] }],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        packets: [{
          artifact_id: 'ART-CH-1',
          packet_id: 'PKT-1',
          chapter_id: 'CH-1',
          chapter_number: 1,
          title: 'Chapter 1',
          queue_state: 'planned',
          approval_status: 'pending',
          spec_id: 'SPEC-001',
          spec_revision_id: 'SPEC-REV-1',
          planning_row_id: 'PLAN-1',
          planning_snapshot: {},
          trace_metadata: {},
          manuscript_html: '',
          manuscript_revision_ids: [],
          continuity_proposals: [],
          qa_gate_results: [],
          revision_tasks: [],
          revision_lane_summary: [],
          blocking_reasons: [],
          regeneration_budget: 3,
          regeneration_used: 0,
          state_history: [],
          checkpoint_id: 'CP-001',
          release_ready: false,
          release_blockers: [],
        }],
        release_state: {
          ready: false,
          approved_count: 0,
          total_count: 1,
          blockers: [],
        },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      await waitFor(() => {
        expect(screen.getAllByText('Not Ready Yet').length).toBeGreaterThanOrEqual(1);
      });
      expect(screen.queryByText('Blocked')).not.toBeInTheDocument();
    });

    it('treats planned-only chapter records as not meaningful for export actions', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(
        defaultHandoff({
          is_export_ready: true,
          export_ready: true,
        }),
      );
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 0,
          total_count: 2,
          blockers: [],
          chapter_clearance: [
            { chapter_number: 1, queue_state: 'planned', packet_id: 'PKT-1', provenance_complete: false, blockers: [] },
            { chapter_number: 2, queue_state: 'planned', packet_id: 'PKT-2', provenance_complete: false, blockers: [] },
          ],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        packets: [
          {
            artifact_id: 'ART-CH-1',
            packet_id: 'PKT-1',
            chapter_id: 'CH-1',
            chapter_number: 1,
            title: 'Chapter 1',
            queue_state: 'planned',
            approval_status: 'pending',
            spec_id: 'SPEC-001',
            spec_revision_id: 'SPEC-REV-1',
            planning_row_id: 'PLAN-1',
            planning_snapshot: {},
            trace_metadata: {},
            manuscript_html: '',
            manuscript_revision_ids: [],
            continuity_proposals: [],
            qa_gate_results: [],
            revision_tasks: [],
            revision_lane_summary: [],
            blocking_reasons: [],
            regeneration_budget: 3,
            regeneration_used: 0,
            state_history: [],
            checkpoint_id: 'CP-001',
            release_ready: false,
            release_blockers: [],
          },
        ],
        release_state: {
          ready: false,
          approved_count: 0,
          total_count: 2,
          blockers: [],
        },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      expect(await screen.findByTestId('export-not-meaningful')).toBeInTheDocument();
      expect(screen.queryByText('Export Manuscript')).not.toBeInTheDocument();
      expect(screen.queryByText('Export Project Package')).not.toBeInTheDocument();
    });

    it('keeps every export action paused when exportAllowed is false despite meaningful chapter progress', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff({
        is_export_ready: false,
        export_ready: false,
        recommended_surfaces: [
          {
            surface: 'workflow',
            label: 'Workflow',
            reason: 'Finish the remaining export readiness checks.',
            priority: 1,
            params: {},
          },
        ],
      }));
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 2,
          total_count: 3,
          blockers: [],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: {
          ready: false,
          approved_count: 2,
          total_count: 3,
          blockers: [],
        },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      expect(await screen.findByTestId('export-awaiting-gate')).toBeInTheDocument();
      expect(screen.getAllByText('Not Ready Yet').length).toBeGreaterThanOrEqual(1);
      expect(screen.queryByTestId('export-primary-action')).not.toBeInTheDocument();

      // Export Actions card must not render when actionsMode is 'disabled' — no theater buttons
      expect(screen.queryByTestId('export-actions')).not.toBeInTheDocument();
      expect(screen.queryByRole('button', { name: /show paused export actions/i })).not.toBeInTheDocument();
      expect(screen.queryByRole('button', { name: /show blocked export actions/i })).not.toBeInTheDocument();
    });

    it('shows a truthful unavailable state when chapter packets cannot be loaded', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: null,
      }) as never);
      vi.mocked(getChapterPackets).mockRejectedValue(new Error('chapter packets unavailable'));

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      expect(await screen.findByTestId('export-progress-unavailable')).toBeInTheDocument();
      expect(screen.getByText(/couldn.?t load chapter readiness data/i)).toBeInTheDocument();
      expect(screen.getAllByRole('button', { name: 'Retry chapter readiness' })).toHaveLength(2);
      expect(screen.queryByTestId('export-progress-loading')).not.toBeInTheDocument();
      expect(screen.queryByTestId('export-primary-action')).not.toBeInTheDocument();
      expect(screen.getByText('Chapter readiness data is unavailable')).toBeInTheDocument();
      expect(screen.queryByText('Export Manuscript')).not.toBeInTheDocument();
    });

    it('keeps loading and unavailable fallback states distinct while chapter progress is still loading', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: null,
      }) as never);
      let resolvePackets!: (value: unknown) => void;
      vi.mocked(getChapterPackets).mockImplementation(
        () => new Promise((resolve) => {
          resolvePackets = resolve as (value: unknown) => void;
        }) as ReturnType<typeof getChapterPackets>,
      );

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      expect(await screen.findByTestId('export-progress-loading')).toBeInTheDocument();
      expect(screen.getByText(/still checking chapter readiness/i)).toBeInTheDocument();
      expect(screen.getByText('Checking chapter readiness')).toBeInTheDocument();
      expect(screen.queryByTestId('export-progress-unavailable')).not.toBeInTheDocument();
      expect(screen.queryByRole('button', { name: 'Retry chapter readiness' })).not.toBeInTheDocument();
      expect(screen.queryByTestId('export-primary-action')).not.toBeInTheDocument();
      expect(screen.queryByText('Export Manuscript')).not.toBeInTheDocument();
      resolvePackets(defaultPackets({
        release_state: null,
      }));
    });

    it('routes release-summary next step to Blueprint for governance blockers', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff({
        is_export_ready: false,
        export_ready: false,
      }));
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
        ready: false,
        blocking_reasons: ['Impact report SPEC-001 unresolved'],
      } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 1,
          total_count: 3,
          blockers: ['Impact report SPEC-001 unresolved'],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      const nextStepLink = await screen.findByRole('link', { name: 'Open Blueprint' });
      expect(nextStepLink).toHaveAttribute('href', `/blueprint?project_id=${PROJECT_ID}`);
    });

    it('routes release-summary next step to Writing Studio for chapter approval blockers', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff({
        is_export_ready: false,
        export_ready: false,
      }));
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
        ready: true,
        blocking_reasons: [],
      } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 1,
          total_count: 3,
          blockers: ['2 chapters not yet approved'],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      const nextStepLink = await screen.findByRole('link', { name: 'Open Writing Studio' });
      expect(nextStepLink).toHaveAttribute('href', `/workstation?project_id=${PROJECT_ID}`);
    });

    it('keeps mixed blockers truthful without contradictory export availability', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff({
        is_export_ready: true,
        export_ready: true,
        blockers: [{ type: 'export', message: 'Blueprint spec must be locked before export' }],
        export_blockers: ['Blueprint spec must be locked before export'],
      }));
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({
        ready: false,
        blocking_reasons: ['Impact report SPEC-001 unresolved'],
      } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: false,
          approved_count: 1,
          total_count: 3,
          blockers: ['2 chapters not yet approved'],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      expect(await screen.findByTestId('export-unblock-primary')).toBeInTheDocument();
      expect(screen.getAllByText('Blocked').length).toBeGreaterThanOrEqual(1);
      expect(screen.queryByText('Ready to Export')).not.toBeInTheDocument();
      expect(screen.queryByTestId('export-primary-action')).not.toBeInTheDocument();
      const nextStepLink = await screen.findByRole('link', { name: 'Open Blueprint' });
      expect(nextStepLink).toHaveAttribute('href', `/blueprint?project_id=${PROJECT_ID}`);
      expect(screen.queryByText('Export Manuscript')).not.toBeInTheDocument();
    });

    it('does not show a Ready verdict when canonical blocker truth is not ready, even if raw graph counts look complete', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff({
        is_export_ready: false,
        export_ready: false,
        blockers: [{ type: 'export', message: 'Blueprint spec must be locked before export' }],
        export_blockers: ['Blueprint spec must be locked before export'],
        release_state: {
          ready: false,
          approved_count: 1,
          total_count: 3,
          blockers: ['2 chapters not yet approved'],
        },
      }));
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: {
          ready: true,
          approved_count: 3,
          total_count: 3,
          blockers: [],
        },
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      expect(await screen.findByTestId('export-unblock-primary')).toBeInTheDocument();
      expect(screen.getAllByText('Blocked').length).toBeGreaterThanOrEqual(1);
      expect(screen.queryByText('Ready to Export')).not.toBeInTheDocument();
      expect(screen.getByText('Chapters Approved: 1/3')).toBeInTheDocument();
      expect(screen.queryByText('Chapters Approved: 3/3')).not.toBeInTheDocument();
    });

    it('keeps verdict and chapter metrics reconciled when release state is missing from handoff/graph', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff({
        is_export_ready: true,
        export_ready: true,
        release_state: null,
      }));
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
        release_state: null,
      }) as never);
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        packets: [
          {
            artifact_id: 'ART-CH-1',
            packet_id: 'PKT-1',
            chapter_id: 'CH-1',
            chapter_number: 1,
            title: 'Chapter 1',
            queue_state: 'drafting',
            approval_status: 'pending',
            spec_id: 'SPEC-001',
            spec_revision_id: 'SPEC-REV-1',
            planning_row_id: 'PLAN-1',
            planning_snapshot: {},
            trace_metadata: {},
            manuscript_html: '<p>Draft content</p>',
            manuscript_revision_ids: [],
            continuity_proposals: [],
            qa_gate_results: [],
            revision_tasks: [],
            revision_lane_summary: [],
            blocking_reasons: [],
            regeneration_budget: 3,
            regeneration_used: 0,
            state_history: [],
            checkpoint_id: 'CP-001',
            release_ready: false,
            release_blockers: [],
          },
        ],
        release_state: null,
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      expect(await screen.findByTestId('export-not-meaningful')).toBeInTheDocument();
      expect(screen.getAllByText('Not Ready Yet').length).toBeGreaterThanOrEqual(1);
      expect(screen.getByText('Chapters Approved: 0/1')).toBeInTheDocument();
      expect(screen.queryByTestId('export-progress-unavailable')).not.toBeInTheDocument();
      expect(screen.queryByTestId('export-primary-action')).not.toBeInTheDocument();
      expect(screen.queryByText('Export Release')).not.toBeInTheDocument();
    });
  });

  describe('Export action checkpoint behavior', () => {
    it('uses active_checkpoint_id when action has no explicit checkpoint', async () => {
      // The graph has active_checkpoint_id = 'ACTIVE-CP-001'
      // The release action has checkpoint_id = null
      // Should resolve to ACTIVE-CP-001, NOT checkpoint_states[0]
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(
        defaultGraph({
          active_checkpoint_id: 'ACTIVE-CP-001',
          checkpoint_states: [
            {
              checkpoint_id: 'FIRST-CP-000',
              label: 'First',
              summary: 'First checkpoint',
              default_behavior: 'none',
              artifact_ids: [],
              default_artifact_id: null,
              lock_status: 'unlocked',
              stage_status: 'ready',
            },
          ],
          export_actions: [
            {
              scope: 'release',
              label: 'Export Release',
              description: 'Full release export',
              checkpoint_id: null,
              artifact_id: null,
              available: true,
            },
          ],
        }) as never,
      );
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      // The export action buttons should be present (may appear in primary CTA and/or actions card)
      await waitFor(() => {
        expect(screen.getAllByText('Export Manuscript').length).toBeGreaterThanOrEqual(1);
      });
      // The export actions card button should not be disabled (because activeCheckpointId exists)
      const actionsCard = screen.getByTestId('export-actions');
      const actionBtn = actionsCard.querySelector('button');
      expect(actionBtn).not.toBeNull();
      expect(actionBtn).not.toBeDisabled();
    });

    it('respects explicit checkpoint_id on actions', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(
        defaultGraph({
          active_checkpoint_id: null,
          export_actions: [
            {
              scope: 'project',
              label: 'Export Full Project',
              description: 'Project export',
              checkpoint_id: 'EXPLICIT-CP-002',
              artifact_id: null,
              available: true,
            },
          ],
        }) as never,
      );
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      // Wait for the export actions section to load
      await waitFor(() => {
        expect(screen.getByTestId('export-actions')).toBeInTheDocument();
      });
      // The action button should appear with its normalized label
      await waitFor(() => {
        expect(screen.getAllByText('Export Project Package').length).toBeGreaterThanOrEqual(1);
      });
      // Button enabled because explicit checkpoint exists
      const actionsCard2 = screen.getByTestId('export-actions');
      const projectBtn = actionsCard2.querySelector('button');
      expect(projectBtn).not.toBeNull();
      expect(projectBtn).not.toBeDisabled();
    });

    it('marks export actions unavailable when no checkpoint resolves', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(
        defaultGraph({
          active_checkpoint_id: null,
          export_actions: [
            {
              scope: 'release',
              label: 'Export Release',
              description: 'No checkpoint',
              checkpoint_id: null,
              artifact_id: null,
              available: true,
            },
          ],
        }) as never,
      );
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      await waitFor(() => {
        expect(screen.getByTestId('export-actions-unavailable')).toBeInTheDocument();
      });
      const actionsCard = screen.getByTestId('export-actions');
      expect(actionsCard.querySelector('button')).toBeNull();
    });
  });

  describe('Primary export CTA — never dead', () => {
    it('does NOT render a primary CTA when only artifact and checkpoint actions exist', async () => {
      // This is the dead-button regression: export_actions exist but none is release or project.
      // The primary CTA must not render at all.
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(
        defaultGraph({
          active_checkpoint_id: 'ACTIVE-CP-001',
          export_actions: [
            {
              scope: 'artifact',
              label: 'Export Artifact',
              description: 'Artifact export',
              checkpoint_id: null,
              artifact_id: 'ART-001',
              available: true,
            },
            {
              scope: 'checkpoint',
              label: 'Export Checkpoint',
              description: 'Checkpoint export',
              checkpoint_id: 'CP-001',
              artifact_id: null,
              available: true,
            },
          ],
        }) as never,
      );
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      // Wait for export actions to load
      await waitFor(() => {
        expect(screen.getByText('Export Document')).toBeInTheDocument();
      });
      // Primary CTA must NOT be present — there is no release or project action
      expect(screen.queryByTestId('export-primary-action')).not.toBeInTheDocument();
      // The non-primary action buttons are still present
      expect(screen.getByText('Export Document')).toBeInTheDocument();
      expect(screen.getByText('Export at Checkpoint')).toBeInTheDocument();
    });

    it('renders primary CTA when a release action exists', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(
        defaultGraph({
          active_checkpoint_id: 'ACTIVE-CP-001',
          export_actions: [
            {
              scope: 'release',
              label: 'Export Release',
              description: 'Full release export',
              checkpoint_id: null,
              artifact_id: null,
              available: true,
            },
          ],
        }) as never,
      );
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      await waitFor(() => {
        expect(screen.getByTestId('export-primary-action')).toBeInTheDocument();
      });
      expect(screen.getByTestId('export-primary-action')).not.toBeDisabled();
    });

    it('renders primary CTA when a project action exists (no release action)', async () => {
      vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
      vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
      vi.mocked(getWorkstationGraph).mockResolvedValue(
        defaultGraph({
          active_checkpoint_id: 'ACTIVE-CP-001',
          export_actions: [
            // No release action — only project
            {
              scope: 'project',
              label: 'Export Project',
              description: 'Project scope export',
              checkpoint_id: null,
              artifact_id: null,
              available: true,
            },
          ],
        }) as never,
      );
      vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
        release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
      }) as never);

      renderWithProviders(
        <Routes>
          <Route path="/export" element={<ExportPage />} />
        </Routes>,
        ['/export'],
        { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
      );

      await waitFor(() => {
        expect(screen.getByTestId('export-primary-action')).toBeInTheDocument();
      });
      expect(screen.getByTestId('export-primary-action')).not.toBeDisabled();
    });
  });
});

// ===========================================================================
// INTEGRATION TESTS: Dashboard governed progress
// ===========================================================================

describe('Dashboard governed progress', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    seedExportContext();
  });

  it('reflects governed chapter packet state for Drafting progress, not raw artifact counts', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(
      defaultHandoff({
        spec_locked: true,
        planning_ready: true,
        qa_passed: false,
        revision_applied: false,
        is_export_ready: false,
      }),
    );
    vi.mocked(getRuns).mockResolvedValue({ runs: [{ checkpoint_id: 'RUN-001', status: 'completed', project_id: PROJECT_ID, created_at: '2026-01-01T00:00:00Z' }] } as never);
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        { artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', project_id: PROJECT_ID, checkpoint_id: 'RUN-001', producer_step: 'spec', project_ids: [PROJECT_ID], run_ids: ['RUN-001'], revision_id: 'SPEC-001', revision_count: 1, updated_at: '2026-01-01T00:00:00Z', updated_by: 'test' },
      ],
    } as never);
    // No chapter_draft artifacts — but packets show drafting progress
    vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
    );

    // Wait for dashboard to load
    await waitFor(() => {
      expect(screen.getByRole('heading', { name: 'Project Overview' })).toBeInTheDocument();
    });

    // Drafting should be done because packets have at least one non-planned chapter
    await waitFor(() => {
      const draftingStage = screen.getByText('Drafting');
      const stageParent = draftingStage.closest('li');
      // Completed stage now shows a "Done" status badge.
      expect(stageParent?.textContent).toContain('Done');
    });
  });

  it('shows chapters drafted count from packets, not artifact count', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
    vi.mocked(getRuns).mockResolvedValue({ runs: [{ checkpoint_id: 'RUN-001', status: 'completed', project_id: PROJECT_ID, created_at: '2026-01-01T00:00:00Z' }] } as never);
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        { artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', project_id: PROJECT_ID, checkpoint_id: 'RUN-001', producer_step: 'spec', project_ids: [PROJECT_ID], run_ids: ['RUN-001'], revision_id: 'SPEC-001', revision_count: 1, updated_at: '2026-01-01T00:00:00Z', updated_by: 'test' },
      ],
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
    );

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: 'Project Overview' })).toBeInTheDocument();
    });

    // Should show packet-based count: 2 drafted out of 3 total (ch1 = approved, ch2 = drafting, ch3 = planned)
    await waitFor(() => {
      expect(screen.getByTestId('chapters-drafted-count')).toHaveTextContent('2/3');
    });
  });

  it('shows approved count from packet release state', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
    vi.mocked(getRuns).mockResolvedValue({ runs: [{ checkpoint_id: 'RUN-001', status: 'completed', project_id: PROJECT_ID, created_at: '2026-01-01T00:00:00Z' }] } as never);
    vi.mocked(getArtifacts).mockResolvedValue({
      artifacts: [
        { artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'locked', project_id: PROJECT_ID, checkpoint_id: 'RUN-001', producer_step: 'spec', project_ids: [PROJECT_ID], run_ids: ['RUN-001'], revision_id: 'SPEC-001', revision_count: 1, updated_at: '2026-01-01T00:00:00Z', updated_by: 'test' },
      ],
    } as never);
    vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

    renderWithProviders(
      <Routes>
        <Route path="/dashboard" element={<DashboardPage />} />
      </Routes>,
      ['/dashboard'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
    );

    await waitFor(() => {
      expect(screen.getByRole('heading', { name: 'Project Overview' })).toBeInTheDocument();
    });

    // Release state has approved_count=1
    await waitFor(() => {
      expect(screen.getByTestId('chapters-approved-count')).toHaveTextContent('1');
    });
  });
});

// ===========================================================================
// REGRESSION TESTS: No regressions to existing surfaces
// ===========================================================================

describe('No-regression checks', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    seedExportContext();
  });

  it('keeps readiness honest when graph has no runnable export actions', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
    vi.mocked(getWorkstationGraph).mockResolvedValue(
      defaultGraph({ export_actions: [], release_state: null }) as never,
    );
    vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
      release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
    }) as never);

    renderWithProviders(
      <Routes>
        <Route path="/export" element={<ExportPage />} />
      </Routes>,
      ['/export'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
    );

    expect(await screen.findByRole('heading', { name: 'Export' })).toBeInTheDocument();
    expect(screen.getByTestId('export-actions-unavailable')).toBeInTheDocument();
    expect(screen.getByText(/Readiness checks passed, but export actions are unavailable/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Export actions are unavailable/i).length).toBeGreaterThan(0);
    expect(screen.queryByText('Ready to Export')).not.toBeInTheDocument();
  });

  it('ExportPage keeps a single writer-facing readiness model without internal disclosures', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
    vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph() as never);
    vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
      release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
    }) as never);

    renderWithProviders(
      <Routes>
        <Route path="/export" element={<ExportPage />} />
      </Routes>,
      ['/export'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
    );

    expect(await screen.findByRole('heading', { name: 'Export' })).toBeInTheDocument();
    expect(screen.queryByText('Technical readiness details (internal)')).not.toBeInTheDocument();
    expect(screen.queryByText('Release readiness summary')).not.toBeInTheDocument();
  });

  it('uses writer-facing blocked summary language and export verdict header', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff({
      export_blockers: ['Blueprint spec must be locked', '2 chapters not yet approved'],
      blockers: [
        { type: 'export', message: 'Blueprint spec must be locked' },
        { type: 'export', message: '2 chapters not yet approved' },
      ],
      is_export_ready: false,
      export_ready: false,
      release_state: {
        ready: false,
        approved_count: 1,
        total_count: 3,
        blockers: ['2 chapters not yet approved'],
      },
    }));
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: false, blocking_reasons: ['Blueprint spec must be locked'] } as never);
    vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
      release_state: {
        ready: false,
        approved_count: 1,
        total_count: 3,
        blockers: ['2 chapters not yet approved'],
        provenance_complete: false,
      },
    }) as never);
    vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets() as never);

    renderWithProviders(
      <Routes>
        <Route path="/export" element={<ExportPage />} />
      </Routes>,
      ['/export'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
    );

    expect(await screen.findByRole('heading', { name: 'Export' })).toBeInTheDocument();
    expect(screen.getByText('Export status')).toBeInTheDocument();
    expect(screen.getByText('What is blocking export')).toBeInTheDocument();
    expect(screen.getAllByText(/story plan conflict is still blocking export/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/chapter still needs drafting or approval/i).length).toBeGreaterThan(0);
    expect(screen.queryByText('Ready to Export')).not.toBeInTheDocument();
    expect(screen.queryByText('Release Readiness')).not.toBeInTheDocument();
  });

  it('keeps mixed readiness states on one writer-facing verdict without mismatch disclosures', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff({
      export_blockers: ['Editorial review has unresolved findings'],
      blockers: [{ type: 'export', message: 'Editorial review has unresolved findings' }],
      is_export_ready: false,
      export_ready: false,
      release_state: {
        ready: true,
        approved_count: 3,
        total_count: 3,
        blockers: [],
      },
    }));
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
    vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph({
      release_state: {
        ready: true,
        approved_count: 3,
        total_count: 3,
        blockers: [],
        provenance_complete: true,
      },
    }) as never);
    vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
      release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
    }) as never);

    renderWithProviders(
      <Routes>
        <Route path="/export" element={<ExportPage />} />
      </Routes>,
      ['/export'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
    );

    expect(await screen.findByRole('heading', { name: 'Export' })).toBeInTheDocument();
    expect(screen.queryByText('Why this verdict may differ from internal release signals')).not.toBeInTheDocument();
    expect(screen.queryByTestId('export-layered-status-note')).not.toBeInTheDocument();
    expect(screen.getAllByText('Blocked').length).toBeGreaterThanOrEqual(1);
  });

  it('does not render internal technical readiness framing on Export', async () => {
    vi.mocked(getProjectHandoffState).mockResolvedValue(defaultHandoff());
    vi.mocked(getGovernanceExportReadiness).mockResolvedValue({ ready: true, blocking_reasons: [] } as never);
    vi.mocked(getWorkstationGraph).mockResolvedValue(defaultGraph() as never);
    vi.mocked(getChapterPackets).mockResolvedValue(defaultPackets({
      release_state: { ready: true, approved_count: 3, total_count: 3, blockers: [] },
    }) as never);

    renderWithProviders(
      <Routes>
        <Route path="/export" element={<ExportPage />} />
      </Routes>,
      ['/export'],
      { project: { ...DEFAULT_TEST_PROJECT, project_id: PROJECT_ID, title: PROJECT_TITLE } },
    );

    expect(await screen.findByRole('heading', { name: 'Export' })).toBeInTheDocument();
    expect(screen.getByText('Export status')).toBeInTheDocument();
    expect(screen.queryByText('Technical readiness details (internal)')).not.toBeInTheDocument();
    expect(screen.queryByText('Release readiness summary')).not.toBeInTheDocument();
  });

  it('ExportPage shows project context gate when no project', async () => {
    renderWithProviders(
      <Routes>
        <Route path="/export" element={<ExportPage />} />
      </Routes>,
      ['/export'],
      { project: null },
    );

    expect(
      await screen.findByText('Choose a project to continue in Export.'),
    ).toBeInTheDocument();
  });
});
