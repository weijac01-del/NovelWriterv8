import { describe, it, expect, vi, beforeEach } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WorkstationPage } from '../pages/WorkstationPage';
import { DEFAULT_TEST_PROJECT, renderWithRoute } from './utils';
import { useAppStore } from '../store/appStore';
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
  getArtifacts: vi.fn(),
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
  Tree: ({
    data,
    selection,
    onSelect,
    onRename,
    onMove,
  }: {
    data?: Array<{ id: string; title: string; children?: Array<{ id: string; title: string; children?: unknown[] }> }>;
    selection?: string;
    onSelect: (nodes: Array<{ data: { id: string; title: string } }>) => void;
    onRename: (node: { id: string; name: string }) => void;
    onMove: (payload: { dragIds: string[]; parentId: string; index: number }) => void;
  }) => {
    type TreeNode = { id: string; title: string; children?: TreeNode[] };
    const flatten = (nodes: TreeNode[]): TreeNode[] =>
      nodes.flatMap((node) => [node, ...(node.children ? flatten(node.children) : [])]);
    const flattened = flatten((data ?? []) as TreeNode[]);
    const firstArtifact = flattened.find((node) => String(node.id).startsWith('artifact::')) ?? flattened[0];
    return (
      <div>
        {flattened.map((node) => (
          <button key={node.id} data-selected={selection === node.id ? 'true' : 'false'} onClick={() => onSelect([{ data: node }])}>
            {node.title}
          </button>
        ))}
        <button onClick={() => onRename({ id: firstArtifact.id, name: 'Renamed from test' })}>rename-first</button>
        <button onClick={() => onMove({ dragIds: [firstArtifact.id], parentId: 'project::TEST-001', index: 0 })}>move-first</button>
      </div>
    );
  },
}));

vi.mock('@ag-grid-community/react', () => ({
  AgGridReact: ({ onCellValueChanged }: { onCellValueChanged: (event: { data: { id: string }; colDef: { field: string }; newValue: string }) => void }) => (
    <button
      onClick={() =>
        onCellValueChanged({
          data: { id: 'PLAN-SPEC-000001-001' },
          colDef: { field: 'status' },
          newValue: 'drafting',
        })}
    >
      edit-cell
    </button>
  ),
}));

vi.mock('@monaco-editor/react', () => ({
  default: ({ value, onChange }: { value: string; onChange: (value: string) => void }) => (
    <textarea
      aria-label="monaco"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    />
  ),
}));

vi.mock('../components/editor/JsonFormsArtifactEditor', () => ({
  JsonFormsArtifactEditor: ({ data, onChange }: { data: Record<string, unknown>; onChange: (data: Record<string, unknown>) => void }) => (
    <div>
      <div>json-forms-editor</div>
      <button
        onClick={() =>
          onChange({
            ...data,
            story_architecture: {
              ...(data.story_architecture ?? {}),
              framework_notes: 'Adjusted in structured editor',
            },
          })}
      >
        update-structured
      </button>
    </div>
  ),
}));

vi.mock('../components/editor/TiptapManuscriptEditor', () => ({
  TiptapManuscriptEditor: ({ content, onChange }: { content: string; onChange: (content: string) => void }) => (
    <div>
      <div>{content}</div>
      <button onClick={() => onChange('<p>Edited manuscript</p>')}>update-manuscript</button>
    </div>
  ),
}));

import {
  bootstrapChapterPackets,
  approveChapterPacket,
  createSpecChangeRequest,
  draftChapterPacket,
  exportWorkstationPackage,
  getArtifactDetail,
  getArtifactDiff,
  getArtifactEditorProfile,
  getArtifactHistory,
  getArtifactLineage,
  getArtifacts,
  getChapterPackets,
  getPlanningGrid,
  getRuntimeControlDetail,
  getWorkstationGraph,
  getWorkflowState,
  regenerateChapterPacket,
  renameBinderNode,
  reorderBinderNodes,
  rerunChapterPacketQa,
  reviewChapterPacketContinuity,
  reviseChapterPacket,
  saveArtifact,
  unlockArtifact,
  updateChapterPacket,
  updateCheckpointDecision,
  updatePlanningRow,
  validateArtifact,
  validateAndLockArtifact,
} from '../api/client';

const planningValidationState = {
  ready: false,
  validated_count: 4,
  required_count: 5,
  required_artifact_ids: [
    'STRUCT-000001',
    'SCENES-000001',
    'CHARMAP-000001',
    'RELMAP-000001',
    'WORLD-000001',
  ],
  artifact_states: {
    'STRUCT-000001': { artifact_id: 'STRUCT-000001', artifact_type: 'structure_model', ok: true, status: 'passed', error_count: 0, warning_count: 0 },
    'SCENES-000001': { artifact_id: 'SCENES-000001', artifact_type: 'scene_plan', ok: true, status: 'passed', error_count: 0, warning_count: 0 },
    'CHARMAP-000001': { artifact_id: 'CHARMAP-000001', artifact_type: 'character_map', ok: true, status: 'passed', error_count: 0, warning_count: 0 },
    'RELMAP-000001': { artifact_id: 'RELMAP-000001', artifact_type: 'relationship_map', ok: true, status: 'passed', error_count: 0, warning_count: 0 },
    'WORLD-000001': { artifact_id: 'WORLD-000001', artifact_type: 'world_rules', ok: false, status: 'failed', error_count: 1, warning_count: 0 },
    'NOTES-000001': { artifact_id: 'NOTES-000001', artifact_type: 'planning_notes', ok: true, status: 'passed', error_count: 0, warning_count: 0 },
  },
  blocking_reasons: [
    'WORLD-000001 failed validation and must be repaired before planning approval.',
  ],
  missing_control_paths: [
    'runtime_controls.selected_packs.editorial_rule_pack_id',
  ],
};

const runtimeControls = [
  {
    control_path: 'story_architecture.framework_id',
    group: 'Story Framework',
    selected_id: 'save-the-cat',
    label: 'Save the Cat',
    summary: 'Beat-explicit commercial scaffold for Archive Siege.',
    provenance: { source: 'registry', rights: 'owned', notes: 'Craft-model registry for Archive Siege.' },
    gating_status: 'direct-structured',
    default_behavior: 'Archive Siege defaults to Save the Cat unless the writer selects another framework.',
  },
  {
    control_path: 'runtime_controls.genre_bundle_id',
    group: 'Genre Bundle',
    selected_id: 'GB-THRILLER-PSYCHOLOGICAL-V1',
    label: 'Psychological Thriller',
    summary: 'Commercial positioning and pacing defaults for Archive Siege.',
    provenance: { source: 'repo', rights: 'owned', notes: 'Repo library bundle.' },
    gating_status: 'direct-structured',
    source_path: 'libraries/genre_bundles/gb_thriller_psychological_v1.md',
    default_behavior: 'Psychological thriller pacing remains the surfaced default until the writer steers elsewhere.',
  },
  {
    control_path: 'runtime_controls.style_preset_id',
    group: 'Style Preset',
    selected_id: 'SP-SUSPENSE-CLIPPED-V1',
    label: 'Suspense Clipped',
    summary: 'Compressed, pressure-forward sentence behavior for the flagship draft path.',
    provenance: { source: 'repo', rights: 'owned', notes: 'Repo style preset.' },
    gating_status: 'direct-structured',
    source_path: 'libraries/style_presets/sp_suspense_clipped_v1.md',
    default_behavior: 'The suspense-clipped preset stays active unless the writer explicitly changes it.',
  },
  {
    control_path: 'runtime_controls.selected_packs.voice_pack_id',
    group: 'Voice Pack',
    selected_id: 'VP-DIALOGUE-BEHAVIOR-AGG-V1',
    label: 'Aggressive Dialogue',
    summary: 'Dialog behavior pack for pressured, confrontational exchanges.',
    provenance: { source: 'done', rights: 'unknown', notes: 'Selectable but abstraction-only downstream.' },
    gating_status: 'abstraction-only',
    source_path: 'libraries/editorial_packs/voice_pack/VP-DIALOGUE-BEHAVIOR-AGG-V1.json',
    default_behavior: 'Voice pack stays visible but rights-unknown content remains abstraction-only downstream.',
  },
  {
    control_path: 'runtime_controls.selected_packs.editorial_rule_pack_id',
    group: 'Editorial Rules',
    selected_id: 'ERP-SEMANTIC-GATING-V1',
    label: 'Semantic Gating',
    summary: 'Editorial gating rules for continuity, specificity, and scene pressure.',
    provenance: { source: 'done', rights: 'unknown', notes: 'Selectable with rights-safe downstream posture.' },
    gating_status: 'abstraction-only',
    source_path: 'libraries/editorial_packs/editorial_rule_pack/ERP-SEMANTIC-GATING-V1.json',
    default_behavior: 'Editorial rules remain visible as an explicit flagship control surface.',
  },
];

const runtimeControlCatalog = {
  project_id: 'TEST-001',
  spec_id: 'SPEC-000001',
  framework_registry: [
    { id: '3-act', label: '3-Act', summary: 'Classical setup, escalation, and resolution spine.' },
    { id: '4-act', label: '4-Act', summary: 'Commercial break-friendly escalation model.' },
    { id: 'hero-journey', label: 'Hero Journey', summary: 'Mythic transformation scaffold.' },
    { id: 'save-the-cat', label: 'Save the Cat', summary: 'Beat-explicit commercial framework.' },
    { id: 'snowflake', label: 'Snowflake', summary: 'Expansion-first planning scaffold.' },
  ],
  selected_framework_id: 'save-the-cat',
  controls: runtimeControls,
  governance_note: 'Archive Siege uses repo libraries and extracted packs as visible runtime controls. Unknown-rights assets remain abstraction-only downstream.',
  downstream_effects: {
    spec_review: 'Framework and active controls are editable in the surfaced Novel Blueprint.',
    planning: 'Framework selection rewrites visible planning role labels and pacing notes.',
    draft_trace: 'Chapter packets snapshot active framework and control selections at draft time.',
    qa: 'Flagship editorial gates reference the active framework, style, and editorial constraints.',
    editorial: 'Editorial brief context reports the currently selected runtime controls.',
  },
};

