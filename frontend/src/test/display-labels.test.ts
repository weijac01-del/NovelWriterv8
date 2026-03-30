import { describe, expect, it } from 'vitest';
import {
  formatStageLabel,
  formatArtifactType,
  formatQAStatus,
  formatLockStatus,
  formatWorkflowMode,
  formatWorkflowModeNote,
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

    it('title-cases unknown stage keys as a fallback', () => {
      expect(formatStageLabel('some_unknown_stage')).toBe('Some Unknown Stage');
      expect(formatStageLabel('my_custom_step')).toBe('My Custom Step');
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

    it('title-cases unknown artifact types as a fallback', () => {
      expect(formatArtifactType('my_custom_artifact')).toBe('My Custom Artifact');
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

    it('title-cases other status strings as a fallback', () => {
      expect(formatQAStatus('in_progress')).toBe('In Progress');
      expect(formatQAStatus('pending')).toBe('Pending');
    });
  });

  describe('formatLockStatus', () => {
    it('capitalizes known lock statuses', () => {
      expect(formatLockStatus('locked')).toBe('Locked');
      expect(formatLockStatus('unlocked')).toBe('Unlocked');
    });

    it('title-cases unknown lock states as a fallback', () => {
      expect(formatLockStatus('partially_locked')).toBe('Partially Locked');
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
});
