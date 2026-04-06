import { describe, expect, it } from 'vitest';
import {
  formatStageLabel,
  formatArtifactType,
  formatQAStatus,
  formatLockStatus,
  formatWorkflowMode,
  formatWorkflowModeNote,
  formatWorkflowStatus,
  formatProposalStatus,
  formatRevisionTaskStatus,
  formatPlanningModel,
  STAGE_LABELS,
  ARTIFACT_TYPE_LABELS,
} from '../utils/displayLabels';

describe('displayLabels utilities', () => {
  describe('formatStageLabel', () => {
    it('returns mapped human-readable label for known stage keys', () => {
      expect(formatStageLabel('concept_generation')).toBe('Concept Development');
      expect(formatStageLabel('spec_generation')).toBe('Novel Blueprint');
      expect(formatStageLabel('qa_evaluation')).toBe('Editorial Assessment');
      expect(formatStageLabel('continuity_update')).toBe('Continuity Check');
      expect(formatStageLabel('planning')).toBe('Planning Board');
      expect(formatStageLabel('revision')).toBe('Revision Plan');
    });

    it('returns warning label for unknown stage keys instead of title-casing', () => {
      expect(formatStageLabel('some_unknown_stage')).toBe('[Unknown stage: some_unknown_stage]');
      expect(formatStageLabel('my_custom_step')).toBe('[Unknown stage: my_custom_step]');
    });

    it('covers every key in STAGE_LABELS map', () => {
      for (const key of Object.keys(STAGE_LABELS)) {
        expect(formatStageLabel(key)).toBe(STAGE_LABELS[key]);
      }
    });
  });

  describe('formatArtifactType', () => {
    it('returns mapped human-readable label for known artifact types', () => {
      expect(formatArtifactType('novel_spec')).toBe('Novel Blueprint');
      expect(formatArtifactType('chapter_draft')).toBe('Chapter Draft');
      expect(formatArtifactType('qa_evaluation')).toBe('Editorial Assessment');
      expect(formatArtifactType('continuity_ledger')).toBe('Continuity Record');
      expect(formatArtifactType('revision')).toBe('Revision Plan');
    });

    it('returns warning label for unknown artifact types instead of title-casing', () => {
      expect(formatArtifactType('my_custom_artifact')).toBe('[Unknown type: my_custom_artifact]');
    });

    it('covers every key in ARTIFACT_TYPE_LABELS map', () => {
      for (const key of Object.keys(ARTIFACT_TYPE_LABELS)) {
        expect(formatArtifactType(key)).toBe(ARTIFACT_TYPE_LABELS[key]);
      }
    });
  });

  describe('formatQAStatus', () => {
    it('maps pass/fail to writer-friendly labels', () => {
      expect(formatQAStatus('pass')).toBe('Passed');
      expect(formatQAStatus('fail')).toBe('Failed');
    });

    it('returns warning label for unknown QA statuses instead of title-casing', () => {
      expect(formatQAStatus('in_progress')).toBe('[Unknown editorial review status: in_progress]');
      expect(formatQAStatus('pending')).toBe('[Unknown editorial review status: pending]');
    });
  });

  describe('formatLockStatus', () => {
    it('capitalizes known lock statuses', () => {
      expect(formatLockStatus('locked')).toBe('Locked');
      expect(formatLockStatus('unlocked')).toBe('Unlocked');
    });

    it('returns writer-facing fallback copy for unknown lock states', () => {
      expect(formatLockStatus('unknown')).toBe('Lock status unavailable');
      expect(formatLockStatus('partially_locked')).toBe('Lock status needs review');
    });
  });

  describe('workflow mode labels', () => {
    it('maps canonical mode keys to writer-facing labels', () => {
      expect(formatWorkflowMode('hybrid')).toBe('Hybrid');
      expect(formatWorkflowMode('quick_draft')).toBe('Quick Draft');
      expect(formatWorkflowMode('heavy_outliner')).toBe('Heavy Outliner');
    });

    it('provides governance-aware mode notes', () => {
      expect(formatWorkflowModeNote('hybrid', true)).toContain('Hybrid is the accepted default mode');
      expect(formatWorkflowModeNote('quick_draft')).toContain('strongest lock posture');
    });
  });

  describe('formatWorkflowStatus', () => {
    it('maps known workflow status values to writer-facing labels', () => {
      expect(formatWorkflowStatus('completed')).toBe('Completed');
      expect(formatWorkflowStatus('running')).toBe('In Progress');
      expect(formatWorkflowStatus('failed')).toBe('Failed');
      expect(formatWorkflowStatus('pending')).toBe('Pending');
      expect(formatWorkflowStatus('ready')).toBe('Ready');
      expect(formatWorkflowStatus('unknown')).toBe('Status unavailable');
    });

    it('returns warning copy for unmapped status values', () => {
      expect(formatWorkflowStatus('some_new_state')).toBe('Status needs review');
    });
  });

  describe('formatProposalStatus', () => {
    it('maps continuity proposal status values to writer-facing labels', () => {
      expect(formatProposalStatus('pending')).toBe('Pending Review');
      expect(formatProposalStatus('committed')).toBe('Committed');
      expect(formatProposalStatus('rejected')).toBe('Rejected');
    });

    it('returns warning label for unknown proposal status', () => {
      expect(formatProposalStatus('unknown_state')).toBe('[Unknown proposal status: unknown_state]');
    });
  });

  describe('formatRevisionTaskStatus', () => {
    it('maps revision task status values to writer-facing labels', () => {
      expect(formatRevisionTaskStatus('pending')).toBe('Pending');
      expect(formatRevisionTaskStatus('in_progress')).toBe('In Progress');
      expect(formatRevisionTaskStatus('completed')).toBe('Completed');
      expect(formatRevisionTaskStatus('rejected')).toBe('Rejected');
    });

    it('returns warning label for unknown revision task status', () => {
      expect(formatRevisionTaskStatus('some_unknown_status')).toBe('[Unknown revision task status: some_unknown_status]');
    });
  });

  describe('formatPlanningModel', () => {
    it('maps planning model internal keys to writer-facing labels', () => {
      expect(formatPlanningModel('scene_plan')).toBe('Scene Planning');
      expect(formatPlanningModel('binder')).toBe('Binder Planning');
      expect(formatPlanningModel('outline')).toBe('Outline Planning');
    });

    it('never exposes the raw internal key scene_plan to writers', () => {
      // The internal key 'scene_plan' must not pass through as-is
      expect(formatPlanningModel('scene_plan')).not.toBe('scene_plan');
      expect(formatPlanningModel('scene_plan')).not.toContain('_');
    });

    it('returns warning label for unknown planning model keys', () => {
      expect(formatPlanningModel('unknown_model')).toBe('[Unknown planning model: unknown_model]');
    });
  });
});