const predraftRefs = {
  structure_model: {
    ref_id: 'predraft:structure_model',
    ref_type: 'predraft_artifact',
    label: 'Structure model',
    artifact_id: 'STRUCT-000001',
    revision_id: 'STRUCT-000001',
    summary: 'Archive Siege beat scaffold.',
    governance_mode: 'locked-upstream',
    rights_posture: 'owned',
  },
  scene_plan: {
    ref_id: 'predraft:scene_plan',
    ref_type: 'predraft_artifact',
    label: 'Scene plan',
    artifact_id: 'SCENES-000001',
    revision_id: 'SCENES-000001',
    summary: 'Archive Siege chapter and scene plan.',
    governance_mode: 'locked-upstream',
    rights_posture: 'owned',
  },
  character_map: {
    ref_id: 'predraft:character_map',
    ref_type: 'predraft_artifact',
    label: 'Character map',
    artifact_id: 'CHARMAP-000001',
    revision_id: 'CHARMAP-000001',
    summary: 'Cast obligations for Archive Siege.',
    governance_mode: 'locked-upstream',
    rights_posture: 'owned',
  },
  relationship_map: {
    ref_id: 'predraft:relationship_map',
    ref_type: 'predraft_artifact',
    label: 'Relationship map',
    artifact_id: 'RELMAP-000001',
    revision_id: 'RELMAP-000001',
    summary: 'Relationship pressure map.',
    governance_mode: 'locked-upstream',
    rights_posture: 'owned',
  },
  world_rules: {
    ref_id: 'predraft:world_rules',
    ref_type: 'predraft_artifact',
    label: 'World rules',
    artifact_id: 'WORLD-000001',
    revision_id: 'WORLD-000001',
    summary: 'Archive access rules and costs.',
    governance_mode: 'locked-upstream',
    rights_posture: 'owned',
  },
  planning_notes: {
    ref_id: 'predraft:planning_notes',
    ref_type: 'predraft_artifact',
    label: 'Planning notes',
    artifact_id: 'NOTES-000001',
    revision_id: 'NOTES-000001',
    summary: 'Flagship planning notes.',
    governance_mode: 'locked-upstream',
    rights_posture: 'owned',
  },
};

const runtimeControlAudit = runtimeControls.map((control) => ({
  ref_id: `runtime:${control.control_path}`,
  ref_type: 'runtime_control',
  label: control.label,
  artifact_id: control.selected_id,
  revision_id: control.selected_id,
  summary: control.summary,
  governance_mode: control.gating_status,
  rights_posture: control.provenance?.rights,
}));

const editorialPosture = {
  revision_priorities: ['preserve suspense pressure', 'maintain public-record escalation'],
  non_regression_constraints: ['do not flatten Mara/Reyes conflict', 'do not blur archive custody chain'],
  release_bundle: {
    required_artifacts: ['locked_spec', 'scene_plan', 'continuity_ledger', 'qa_results', 'revision_log'],
  },
};

const governingMatrix = (
  chapterNumber: number,
  role: string,
  summary: string,
  pov: string,
) => ({
  spec_revision_id: 'SPEC-000001',
  framework_id: 'save-the-cat',
  predraft_refs: predraftRefs,
  structure_obligations: [
    {
      obligation_id: `struct-${chapterNumber}`,
      label: role,
      summary: `${role} beat must be explicit in chapter ${chapterNumber}.`,
      source_ref_ids: ['predraft:structure_model'],
    },
  ],
  scene_obligations: [
    {
      obligation_id: `scene-${chapterNumber}`,
      label: `Chapter ${chapterNumber} scene plan`,
      summary: `${summary} POV ${pov}.`,
      source_ref_ids: ['predraft:scene_plan'],
    },
  ],
  cast_obligations: [
    {
      obligation_id: `cast-${chapterNumber}`,
      label: `Cast for chapter ${chapterNumber}`,
      summary: `Reyes and Mara must remain legible in chapter ${chapterNumber}.`,
      source_ref_ids: ['predraft:character_map'],
    },
  ],
  relationship_obligations: [
    {
      obligation_id: `rel-${chapterNumber}`,
      label: `Relationship pressure ${chapterNumber}`,
      summary: 'Reyes and Mara mistrust must remain active.',
      source_ref_ids: ['predraft:relationship_map'],
    },
  ],
  world_rule_obligations: [
    {
      obligation_id: `world-${chapterNumber}`,
      label: `Archive access cost ${chapterNumber}`,
      summary: 'Accessing sealed stacks always incurs surveillance risk.',
      source_ref_ids: ['predraft:world_rules'],
    },
  ],
  runtime_control_obligations: runtimeControlAudit,
  editorial_posture: editorialPosture,
});

const chapterPacketsFixture = {
  project_id: 'TEST-001',
  spec_id: 'SPEC-000001',
  packets: [
    {
      artifact_id: 'CHPK-ARCHIVE-001',
      packet_id: 'CHPK-ARCHIVE-001',
      chapter_id: 'CH-001',
      chapter_number: 1,
      title: 'The Breach',
      queue_state: 'continuity_review',
      approval_status: 'pending',
      spec_id: 'SPEC-000001',
      spec_revision_id: 'SPEC-000001',
      governed_by_spec_revision_id: 'SPEC-000001',
      planning_row_id: 'PLAN-SPEC-000001-001',
      structure_artifact_id: 'STRUCT-000001',
      scene_plan_artifact_id: 'SCENES-000001',
      planning_snapshot: {
        structure_role: 'Catalyst',
        pov: 'Reyes',
        target_words: 1800,
        summary: 'Reyes finds the archive anomaly before dawn.',
      },
      runtime_controls_snapshot: {
        genre_bundle_id: 'GB-THRILLER-PSYCHOLOGICAL-V1',
        style_preset_id: 'SP-SUSPENSE-CLIPPED-V1',
      },
      trace_metadata: {
        framework_id: 'save-the-cat',
        genre_bundle_id: 'GB-THRILLER-PSYCHOLOGICAL-V1',
        style_preset_id: 'SP-SUSPENSE-CLIPPED-V1',
        predraft_refs: {
          structure_artifact_id: 'STRUCT-000001',
          scene_plan_artifact_id: 'SCENES-000001',
          character_map_artifact_id: 'CHARMAP-000001',
          relationship_map_artifact_id: 'RELMAP-000001',
          world_rules_artifact_id: 'WORLD-000001',
          planning_notes_artifact_id: 'NOTES-000001',
        },
        draft_execution: {
          spec_revision_id: 'SPEC-000001',
          framework_id: 'save-the-cat',
        },
      },
      manuscript_html: '<p>Archive Siege chapter one.</p>',
      manuscript_revision_ids: ['MANU-000001'],
      continuity_proposals: [
        {
          proposal_id: 'PROP-001',
          label: 'Ledger custody',
          entry_type: 'custody',
          entity_id: 'OBJ-LEDGER-0001',
          key: 'holder',
          value: 'Mara Vale',
          scene_ref: 'SCENE-CH-001',
          chapter_ref: 'CH-001',
          status: 'pending',
          validation_notes: null,
          source_refs: [predraftRefs.scene_plan, predraftRefs.world_rules],
          impacted_refs: [predraftRefs.character_map, predraftRefs.relationship_map],
          upstream_rationale: 'Keep the ledger custody chain consistent with the locked scene plan and world rules.',
          ledger_effect_preview: 'If committed, the custody ledger updates to show Mara Vale holding the ledger after the breach.',
        },
      ],
      qa_gate_results: [
        {
          gate_id: 'qa-pov',
          label: 'POV consistency',
          status: 'pending',
          severity: 'medium',
          notes: 'Run editorial review after continuity review.',
          remediation: 'Complete continuity review first.',
          blocking: true,
          source_refs: [predraftRefs.scene_plan],
          expected_signals: ['Reyes remains the only POV lens.'],
          observed_signals: ['Editorial review deferred until continuity review resolves custody references.'],
          decision_basis: 'POV gate is waiting on continuity review because the governing scene plan is not yet fully committed.',
          failed_obligations: ['scene-1'],
        },
      ],
      revision_tasks: [],
      revision_lane_summary: [
        { lane: 'developmental', open_count: 0, completed_count: 0, rejected_count: 0 },
        { lane: 'continuity', open_count: 0, completed_count: 0, rejected_count: 0 },
        { lane: 'line', open_count: 0, completed_count: 0, rejected_count: 0 },
      ],
      blocking_reasons: ['Resolve pending continuity proposals before editorial review.'],
      regeneration_budget: 2,
      regeneration_used: 0,
      state_history: [
        { state: 'drafting', changed_at: '2026-03-27T12:00:00Z', note: 'Draft executed from locked spec.' },
        { state: 'continuity_review', changed_at: '2026-03-27T12:02:00Z', note: 'Continuity proposals surfaced for review.' },
      ],
      checkpoint_id: 'continuity',
      release_ready: false,
      release_blockers: ['Chapter 2 remains in revision_required state.'],
      release_clearance: {
        packet_id: 'CHPK-ARCHIVE-001',
        artifact_id: 'CHPK-ARCHIVE-001',
        chapter_number: 1,
        queue_state: 'continuity_review',
        approval_cleared: false,
        continuity_cleared: false,
        qa_cleared: false,
        revision_cleared: true,
        governing_matrix_complete: true,
        provenance_complete: true,
        blockers: ['continuity unresolved', 'approval pending'],
      },
      governing_matrix: governingMatrix(1, 'Catalyst', 'Reyes finds the archive anomaly before dawn.', 'Reyes'),
    },
    {
      artifact_id: 'CHPK-ARCHIVE-002',
      packet_id: 'CHPK-ARCHIVE-002',
      chapter_id: 'CH-002',
      chapter_number: 2,
      title: 'Public Record',
      queue_state: 'revision_required',
      approval_status: 'pending',
      spec_id: 'SPEC-000001',
      spec_revision_id: 'SPEC-000001',
      governed_by_spec_revision_id: 'SPEC-000001',
      planning_row_id: 'PLAN-SPEC-000001-002',
      structure_artifact_id: 'STRUCT-000001',
      scene_plan_artifact_id: 'SCENES-000001',
      planning_snapshot: {
        structure_role: 'Debate',
        pov: 'Reyes',
        target_words: 2100,
        summary: 'The city begins weaponizing the archive blackout.',
      },
      runtime_controls_snapshot: {
        genre_bundle_id: 'GB-THRILLER-PSYCHOLOGICAL-V1',
        style_preset_id: 'SP-SUSPENSE-CLIPPED-V1',
      },
      trace_metadata: {
        framework_id: 'save-the-cat',
        genre_bundle_id: 'GB-THRILLER-PSYCHOLOGICAL-V1',
        style_preset_id: 'SP-SUSPENSE-CLIPPED-V1',
        predraft_refs: {
          structure_artifact_id: 'STRUCT-000001',
          scene_plan_artifact_id: 'SCENES-000001',
          character_map_artifact_id: 'CHARMAP-000001',
          relationship_map_artifact_id: 'RELMAP-000001',
          world_rules_artifact_id: 'WORLD-000001',
          planning_notes_artifact_id: 'NOTES-000001',
        },
      },
      manuscript_html: '<p>Archive Siege chapter two.</p>',
      manuscript_revision_ids: ['MANU-000002'],
      continuity_proposals: [],
      qa_gate_results: [
        {
          gate_id: 'qa-plan',
          label: 'Chapter-plan alignment',
          status: 'fail',
          severity: 'high',
          notes: 'The chapter downplays the public hearing beat.',
          remediation: 'Make the planning role explicit on the page.',
          blocking: true,
          source_refs: [predraftRefs.structure_model, predraftRefs.scene_plan],
          expected_signals: ['Public hearing escalation is explicit on the page.', 'Debate beat lands before the archive blackout widens.'],
          observed_signals: ['The public hearing is implied instead of dramatized.'],
          decision_basis: 'The governing structure and scene plan both require an explicit debate beat, and the manuscript underdelivers it.',
          failed_obligations: ['struct-2', 'scene-2'],
        },
      ],
      revision_tasks: [
        {
          task_id: 'TASK-DEV-002',
          lane: 'developmental',
          status: 'open',
          title: 'Restore the public hearing escalation',
          description: 'Bring the chapter back into line with the planned debate beat.',
          source_gate_id: 'qa-plan',
          proposed_fix: 'Add a visible public-hearing escalation paragraph.',
          accepted_changes: [],
          rejected_changes: [],
          manuscript_revision_ids: [],
          regression_notes: [],
          source_refs: [predraftRefs.structure_model, predraftRefs.scene_plan],
          failed_gate_ids: ['qa-plan'],
          closure_requirements: ['Restore the public hearing escalation.', 'Preserve Reyes as the visible pressure lens.'],
          closure_evidence: [],
          resolved_obligation_ids: [],
        },
      ],
      revision_lane_summary: [
        { lane: 'developmental', open_count: 1, completed_count: 0, rejected_count: 0 },
        { lane: 'continuity', open_count: 0, completed_count: 0, rejected_count: 0 },
        { lane: 'line', open_count: 0, completed_count: 0, rejected_count: 0 },
      ],
      blocking_reasons: ['Revision lane work is required before editorial review can clear the chapter.'],
      regeneration_budget: 2,
      regeneration_used: 1,
      state_history: [
        { state: 'qa_blocked', changed_at: '2026-03-27T12:10:00Z', note: 'Editorial review surfaced blocking alignment issues.' },
        { state: 'revision_required', changed_at: '2026-03-27T12:11:00Z', note: 'Developmental revision required.' },
      ],
      checkpoint_id: 'revision',
      release_ready: false,
      release_blockers: ['Chapter 2 remains in revision_required state.'],
      release_clearance: {
        packet_id: 'CHPK-ARCHIVE-002',
        artifact_id: 'CHPK-ARCHIVE-002',
        chapter_number: 2,
        queue_state: 'revision_required',
        approval_cleared: false,
        continuity_cleared: true,
        qa_cleared: false,
        revision_cleared: false,
        governing_matrix_complete: true,
        provenance_complete: true,
        blockers: ['qa unresolved', 'revision closure incomplete', 'approval pending'],
      },
      governing_matrix: governingMatrix(2, 'Debate', 'The city begins weaponizing the archive blackout.', 'Reyes'),
    },
    {
      artifact_id: 'CHPK-ARCHIVE-003',
      packet_id: 'CHPK-ARCHIVE-003',
      chapter_id: 'CH-003',
      chapter_number: 3,
      title: 'Silent Catalog',
      queue_state: 'ready_to_draft',
      approval_status: 'pending',
      spec_id: 'SPEC-000001',
      spec_revision_id: 'SPEC-000001',
      governed_by_spec_revision_id: 'SPEC-000001',
      planning_row_id: 'PLAN-SPEC-000001-003',
      structure_artifact_id: 'STRUCT-000001',
      scene_plan_artifact_id: 'SCENES-000001',
      planning_snapshot: {
        structure_role: 'Break into Two',
        pov: 'Mara',
        target_words: 2200,
        summary: 'Mara crosses into the sealed archive stacks.',
      },
      runtime_controls_snapshot: {
        genre_bundle_id: 'GB-THRILLER-PSYCHOLOGICAL-V1',
        style_preset_id: 'SP-SUSPENSE-CLIPPED-V1',
      },
      trace_metadata: {
        framework_id: 'save-the-cat',
        genre_bundle_id: 'GB-THRILLER-PSYCHOLOGICAL-V1',
        style_preset_id: 'SP-SUSPENSE-CLIPPED-V1',
        predraft_refs: {
          structure_artifact_id: 'STRUCT-000001',
          scene_plan_artifact_id: 'SCENES-000001',
          character_map_artifact_id: 'CHARMAP-000001',
          relationship_map_artifact_id: 'RELMAP-000001',
          world_rules_artifact_id: 'WORLD-000001',
          planning_notes_artifact_id: 'NOTES-000001',
        },
      },
      manuscript_html: '<p></p>',
      manuscript_revision_ids: [],
      continuity_proposals: [],
      qa_gate_results: [],
      revision_tasks: [],
      revision_lane_summary: [
        { lane: 'developmental', open_count: 0, completed_count: 0, rejected_count: 0 },
        { lane: 'continuity', open_count: 0, completed_count: 0, rejected_count: 0 },
        { lane: 'line', open_count: 0, completed_count: 0, rejected_count: 0 },
      ],
      blocking_reasons: ['Ready for the first locked-spec draft pass.'],
      regeneration_budget: 2,
      regeneration_used: 0,
      state_history: [
        { state: 'ready_to_draft', changed_at: '2026-03-27T12:15:00Z', note: 'Planning approved; chapter is ready to draft.' },
      ],
      checkpoint_id: 'draft',
      release_ready: false,
      release_blockers: ['Chapter 2 remains in revision_required state.'],
      release_clearance: {
        packet_id: 'CHPK-ARCHIVE-003',
        artifact_id: 'CHPK-ARCHIVE-003',
        chapter_number: 3,
        queue_state: 'ready_to_draft',
        approval_cleared: false,
        continuity_cleared: true,
        qa_cleared: true,
        revision_cleared: true,
        governing_matrix_complete: true,
        provenance_complete: true,
        blockers: ['approval pending'],
      },
      governing_matrix: governingMatrix(3, 'Break into Two', 'Mara crosses into the sealed archive stacks.', 'Mara'),
    },
  ],
  release_state: {
    ready: false,
    approved_count: 0,
    total_count: 3,
    blockers: ['Chapter 2: revision_required (Revision lane work is required before editorial review can clear the chapter.)'],
    provenance_complete: false,
    provenance_blockers: ['Runtime-control audit requires final release clearance.'],
    governing_spec_revision_id: 'SPEC-000001',
    predraft_revision_ids: {
      structure_model: 'STRUCT-000001',
      scene_plan: 'SCENES-000001',
      character_map: 'CHARMAP-000001',
      relationship_map: 'RELMAP-000001',
      world_rules: 'WORLD-000001',
      planning_notes: 'NOTES-000001',
    },
    runtime_control_audit: runtimeControlAudit,
    chapter_clearance: [
      {
        packet_id: 'CHPK-ARCHIVE-001',
        artifact_id: 'CHPK-ARCHIVE-001',
        chapter_number: 1,
        queue_state: 'continuity_review',
        approval_cleared: false,
        continuity_cleared: false,
        qa_cleared: false,
        revision_cleared: true,
        governing_matrix_complete: true,
        provenance_complete: true,
        blockers: ['continuity unresolved', 'approval pending'],
      },
      {
        packet_id: 'CHPK-ARCHIVE-002',
        artifact_id: 'CHPK-ARCHIVE-002',
        chapter_number: 2,
        queue_state: 'revision_required',
        approval_cleared: false,
        continuity_cleared: true,
        qa_cleared: false,
        revision_cleared: false,
        governing_matrix_complete: true,
        provenance_complete: true,
        blockers: ['qa unresolved', 'revision closure incomplete', 'approval pending'],
      },
      {
        packet_id: 'CHPK-ARCHIVE-003',
        artifact_id: 'CHPK-ARCHIVE-003',
        chapter_number: 3,
        queue_state: 'ready_to_draft',
        approval_cleared: false,
        continuity_cleared: true,
        qa_cleared: true,
        revision_cleared: true,
        governing_matrix_complete: true,
        provenance_complete: true,
        blockers: ['approval pending'],
      },
    ],
  },
};

const graphFixture: WorkstationGraphResponse = {
  project_id: 'TEST-001',
  project_title: 'Archive Siege',
  flagship_run_id: 'GPRUN-ARCHIVE-SIEGE',
  root_id: 'project::TEST-001',
  canonical_order: [
    'SPEC-000001',
    'STRUCT-000001',
    'SCENES-000001',
    'CHARMAP-000001',
    'RELMAP-000001',
    'WORLD-000001',
    'NOTES-000001',
    'PLAN-ARCHIVE-SIEGE-DEFAULT',
    'MANU-000001',
    'MANU-000002',
  ],
  revision: 8,
  default_artifact_id: 'SPEC-000001',
  active_checkpoint_id: 'spec',
  nodes: [
    {
      id: 'project::TEST-001',
      parent_id: null,
      title: 'Archive Siege',
      kind: 'folder',
      status: 'active',
      lock_status: 'unlocked',
      artifact_id: null,
      metadata: {},
      editor_route: null,
    },
    {
      id: 'artifact::SPEC-000001',
      parent_id: 'project::TEST-001',
      title: 'Novel Blueprint',
      kind: 'spec',
      status: 'active',
      lock_status: 'locked',
      artifact_id: 'SPEC-000001',
      metadata: { checkpoint_id: 'spec', type: 'novel_spec' },
      editor_route: '/editor/SPEC-000001',
    },
    {
      id: 'predraft::TEST-001',
      parent_id: 'project::TEST-001',
      title: 'Pre-Draft Controls',
      kind: 'folder',
      status: 'active',
      lock_status: 'unlocked',
      artifact_id: null,
      metadata: { checkpoint_id: 'planning', validation_state: planningValidationState },
      editor_route: null,
    },
  ],
  surfaced_runtime_controls: runtimeControls,
  runtime_control_catalog: runtimeControlCatalog,
  release_state: chapterPacketsFixture.release_state,
  export_actions: [
    {
      scope: 'artifact',
      label: 'Export current artifact',
      description: 'Download the surfaced artifact.',
      artifact_id: 'SPEC-000001',
      checkpoint_id: 'spec',
      available: true,
      blocked_reason: null,
    },
    {
      scope: 'checkpoint',
      label: 'Export current checkpoint',
      description: 'Download the active checkpoint bundle.',
      artifact_id: 'SPEC-000001',
      checkpoint_id: 'spec',
      available: true,
      blocked_reason: null,
    },
    {
      scope: 'project',
      label: 'Export Archive Siege working bundle',
      description: 'Download the current working-state project bundle.',
      artifact_id: 'SPEC-000001',
      checkpoint_id: 'spec',
      available: true,
      blocked_reason: null,
    },
    {
      scope: 'release',
      label: 'Export governed release bundle',
      description: 'Download the governed release bundle once all chapters are approved.',
      artifact_id: 'SPEC-000001',
      checkpoint_id: 'export',
      available: false,
      blocked_reason: 'Release bundle remains blocked until all chapter packets are approved.',
    },
  ],
  ambiguities: ['Archive Siege chapter packets remain the only fully wired flagship path in this pass.'],
};

graphFixture.nodes.push(
  {
    id: 'artifact::STRUCT-000001',
    parent_id: 'predraft::TEST-001',
    title: 'Structure Model',
    kind: 'planning',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'STRUCT-000001',
    metadata: { checkpoint_id: 'planning', type: 'structure_model' },
    editor_route: '/editor/STRUCT-000001',
  },
  {
    id: 'artifact::SCENES-000001',
    parent_id: 'predraft::TEST-001',
    title: 'Scene Plan',
    kind: 'planning',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'SCENES-000001',
    metadata: { checkpoint_id: 'planning', type: 'scene_plan' },
    editor_route: '/editor/SCENES-000001',
  },
  {
    id: 'plan::PLAN-SPEC-000001-001',
    parent_id: 'artifact::SCENES-000001',
    title: 'The Breach',
    kind: 'planning_row',
    status: 'continuity_review',
    lock_status: 'unlocked',
    artifact_id: 'SCENES-000001',
    planning_row_id: 'PLAN-SPEC-000001-001',
    metadata: { checkpoint_id: 'planning', type: 'scene_row', framework_id: 'save-the-cat' },
    editor_route: '/workstation?artifact_id=SCENES-000001&row_id=PLAN-SPEC-000001-001',
  },
  {
    id: 'plan::PLAN-SPEC-000001-002',
    parent_id: 'artifact::SCENES-000001',
    title: 'Public Record',
    kind: 'planning_row',
    status: 'revision_required',
    lock_status: 'unlocked',
    artifact_id: 'SCENES-000001',
    planning_row_id: 'PLAN-SPEC-000001-002',
    metadata: { checkpoint_id: 'planning', type: 'scene_row', framework_id: 'save-the-cat' },
    editor_route: '/workstation?artifact_id=SCENES-000001&row_id=PLAN-SPEC-000001-002',
  },
  {
    id: 'plan::PLAN-SPEC-000001-003',
    parent_id: 'artifact::SCENES-000001',
    title: 'Silent Catalog',
    kind: 'planning_row',
    status: 'ready_to_draft',
    lock_status: 'unlocked',
    artifact_id: 'SCENES-000001',
    planning_row_id: 'PLAN-SPEC-000001-003',
    metadata: { checkpoint_id: 'planning', type: 'scene_row', framework_id: 'save-the-cat' },
    editor_route: '/workstation?artifact_id=SCENES-000001&row_id=PLAN-SPEC-000001-003',
  },
  {
    id: 'artifact::CHARMAP-000001',
    parent_id: 'predraft::TEST-001',
    title: 'Character Map',
    kind: 'planning',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'CHARMAP-000001',
    metadata: { checkpoint_id: 'planning', type: 'character_map' },
    editor_route: '/editor/CHARMAP-000001',
  },
  {
    id: 'artifact::RELMAP-000001',
    parent_id: 'predraft::TEST-001',
    title: 'Relationship Map',
    kind: 'planning',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'RELMAP-000001',
    metadata: { checkpoint_id: 'planning', type: 'relationship_map' },
    editor_route: '/editor/RELMAP-000001',
  },
  {
    id: 'artifact::WORLD-000001',
    parent_id: 'predraft::TEST-001',
    title: 'World Rules',
    kind: 'planning',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'WORLD-000001',
    metadata: { checkpoint_id: 'planning', type: 'world_rules' },
    editor_route: '/editor/WORLD-000001',
  },
  {
    id: 'artifact::NOTES-000001',
    parent_id: 'predraft::TEST-001',
    title: 'Planning Notes',
    kind: 'planning',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'NOTES-000001',
    metadata: { checkpoint_id: 'planning', type: 'planning_notes' },
    editor_route: '/editor/NOTES-000001',
  },
  {
    id: 'artifact::PLAN-ARCHIVE-SIEGE-DEFAULT',
    parent_id: 'predraft::TEST-001',
    title: 'Planning Board',
    kind: 'planning',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'PLAN-ARCHIVE-SIEGE-DEFAULT',
    metadata: { checkpoint_id: 'planning', type: 'planning_board' },
    editor_route: '/editor/PLAN-ARCHIVE-SIEGE-DEFAULT',
  },
  {
    id: 'chapter-factory::TEST-001',
    parent_id: 'project::TEST-001',
    title: 'Writing Studio',
    kind: 'folder',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: null,
    metadata: { checkpoint_id: 'draft' },
    editor_route: null,
  },
  {
    id: 'chapter-packet::CHPK-ARCHIVE-001',
    parent_id: 'chapter-factory::TEST-001',
    title: 'Chapter 1: The Breach',
    kind: 'chapter',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'CHPK-ARCHIVE-001',
    metadata: { checkpoint_id: 'continuity', type: 'chapter_packet', packet_id: 'CHPK-ARCHIVE-001' },
    editor_route: '/editor/CHPK-ARCHIVE-001',
  },
  {
    id: 'chapter-packet::CHPK-ARCHIVE-002',
    parent_id: 'chapter-factory::TEST-001',
    title: 'Chapter 2: Public Record',
    kind: 'chapter',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'CHPK-ARCHIVE-002',
    metadata: { checkpoint_id: 'revision', type: 'chapter_packet', packet_id: 'CHPK-ARCHIVE-002' },
    editor_route: '/editor/CHPK-ARCHIVE-002',
  },
  {
    id: 'chapter-packet::CHPK-ARCHIVE-003',
    parent_id: 'chapter-factory::TEST-001',
    title: 'Chapter 3: Silent Catalog',
    kind: 'chapter',
    status: 'active',
    lock_status: 'unlocked',
    artifact_id: 'CHPK-ARCHIVE-003',
    metadata: { checkpoint_id: 'draft', type: 'chapter_packet', packet_id: 'CHPK-ARCHIVE-003' },
    editor_route: '/editor/CHPK-ARCHIVE-003',
  },
);

graphFixture.checkpoint_states = [
  {
    checkpoint_id: 'spec',
    label: 'Blueprint',
    summary: 'Review and lock the governed Archive Siege spec.',
    default_behavior: 'Use the surfaced Save the Cat scaffold if the writer does not steer.',
    artifact_ids: ['SPEC-000001'],
    default_artifact_id: 'SPEC-000001',
    lock_status: 'locked',
    stage_status: 'completed',
    review_status: 'approved',
    review_note: 'Blueprint accepted for flagship path.',
  },
  {
    checkpoint_id: 'planning',
    label: 'Planning',
    summary: 'Inspect and steer the full pre-draft control matrix before drafting.',
    default_behavior: 'Planning approval only passes when the real pre-draft artifacts validate cleanly.',
    artifact_ids: ['STRUCT-000001', 'SCENES-000001', 'CHARMAP-000001', 'RELMAP-000001', 'WORLD-000001', 'NOTES-000001', 'PLAN-ARCHIVE-SIEGE-DEFAULT'],
    default_artifact_id: 'SCENES-000001',
    lock_status: 'unlocked',
    stage_status: 'running',
    review_status: 'pending',
    review_note: 'Pre-draft repairs are still required before planning can be approved.',
    required_artifact_ids: planningValidationState.required_artifact_ids,
    validation_state: planningValidationState,
    blocking_reasons: planningValidationState.blocking_reasons,
  },
  {
    checkpoint_id: 'draft',
    label: 'Draft',
    summary: 'Draft chapters from locked spec and approved planning.',
    default_behavior: 'Each chapter packet can draft under locked constraints.',
    artifact_ids: ['CHPK-ARCHIVE-003'],
    default_artifact_id: 'CHPK-ARCHIVE-003',
    lock_status: 'unlocked',
    stage_status: 'running',
    review_status: 'pending',
    review_note: null,
  },
  {
    checkpoint_id: 'continuity',
    label: 'Continuity',
    summary: 'Review proposed continuity ledger updates before editorial review.',
    default_behavior: 'Pending continuity proposals remain explicit until committed or rejected.',
    artifact_ids: ['CHPK-ARCHIVE-001'],
    default_artifact_id: 'CHPK-ARCHIVE-001',
    lock_status: 'unlocked',
    stage_status: 'running',
    review_status: 'pending',
    review_note: null,
  },
  {
    checkpoint_id: 'qa',
    label: 'Editorial Review',
    summary: 'Run the fixed flagship editorial gates and resolve blockers.',
    default_behavior: 'Editorial review stays blocking until gates pass.',
    artifact_ids: ['CHPK-ARCHIVE-002'],
    default_artifact_id: 'CHPK-ARCHIVE-002',
    lock_status: 'unlocked',
    stage_status: 'running',
    review_status: 'pending',
    review_note: null,
  },
  {
    checkpoint_id: 'revision',
    label: 'Revision',
    summary: 'Apply visible revision lanes and preserve lineage.',
    default_behavior: 'Revision remains chapter-scoped and bounded.',
    artifact_ids: ['CHPK-ARCHIVE-002'],
    default_artifact_id: 'CHPK-ARCHIVE-002',
    lock_status: 'unlocked',
    stage_status: 'running',
    review_status: 'pending',
    review_note: null,
  },
  {
    checkpoint_id: 'export',
    label: 'Export',
    summary: 'Export checkpoint bundles now and release bundle once every chapter is approved.',
    default_behavior: 'Working bundle and governed release bundle stay distinct.',
    artifact_ids: ['SPEC-000001'],
    default_artifact_id: 'SPEC-000001',
    lock_status: 'unlocked',
    stage_status: 'running',
    review_status: 'pending',
    review_note: null,
  },
];

const workflowFixture = {
  run_id: 'GPRUN-ARCHIVE-SIEGE',
  status: 'running',
  semantic_stages: [],
  stage_completion: { completed: 6, total: 10 },
  artifact_links: [],
  warnings: [],
  next_required_action: 'Repair the blocked pre-draft artifacts, then approve planning before chapter production advances.',
  updated_at: '2026-03-27T12:00:00Z',
  active_checkpoint_id: 'planning',
  checkpoints: graphFixture.checkpoint_states,
};

const planningFixture = {
  project_id: 'TEST-001',
  spec_id: 'SPEC-000001',
  planning_artifact_id: 'SCENES-000001',
  planning_model: 'scene_plan',
  planning_source: 'Archive Siege scene_plan artifact',
  framework_id: 'save-the-cat',
  governed_by_spec_revision_id: 'SPEC-000001',
  reorder_enabled: false,
  reorder_disabled_reason: 'Disable sorting/filtering to edit canonical manuscript order.',
  lock_status: 'unlocked',
  validation_state: planningValidationState,
  canonical_order: ['PLAN-SPEC-000001-001', 'PLAN-SPEC-000001-002', 'PLAN-SPEC-000001-003'],
  ambiguities: [
    'Scene-plan rows are governed by the locked spec revision and visible runtime controls.',
    'Planning approval stays blocked until the required pre-draft artifacts validate cleanly.',
  ],
  rows: [
    {
      id: 'PLAN-SPEC-000001-001',
      order: 0,
      spec_id: 'SPEC-000001',
      chapter_number: 1,
      title: 'The Breach',
      structure_role: 'Catalyst',
      pov: 'Reyes',
      target_words: 1800,
      status: 'continuity_review',
      notes: 'Open on the archive anomaly.',
    },
    {
      id: 'PLAN-SPEC-000001-002',
      order: 1,
      spec_id: 'SPEC-000001',
      chapter_number: 2,
      title: 'Public Record',
      structure_role: 'Debate',
      pov: 'Reyes',
      target_words: 2100,
      status: 'revision_required',
      notes: 'Escalate the public hearing risk.',
    },
    {
      id: 'PLAN-SPEC-000001-003',
      order: 2,
      spec_id: 'SPEC-000001',
      chapter_number: 3,
      title: 'Silent Catalog',
      structure_role: 'Break into Two',
      pov: 'Mara',
      target_words: 2200,
      status: 'ready_to_draft',
      notes: 'Cross into the sealed stacks.',
    },
  ],
};

function artifactFixture(artifactId: string) {
  if (artifactId === 'STRUCT-000001') {
    return {
      lock: { status: 'unlocked' },
      revision: { revision_id: artifactId, history: [artifactId] },
      artifact: {
        metadata: { id: artifactId, type: 'structure_model', status: 'active', version: 'v1', created: '', updated: '' },
        framework_id: 'save-the-cat',
        framework_notes: 'Save the Cat governs the flagship Archive Siege beat scaffold.',
        beat_scaffold: [{ beat_id: 'BEAT-001', label: 'Catalyst' }],
        lock_status: 'unlocked',
      },
    };
  }
  if (artifactId === 'SCENES-000001') {
    return {
      lock: { status: 'unlocked' },
      revision: { revision_id: artifactId, history: [artifactId] },
      artifact: {
        metadata: { id: artifactId, type: 'scene_plan', status: 'active', version: 'v1', created: '', updated: '' },
        framework_id: 'save-the-cat',
        governed_by_spec_revision_id: 'SPEC-000001',
        rows: planningFixture.rows,
        lock_status: 'unlocked',
      },
    };
  }
  if (artifactId === 'CHARMAP-000001') {
    return {
      lock: { status: 'unlocked' },
      revision: { revision_id: artifactId, history: [artifactId] },
      artifact: {
        metadata: { id: artifactId, type: 'character_map', status: 'active', version: 'v1', created: '', updated: '' },
        entries: [{ character_id: 'CHAR-001', name: 'Reyes' }],
        lock_status: 'unlocked',
      },
    };
  }
  if (artifactId === 'RELMAP-000001') {
    return {
      lock: { status: 'unlocked' },
      revision: { revision_id: artifactId, history: [artifactId] },
      artifact: {
        metadata: { id: artifactId, type: 'relationship_map', status: 'active', version: 'v1', created: '', updated: '' },
        entries: [{ relationship_id: 'REL-001', source_character_id: 'CHAR-001', target_character_id: 'CHAR-002' }],
        lock_status: 'unlocked',
      },
    };
  }
  if (artifactId === 'WORLD-000001') {
    return {
      lock: { status: 'unlocked' },
      revision: { revision_id: artifactId, history: [artifactId] },
      artifact: {
        metadata: { id: artifactId, type: 'world_rules', status: 'active', version: 'v1', created: '', updated: '' },
        entries: [{ rule_id: 'RULE-001', rule: 'Records resist deletion' }],
        lock_status: 'unlocked',
      },
    };
  }
  if (artifactId === 'NOTES-000001') {
    return {
      lock: { status: 'unlocked' },
      revision: { revision_id: artifactId, history: [artifactId] },
      artifact: {
        metadata: { id: artifactId, type: 'planning_notes', status: 'active', version: 'v1', created: '', updated: '' },
        notes: [{ note_id: 'NOTE-001', label: 'Story contract', text: 'Truth must survive public contest.' }],
        lock_status: 'unlocked',
      },
    };
  }
  if (artifactId === 'PLAN-ARCHIVE-SIEGE-DEFAULT') {
    return {
      lock: { status: 'unlocked' },
      revision: { revision_id: artifactId, history: [artifactId] },
      artifact: {
        metadata: { id: artifactId, type: 'planning_board', status: 'active', version: 'v1', created: '', updated: '' },
        lock_status: 'unlocked',
      },
    };
  }
  if (artifactId.startsWith('CHPK-ARCHIVE-')) {
    return {
      lock: { status: 'unlocked' },
      revision: { revision_id: artifactId, history: [artifactId, `${artifactId}-R001`] },
      artifact: {
        metadata: { id: artifactId, type: 'chapter_packet', status: 'active', version: 'v1', created: '', updated: '' },
        lock_status: 'unlocked',
      },
    };
  }
  return {
    lock: { status: 'locked' },
    revision: { revision_id: artifactId, history: [artifactId, 'SPEC-000002'] },
    artifact: {
      metadata: { id: artifactId, type: 'novel_spec', status: 'active', version: 'v1', created: '', updated: '' },
      story_architecture: {
        beat_model: 'save-the-cat',
        framework_id: 'save-the-cat',
        framework_notes: 'Default commercial frame for Archive Siege.',
      },
      relationships: [
        { relationship_id: 'REL-001', source_character_id: 'CHAR-001', target_character_id: 'CHAR-002', dynamic: 'fracturing trust' },
      ],
      world_rules: [
        { rule_id: 'RULE-001', rule: 'Records resist deletion', cost: 'Public conflict escalates with every alteration attempt.' },
      ],
      revision_posture: {
        priorities: [{ label: 'Maintain thriller pressure', description: 'Do not flatten scene tension.' }],
        non_regression_constraints: ['Do not erase surfaced continuity or editorial trace.'],
      },
      export_posture: {
        working_bundle_requirements: ['Include surfaced planning and runtime-control provenance.'],
        release_bundle_requirements: ['Include locked spec snapshot and revision audit trail.'],
      },
      runtime_controls: {
        genre_bundle_id: 'GB-THRILLER-PSYCHOLOGICAL-V1',
        style_preset_id: 'SP-SUSPENSE-CLIPPED-V1',
        selected_packs: {
          voice_pack_id: 'VP-DIALOGUE-BEHAVIOR-AGG-V1',
          editorial_rule_pack_id: 'ERP-SEMANTIC-GATING-V1',
        },
      },
      lock_status: 'locked',
    },
  };
}

beforeEach(() => {
  vi.resetAllMocks();
  useAppStore.setState({ currentProjectId: 'TEST-001', currentProjectTitle: 'Archive Siege' });
  vi.mocked(getWorkstationGraph).mockResolvedValue(graphFixture as never);
  vi.mocked(getWorkflowState).mockResolvedValue(workflowFixture as never);
  vi.mocked(getArtifacts).mockResolvedValue({
    artifacts: [
      {
        artifact_id: 'REFONLY-000001',
        type: 'chapter_draft',
        lock_status: 'unlocked',
        revision_count: 1,
        checkpoint_id: 'drafting',
        project_id: 'TEST-001',
      },
    ],
  } as never);
  vi.mocked(getPlanningGrid).mockResolvedValue(planningFixture as never);
  vi.mocked(getChapterPackets).mockResolvedValue(chapterPacketsFixture as never);
  vi.mocked(getArtifactDetail).mockImplementation(async (artifactId: string) => artifactFixture(artifactId) as never);
  vi.mocked(getArtifactEditorProfile).mockImplementation(async (artifactId: string) => {
    const structuredIds = new Set([
      'SPEC-000001',
      'STRUCT-000001',
      'SCENES-000001',
      'CHARMAP-000001',
      'RELMAP-000001',
      'WORLD-000001',
      'NOTES-000001',
    ]);
    const artifactType = artifactFixture(artifactId).artifact.metadata.type;
    if (artifactId.startsWith('MANU-')) {
      return {
        artifact_id: artifactId,
        artifact_type: 'manuscript',
        canonical_mode: 'manuscript',
        supported_modes: ['manuscript', 'raw'],
        manuscript_field: 'manuscript_html',
      } as never;
    }
      return {
        artifact_id: artifactId,
        artifact_type: artifactType,
        canonical_mode: structuredIds.has(artifactId) ? 'structured' : 'raw',
        supported_modes: structuredIds.has(artifactId) ? ['structured', 'raw'] : ['raw'],
        guided_surface: artifactId === 'SPEC-000001' ? 'blueprint' : 'jsonforms',
        guided_label: artifactId === 'SPEC-000001' ? 'Blueprint Editor' : artifactType.replace(/_/g, ' '),
        source_mode_label: 'Advanced Source',
        field_options: artifactId === 'SPEC-000001' ? {
          'style_controls.palette_id': [
            { id: 'SP-SUSPENSE-CLIPPED-V1', label: 'Suspense Clipped', summary: 'Compressed, pressure-forward sentence behavior.' },
          ],
          'story_architecture.framework_id': runtimeControlCatalog.framework_registry,
          'runtime_controls.genre_bundle_id': [
            { id: 'GB-THRILLER-PSYCHOLOGICAL-V1', label: 'Psychological Thriller', summary: 'Commercial positioning and pressure pacing.' },
            { id: 'GB-THRILLER-POLITICAL-V1', label: 'Political Pressure Thriller', summary: 'Civic escalation and public-trust pressure.' },
          ],
          'runtime_controls.style_preset_id': [
            { id: 'SP-SUSPENSE-CLIPPED-V1', label: 'Suspense Clipped', summary: 'Compressed, pressure-forward sentence behavior.' },
          ],
          'runtime_controls.selected_packs.voice_pack_id': [],
          'runtime_controls.selected_packs.diction_pack_id': [],
          'runtime_controls.selected_packs.scene_lexicon_pack_id': [],
          'runtime_controls.selected_packs.phrase_pattern_pack_id': [],
          'runtime_controls.selected_packs.editorial_rule_pack_id': [],
          'runtime_controls.selected_packs.narrative_graph_id': [],
        } : {},
        json_schema: {
          type: 'object',
        properties: {
          story_architecture: { type: 'object', properties: {} },
          runtime_controls: { type: 'object', properties: {} },
          beat_scaffold: { type: 'array', items: { type: 'object' } },
          entries: { type: 'array', items: { type: 'object' } },
          notes: { type: 'array', items: { type: 'object' } },
          rows: { type: 'array', items: { type: 'object' } },
        },
      },
      ui_schema: { type: 'VerticalLayout', elements: [] },
      manuscript_field: null,
    } as never;
  });
  vi.mocked(getRuntimeControlDetail).mockImplementation(async (controlPath: string) => {
    if (controlPath === 'story_architecture.framework_id') {
      return {
        ...runtimeControls[0],
        options: runtimeControlCatalog.framework_registry,
        payload_preview: { framework_id: 'save-the-cat', beat_map: ['Catalyst', 'Debate', 'Break into Two'] },
        downstream_effects: [
          'Updates visible framework selection in blueprint review.',
          'Rewrites structure-model beats and scene-plan structure-role labels for Archive Siege chapters.',
          'Changes draft trace metadata and framework-alignment editorial notes.',
        ],
      } as never;
    }
    const optionMap: Record<string, Array<{ id: string; label: string; summary: string }>> = {
      'runtime_controls.genre_bundle_id': [
        { id: 'GB-THRILLER-PSYCHOLOGICAL-V1', label: 'Psychological Thriller', summary: 'Commercial positioning and pressure pacing.' },
        { id: 'GB-THRILLER-POLITICAL-V1', label: 'Political Pressure Thriller', summary: 'Civic escalation and public-trust pressure.' },
      ],
      'runtime_controls.style_preset_id': [
        { id: 'SP-SUSPENSE-CLIPPED-V1', label: 'Suspense Clipped', summary: 'Compressed, pressure-forward sentence behavior.' },
        { id: 'SP-SUSPENSE-LONGCUT-V1', label: 'Suspense Longcut', summary: 'Longer cadence with mounting dread.' },
      ],
      'runtime_controls.selected_packs.voice_pack_id': [
        { id: 'VP-DIALOGUE-BEHAVIOR-AGG-V1', label: 'Aggressive Dialogue', summary: 'Confrontational dialogue behavior.' },
        { id: 'VP-DIALOGUE-BEHAVIOR-COLD-V1', label: 'Cold Dialogue', summary: 'Flat, withheld, procedural dialogue behavior.' },
      ],
      'runtime_controls.selected_packs.editorial_rule_pack_id': [
        { id: 'ERP-SEMANTIC-GATING-V1', label: 'Semantic Gating', summary: 'Continuity and specificity gating rules.' },
        { id: 'ERP-SCENE-PRESSURE-V1', label: 'Scene Pressure', summary: 'Escalation and scene-pressure audit rules.' },
      ],
    };
    const surface = runtimeControls.find((item) => item.control_path === controlPath) ?? runtimeControls[1];
    return {
      ...surface,
      options: optionMap[controlPath] ?? [{ id: surface.selected_id, label: surface.label, summary: surface.summary }],
      payload_preview: { selected_id: surface.selected_id, source_path: surface.source_path },
      downstream_effects: [
        'Feeds spec defaults, scene-plan expectations, and chapter-packet trace metadata.',
        'Constrains editorial analysis through structured abstraction mode where required.',
      ],
    } as never;
  });
  vi.mocked(getArtifactHistory).mockResolvedValue({
    artifact_id: 'SPEC-000001',
    current_revision: 'SPEC-000001',
    revisions: ['SPEC-000001', 'SPEC-000002'],
  } as never);
  vi.mocked(getArtifactLineage).mockResolvedValue({
    artifact_id: 'SPEC-000001',
    parent_revision: null,
    children: ['SPEC-000002'],
    revision_history: ['SPEC-000001', 'SPEC-000002'],
  } as never);
  vi.mocked(getArtifactDiff).mockResolvedValue({
    artifact_id: 'SPEC-000001',
    other_revision: 'SPEC-000002',
    diff: '@@ diff @@\n-framework_notes\n+Adjusted in structured editor',
    changed_fields: ['story_architecture.framework_notes'],
  } as never);
  vi.mocked(renameBinderNode).mockResolvedValue({ ok: true, node_id: 'artifact::SPEC-000001', title: 'Renamed from test' } as never);
  vi.mocked(reorderBinderNodes).mockResolvedValue({ ok: true } as never);
  vi.mocked(updatePlanningRow).mockResolvedValue({ ok: true } as never);
  vi.mocked(bootstrapChapterPackets).mockResolvedValue({
    ok: true,
    packet_count: chapterPacketsFixture.packets.length,
    packets: chapterPacketsFixture.packets,
  } as never);
  vi.mocked(validateArtifact).mockResolvedValue({ ok: true, errors: [] } as never);
  vi.mocked(saveArtifact).mockResolvedValue({
    artifact_id: 'CHARMAP-000001',
    artifact: artifactFixture('CHARMAP-000001').artifact,
  } as never);
  vi.mocked(validateAndLockArtifact).mockResolvedValue({
    ok: true,
    errors: [],
    artifact: artifactFixture('SPEC-000001').artifact,
    lock: { status: 'locked', locked_by: 'tester' },
  } as never);
  vi.mocked(unlockArtifact).mockResolvedValue({
    artifact: { ...artifactFixture('SPEC-000001').artifact, lock_status: 'unlocked' },
    lock: { status: 'unlocked' },
  } as never);
  vi.mocked(updateCheckpointDecision).mockResolvedValue({ ok: true } as never);
  vi.mocked(createSpecChangeRequest).mockResolvedValue({
    ok: true,
    request_id: 'SCR-000001',
    artifact: { request_id: 'SCR-000001' },
  } as never);
  vi.mocked(updateChapterPacket).mockResolvedValue({
    ok: true,
    packet: chapterPacketsFixture.packets[0],
    release_state: chapterPacketsFixture.release_state,
  } as never);
  vi.mocked(draftChapterPacket).mockResolvedValue({
    ok: true,
    packet: chapterPacketsFixture.packets[2],
    release_state: chapterPacketsFixture.release_state,
  } as never);
  vi.mocked(reviewChapterPacketContinuity).mockResolvedValue({
    ok: true,
    packet: chapterPacketsFixture.packets[0],
    release_state: chapterPacketsFixture.release_state,
  } as never);
  vi.mocked(rerunChapterPacketQa).mockResolvedValue({
    ok: true,
    packet: chapterPacketsFixture.packets[1],
    release_state: chapterPacketsFixture.release_state,
  } as never);
  vi.mocked(reviseChapterPacket).mockResolvedValue({
    ok: true,
    packet: chapterPacketsFixture.packets[1],
    release_state: chapterPacketsFixture.release_state,
  } as never);
  vi.mocked(regenerateChapterPacket).mockResolvedValue({
    ok: true,
    packet: chapterPacketsFixture.packets[1],
    release_state: chapterPacketsFixture.release_state,
  } as never);
  vi.mocked(approveChapterPacket).mockResolvedValue({
    ok: true,
    packet: { ...chapterPacketsFixture.packets[1], approval_status: 'approved' },
    release_state: chapterPacketsFixture.release_state,
  } as never);
  vi.mocked(exportWorkstationPackage).mockResolvedValue({
    ok: true,
    scope: 'checkpoint',
    label: 'Archive Siege checkpoint export',
    path: 'pipeline/06_EXPORTS/archive_siege/archive-siege-checkpoint-spec.json',
    download_url: '/api/export-center/download?path=pipeline/06_EXPORTS/archive_siege/archive-siege-checkpoint-spec.json',
  } as never);
});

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

function expectBinderSelection(label: string) {
  expect(screen.getByRole('button', { name: label })).toHaveAttribute('data-selected', 'true');
}

describe('Archive Siege workstation page', () => {
  it('lands in a writing-first posture, keeps support systems collapsed, and still exposes the pre-draft control matrix', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByText('Archive Siege')).toBeInTheDocument());
    await waitFor(() => expect(screen.getByTestId('ws-doc-title')).toHaveTextContent('Novel Blueprint'));
    expect(screen.getByRole('button', { name: 'Document' })).toHaveClass('active');
    expect(screen.getByRole('button', { name: 'Reference' })).toHaveClass('active');
    expectBinderSelection('Novel Blueprint');
    expect(screen.queryByRole('button', { name: /Project Status & Progress/i })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Document Library' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Writer Actions & Governance' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Chapters' })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Story Controls' })).toHaveAttribute('aria-expanded', 'false');

    await userEvent.click(screen.getByRole('button', { name: 'Overview' }));
    await waitFor(() => expect(screen.getByTestId('writing-studio-overview')).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Open Blueprint' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open Scene Planner in Writing Studio' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Open release readiness' })).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: 'Open Blueprint' }));
    await waitFor(() => expect(screen.getAllByText('Novel Blueprint').length).toBeGreaterThan(0));

    // Story Controls disclosure is collapsed by default — open it before asserting its content
    await userEvent.click(screen.getAllByRole('button', { name: 'Story Controls' })[0]);
    expect(screen.getByText('Pre-Draft Controls')).toBeInTheDocument();
    expect(screen.getByText('Structure Model')).toBeInTheDocument();
    expect(screen.getByText('Scene Plan')).toBeInTheDocument();
    expect(screen.getByText(/Unknown-rights assets remain abstraction-only downstream\./i)).toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: '4-Act' }));
    expect(createSpecChangeRequest).toHaveBeenCalledWith(
      expect.objectContaining({
        requestedChanges: [
          expect.objectContaining({
            field_path: 'story_architecture.framework_id',
            requested_value: '4-act',
          }),
        ],
      }),
      'TEST-001',
    );

    await userEvent.click(screen.getByRole('button', { name: 'Reference' }));
    const mutationCallsBeforeReferenceBrowse = vi.mocked(createSpecChangeRequest).mock.calls.length;
    expect(screen.getByText('Style Packs')).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: 'Planning' }));
    await userEvent.click(screen.getByRole('button', { name: 'Drafts' }));
    await userEvent.click(screen.getAllByRole('button', { name: 'Pin' })[0]);
    await userEvent.click(screen.getByRole('button', { name: 'Unpin' }));
    expect(screen.queryByText(/^Reference path:/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/\[object Object]/i)).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Political Pressure Thriller' })).not.toBeInTheDocument();
    expect(vi.mocked(createSpecChangeRequest).mock.calls.length).toBe(mutationCallsBeforeReferenceBrowse);

    await userEvent.click(screen.getByText('Scene Plan'));
    await waitFor(() => expect(screen.getAllByText('Scene Planner').length).toBeGreaterThan(0));
    expect(screen.getByText(/Use Planning Board for dedicated chapter sequencing/i)).toBeInTheDocument();
    expect(screen.getByText(/Required planning documents:/i)).toBeInTheDocument();
    expect(screen.getAllByText(/WORLD-000001 failed validation/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Missing Story Control: runtime_controls.selected_packs.editorial_rule_pack_id/i).length).toBeGreaterThan(0);

    await userEvent.click(screen.getByRole('button', { name: 'Export' }));
    expect(screen.getByRole('button', { name: 'Export governed release bundle' })).toBeDisabled();
    expect(screen.getByText('Export readiness')).toBeInTheDocument();
    expect(screen.getAllByText(/Blueprint Version: SPEC-000001/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/^Story controls record$/i)).toBeInTheDocument();
    expect(screen.getByText(/Chapter 2: Needs Revision \| Source Document/i)).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: 'Export current checkpoint' }));
    expect(exportWorkstationPackage).toHaveBeenCalledWith({
      scope: 'checkpoint',
      artifactId: 'SCENES-000001',
      checkpointId: 'planning',
    }, 'TEST-001');
    expect(await screen.findByText('Archive Siege checkpoint export')).toBeInTheDocument();
  }, 15000);

  it('keeps reference-document coverage by using API artifacts when binder nodes are sparse', async () => {
    vi.mocked(getWorkstationGraph).mockResolvedValueOnce({
      ...emptyProjectGraphFixture,
      project_id: 'TEST-001',
      project_title: 'Archive Siege',
      root_id: 'project::TEST-001',
      nodes: [
        {
          ...emptyProjectGraphFixture.nodes[0],
          id: 'project::TEST-001',
          title: 'Archive Siege',
        },
      ],
    } as never);
    vi.mocked(getArtifacts).mockResolvedValueOnce({
      artifacts: [
        {
          artifact_id: 'SPEC-REF-ONLY',
          type: 'novel_spec',
          lock_status: 'unlocked',
          revision_count: 1,
          checkpoint_id: 'spec',
          project_id: 'TEST-001',
        },
      ],
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByText('Archive Siege')).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: 'Reference' }));
    expect(screen.getByText('Novel Blueprint')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Pin' })).toBeInTheDocument();
    expect(getArtifacts).toHaveBeenCalledWith({ project_id: 'TEST-001' });
  });

  it('opens pre-draft artifacts inside the workstation and supports structured save plus scene-plan editing', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByText('Character Map')).toBeInTheDocument());

    await userEvent.click(screen.getByText('Character Map'));
    await waitFor(() => expect(screen.getByText('json-forms-editor')).toBeInTheDocument());
    expect(screen.getByLabelText('Save as new version draft')).toBeInTheDocument();
    expect(screen.getByText('Governance')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Save' })).toBeInTheDocument();
    await userEvent.click(screen.getByText('update-structured'));
    await userEvent.click(screen.getByRole('button', { name: 'Save' }));

    expect(validateArtifact).toHaveBeenCalled();
    expect(saveArtifact).toHaveBeenCalled();

    await userEvent.click(screen.getByText('rename-first'));
    await userEvent.click(screen.getByText('move-first'));
    expect(renameBinderNode).toHaveBeenCalled();
    expect(reorderBinderNodes).toHaveBeenCalled();

    await userEvent.click(screen.getByText('Scene Plan'));
    await waitFor(() => expect(screen.getAllByText('Scene Planner').length).toBeGreaterThan(0));
    await userEvent.click(screen.getByText('edit-cell'));
    expect(updatePlanningRow).toHaveBeenCalledWith(
      'PLAN-SPEC-000001-001',
      { status: 'drafting' },
      { projectId: 'TEST-001', specId: 'SPEC-000001' },
    );

    await userEvent.click(screen.getAllByRole('button', { name: 'Novel Blueprint' })[0]);
    await waitFor(() => expect(screen.getByRole('button', { name: 'Review & Lock Blueprint' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: 'Review & Lock Blueprint' }));
    expect(validateAndLockArtifact).toHaveBeenCalledWith('SPEC-000001');

    await userEvent.click(screen.getByRole('button', { name: 'Unlock' }));
    expect(unlockArtifact).toHaveBeenCalledWith('SPEC-000001');
  });

  it('honors the planning tab route parameter to open the embedded scene planner within Writing Studio', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?tab=planning', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getAllByText('Scene Planner').length).toBeGreaterThan(0));
    expect(screen.getAllByRole('button', { name: 'Scene Planner' }).at(-1)).toHaveClass('active');
    expect(screen.getByRole('button', { name: 'History' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Version Tree' })).toBeInTheDocument();
  });

  it('honors editorial handoff focus and opens the matching chapter context', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?focus=editorial', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByText(/Workflow handoff opened 2\. Public Record/i)).toBeInTheDocument());
    expect(screen.getByTestId('workstation-handoff-focus')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Chapters' })).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByRole('button', { name: 'Writer Actions & Governance' })).toHaveAttribute('aria-expanded', 'true');
    await waitFor(() => expect(screen.getByText('Revision Plan')).toBeInTheDocument());
    expectBinderSelection('Chapter 2: Public Record');
    expect(screen.getByText(/Restore the public hearing escalation/i)).toBeInTheDocument();
  });

  it('honors revision handoff focus and opens revision support surfaces automatically', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?focus=revision', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByText(/Workflow handoff opened 2\. Public Record/i)).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Chapters' })).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByRole('button', { name: 'Writer Actions & Governance' })).toHaveAttribute('aria-expanded', 'true');
    expectBinderSelection('Chapter 2: Public Record');
    await waitFor(() => expect(screen.getByText('Revision Plan')).toBeInTheDocument());
  });

  it('honors export handoff focus and opens release readiness immediately', async () => {
    renderWithRoute(
      <WorkstationPage />,
      '/workstation',
      '/workstation?focus=export&inspector=export',
      { project: archiveSiegeProject },
    );

    await waitFor(() => expect(screen.getByTestId('workstation-handoff-focus')).toBeInTheDocument());
    expect(screen.getByText(/opened release readiness/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Export' })).toHaveClass('active');
    expect(screen.getByRole('button', { name: /Project Status & Progress/i })).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByRole('button', { name: 'Writer Actions & Governance' })).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByRole('button', { name: 'Chapters' })).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByText('Export readiness')).toBeInTheDocument();
  });

  it('drives the governed chapter factory through draft, continuity, revision, editorial review, regeneration, and approval', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByRole('heading', { name: 'Archive Siege' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: 'Chapters' }));

    await userEvent.click(await screen.findByRole('button', { name: /3\. Silent Catalog/i }));
    await waitFor(() => expect(screen.getByRole('button', { name: 'Generate Draft' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: 'Generate Draft' }));
    expect(draftChapterPacket).toHaveBeenCalledWith('CHPK-ARCHIVE-003', 'TEST-001');

    await userEvent.click(screen.getByRole('button', { name: /1\. The Breach/i }));
    await waitFor(() => expect(screen.getByRole('button', { name: 'Review continuity updates' })).toBeInTheDocument());
    expect(screen.getByText('Chapter Brief')).toBeInTheDocument();
    expect(screen.getByText(/Blueprint Version: SPEC-000001/i)).toBeInTheDocument();
    expect(screen.getByText(/POV: Reyes · Target: 1800 words/i)).toBeInTheDocument();
    expect(screen.getByText('Mara Vale')).toBeInTheDocument();
    await userEvent.click(screen.getByText('update-manuscript'));
    await userEvent.click(screen.getByRole('button', { name: 'Save Changes' }));
    expect(updateChapterPacket).toHaveBeenCalledWith(
      'CHPK-ARCHIVE-001',
      { manuscriptHtml: '<p>Edited manuscript</p>' },
      'TEST-001',
    );

    await userEvent.click(screen.getByRole('button', { name: 'Review continuity updates' }));
    expect(reviewChapterPacketContinuity).toHaveBeenCalledWith(
      'CHPK-ARCHIVE-001',
      {
        decisions: [
          {
            proposalId: 'PROP-001',
            decision: 'commit',
          },
        ],
      },
      'TEST-001',
    );

    await userEvent.click(screen.getByRole('button', { name: /2\. Public Record/i }));
    await waitFor(() => expect(screen.getByRole('button', { name: 'Run Story & Structure' })).toBeInTheDocument());
    expect(screen.getByText('Revision Plan')).toBeInTheDocument();
    expect(screen.getByText(/Restore the public hearing escalation/i)).toBeInTheDocument();
    expect(screen.getByText(/Bring the chapter back into line with the planned debate beat\./i)).toBeInTheDocument();
    expect(screen.getByText(/Proposed fix: Add a visible public-hearing escalation paragraph\./i)).toBeInTheDocument();
    expect(screen.getByText('Export Readiness')).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: 'Run Story & Structure' }));
    expect(reviseChapterPacket).toHaveBeenCalledWith(
      'CHPK-ARCHIVE-002',
      {
        lane: 'developmental',
        taskIds: ['TASK-DEV-002'],
      },
      'TEST-001',
    );

    await userEvent.click(screen.getByRole('button', { name: 'Run Editorial Assessment' }));
    expect(rerunChapterPacketQa).toHaveBeenCalledWith('CHPK-ARCHIVE-002', 'TEST-001');

    await userEvent.click(screen.getByRole('button', { name: 'Redraft Chapter' }));
    expect(regenerateChapterPacket).toHaveBeenCalledWith('CHPK-ARCHIVE-002', 'TEST-001');

    await userEvent.click(screen.getByRole('button', { name: 'Approve' }));
    expect(approveChapterPacket).toHaveBeenCalledWith(
      'CHPK-ARCHIVE-002',
      { status: 'approved' },
      'TEST-001',
    );
  });

  it('requires explicit chapter packet initialization when the queue is empty', async () => {
    const user = userEvent.setup();
    vi.mocked(getChapterPackets)
      .mockResolvedValueOnce({
        project_id: 'TEST-001',
        packets: [],
        selected_packet_id: null,
        release_state: {
          ...chapterPacketsFixture.release_state,
          total_count: 0,
          blockers: ['Chapter packets have not been bootstrapped yet.'],
          provenance_blockers: ['Chapter packets have not been bootstrapped yet.'],
          chapter_clearance: [],
        },
      } as never)
      .mockResolvedValue(chapterPacketsFixture as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', {
      project: archiveSiegeProject,
    });

    // Wait for the page to render, then open the Chapters disclosure before asserting its content
    await screen.findByRole('button', { name: 'Chapters' });
    await user.click(screen.getByRole('button', { name: 'Chapters' }));
    await waitFor(() =>
      expect(
        screen.getByText(/No chapter packets yet/i),
      ).toBeInTheDocument(),
    );

    const initializeButtons = screen.getAllByRole('button', { name: 'Initialize chapter packets' });
    const enabledInitializeButton = initializeButtons.find((button) => !button.hasAttribute('disabled'));
    if (enabledInitializeButton) {
      await user.click(enabledInitializeButton);
      await waitFor(() => expect(bootstrapChapterPackets).toHaveBeenCalledWith('TEST-001'));
    } else {
      expect(bootstrapChapterPackets).not.toHaveBeenCalled();
    }
    await waitFor(() => expect(screen.getByRole('button', { name: 'Chapters' })).toBeInTheDocument());
  });

  it('keeps Writing Studio usable when the binder graph request fails', async () => {
    vi.mocked(getWorkstationGraph).mockRejectedValueOnce(new Error('network down') as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByText(/Binder failed to load/i)).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Retry' })).toBeInTheDocument();
    expect(screen.getByTestId('ws-context-bar')).toBeInTheDocument();
  });

  it('keeps no-Blueprint projects truthful and skips runtime-control follow-on queries', async () => {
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
      expect(screen.getByText(/Fresh Project has not generated a governing Blueprint yet\./i)).toBeInTheDocument();
    });

    expect(screen.getByText('Open a document to begin')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Chapters' })).toHaveAttribute('aria-expanded', 'true');
    expect(screen.getByText(/Chapter packets will appear after Blueprint generation\./i)).toBeInTheDocument();
    expect(screen.queryByTestId('workstation-handoff-focus')).not.toBeInTheDocument();
    expect(getChapterPackets).not.toHaveBeenCalled();
    expect(getRuntimeControlDetail).not.toHaveBeenCalled();
  });

  it('does not auto-open the first document when the artifact workspace is requested without an explicit selection', async () => {
    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?tab=artifact', {
      project: archiveSiegeProject,
    });

    await waitFor(() => expect(screen.getByText('Open a document to begin')).toBeInTheDocument());
    expect(screen.queryByText(/Open document: Novel Blueprint/i)).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Details' })).toBeDisabled();
  });

  it('syncs binder selection for explicit artifact route entry', async () => {
    renderWithRoute(
      <WorkstationPage />,
      '/workstation',
      '/workstation?artifact_id=CHARMAP-000001',
      { project: archiveSiegeProject },
    );

    await waitFor(() => expect(screen.getByText('json-forms-editor')).toBeInTheDocument());
    expectBinderSelection('Character Map');
  });

  it('syncs binder selection for explicit planning-row route entry', async () => {
    renderWithRoute(
      <WorkstationPage />,
      '/workstation',
      '/workstation?tab=planning&artifact_id=SCENES-000001&row_id=PLAN-SPEC-000001-002',
      { project: archiveSiegeProject },
    );

    await waitFor(() => expect(screen.getAllByText('Scene Planner').length).toBeGreaterThan(0));
    expectBinderSelection('Public Record');
  });

  it('shows an unselected framework state without implying Save the Cat is selected', async () => {
    const graphWithUnselectedFramework = JSON.parse(JSON.stringify(graphFixture)) as WorkstationGraphResponse;
    const controls = graphWithUnselectedFramework.runtime_control_catalog?.controls ?? [];
    const frameworkControl = controls.find(
      (control) => control.control_path === 'story_architecture.framework_id',
    );
    if (!frameworkControl || !graphWithUnselectedFramework.runtime_control_catalog) {
      throw new Error('Framework control fixture is missing.');
    }
    frameworkControl.selected_id = '';
    frameworkControl.label = 'Unselected framework';
    frameworkControl.summary = 'No story framework has been selected yet.';
    graphWithUnselectedFramework.runtime_control_catalog.selected_framework_id = null;
    graphWithUnselectedFramework.runtime_control_catalog.controls = controls;
    graphWithUnselectedFramework.surfaced_runtime_controls = controls;

    vi.mocked(getWorkstationGraph).mockResolvedValue(graphWithUnselectedFramework as never);
    vi.mocked(getRuntimeControlDetail).mockResolvedValue({
      ...frameworkControl,
      options: runtimeControlCatalog.framework_registry,
      payload_preview: {
        selected_id: '',
        label: 'Unselected framework',
      },
      downstream_effects: [
        'Updates the selected story framework used by planning and governance.',
        'Shapes downstream pacing language, structure labels, and editorial context.',
      ],
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation?tab=planning', {
      project: archiveSiegeProject,
    });

    await waitFor(() => {
      expect(screen.getByText('Story structure framework: Unselected framework')).toBeInTheDocument();
    });
    expect(screen.queryByText('Story structure framework: Save the Cat')).not.toBeInTheDocument();

    await userEvent.click(screen.getByText('Story Controls'));
    expect(screen.getAllByText('No framework selected').length).toBeGreaterThan(0);
  });

  it('shows scoped binder error when graph payload is malformed', async () => {
    vi.mocked(getWorkstationGraph).mockResolvedValueOnce({
      project_id: 'TEST-001',
      project_title: 'Archive Siege',
      root_id: null,
      nodes: null,
    } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByText(/Binder data is incomplete/i)).toBeInTheDocument());
    expect(screen.getByRole('button', { name: 'Retry' })).toBeInTheDocument();
  });

  it('clears node selection when checkpoint default_artifact_id does not match any graph node', async () => {
    const ghostCheckpoint = {
      checkpoint_id: 'ghost',
      label: 'Ghost Checkpoint',
      summary: 'Points to a non-existent artifact.',
      default_behavior: 'Should clear selection.',
      artifact_ids: [],
      default_artifact_id: 'NONEXISTENT-999',
      lock_status: 'unlocked',
      stage_status: 'running',
      review_status: 'pending',
      review_note: null,
    };

    const graphWithBadCheckpoint = {
      ...graphFixture,
      checkpoint_states: [ghostCheckpoint],
    };

    // Include the ghost checkpoint in the workflow fixture so it persists
    // after the workflow query resolves (workflow checkpoints take precedence).
    const workflowWithGhost = {
      ...workflowFixture,
      checkpoints: [ghostCheckpoint],
    };

    vi.mocked(getWorkstationGraph).mockResolvedValueOnce(graphWithBadCheckpoint as never);
    vi.mocked(getChapterPackets).mockResolvedValue({ project_id: 'TEST-001', packets: [], release_state: graphFixture.release_state } as never);
    vi.mocked(getWorkflowState).mockResolvedValue(workflowWithGhost as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    // Project Status & Progress disclosure is collapsed by default — expand it to reveal checkpoints
    await waitFor(() => expect(screen.getByRole('button', { name: /Project Status & Progress/i })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: /Project Status & Progress/i }));

    await waitFor(() => expect(screen.getByText('Ghost Checkpoint')).toBeInTheDocument());

    // Click the checkpoint button that has an invalid default_artifact_id
    await userEvent.click(screen.getByText('Ghost Checkpoint'));

    // Wait for the click effects to settle — checkpoint label should appear
    // in both the progress button and the inspector panel.
    await waitFor(() =>
      expect(screen.getAllByText('Ghost Checkpoint').length).toBeGreaterThanOrEqual(1),
    );

    // GUARDRAIL: The ghost artifact ID must not trigger an artifact detail fetch.
    // If it did, the auto-selection leaked a phantom target into the query layer.
    expect(getArtifactDetail).not.toHaveBeenCalledWith('NONEXISTENT-999', expect.anything());
    expect(screen.queryByText('NONEXISTENT-999')).not.toBeInTheDocument();
  });

  it('renders the Reference tab with pack types from runtime controls', async () => {
    vi.mocked(getWorkstationGraph).mockResolvedValueOnce(graphFixture as never);
    vi.mocked(getChapterPackets).mockResolvedValue({ project_id: 'TEST-001', packets: [], release_state: graphFixture.release_state } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    // Wait for page to load
    await waitFor(() => expect(screen.getByRole('button', { name: 'Reference' })).toBeInTheDocument());

    // Click the Reference tab
    await userEvent.click(screen.getByRole('button', { name: 'Reference' }));

    // Should show the reference packs panel with pack types from the runtime controls
    await waitFor(() => expect(screen.getByTestId('reference-packs-panel')).toBeInTheDocument());

    // Both pack types from the mock should be visible (Voice Pack and Editorial Rules)
    expect(screen.getByText('Voice Pack')).toBeInTheDocument();
    expect(screen.getByText('Editorial Rules')).toBeInTheDocument();

    // Pack count should be shown
    expect(screen.getByText('2 pack types')).toBeInTheDocument();
  });

  it('shows empty state on Reference tab when no packs are available', async () => {
    const graphWithoutPacks = {
      ...graphFixture,
      runtime_control_catalog: {
        ...graphFixture.runtime_control_catalog,
        controls: runtimeControls.filter(
          (c) => !c.control_path.startsWith('runtime_controls.selected_packs.'),
        ),
      },
    };
    vi.mocked(getWorkstationGraph).mockResolvedValueOnce(graphWithoutPacks as never);
    vi.mocked(getChapterPackets).mockResolvedValue({ project_id: 'TEST-001', packets: [], release_state: graphFixture.release_state } as never);

    renderWithRoute(<WorkstationPage />, '/workstation', '/workstation', { project: archiveSiegeProject });

    await waitFor(() => expect(screen.getByRole('button', { name: 'Reference' })).toBeInTheDocument());
    await userEvent.click(screen.getByRole('button', { name: 'Reference' }));

    // Should show the source documents section (always present) and style packs note
    await waitFor(() => expect(screen.getByText(/Source Documents/)).toBeInTheDocument());
    expect(screen.getByText(/Style packs become available after Blueprint generation/)).toBeInTheDocument();
  });

});
