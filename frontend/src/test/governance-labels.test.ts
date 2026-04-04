/**
 * Tests for the Phase 3 governance display labels and GovernancePanel rendering.
 */

import { describe, it, expect } from 'vitest';
import {
  formatConsequenceType,
  formatImpactClassification,
  formatReconcileRecordStatus,
  formatImpactReportStatus,
  CONSEQUENCE_TYPE_LABELS,
  IMPACT_CLASSIFICATION_LABELS,
  RECONCILE_RECORD_STATUS_LABELS,
  IMPACT_REPORT_STATUS_LABELS,
} from '../utils/displayLabels';

describe('Phase 3 governance display labels', () => {
  describe('formatConsequenceType', () => {
    it('maps known consequence types', () => {
      expect(formatConsequenceType('hard_blocker')).toBe('Blocker');
      expect(formatConsequenceType('soft_blocker')).toBe('Soft Blocker');
      expect(formatConsequenceType('warning')).toBe('Warning');
      expect(formatConsequenceType('informational')).toBe('Info');
    });

    it('returns warning label for unknown types instead of title-casing', () => {
      expect(formatConsequenceType('something_new')).toBe('[Unknown consequence type: something_new]');
    });

    it('covers every key in CONSEQUENCE_TYPE_LABELS', () => {
      for (const key of Object.keys(CONSEQUENCE_TYPE_LABELS)) {
        expect(formatConsequenceType(key)).toBe(CONSEQUENCE_TYPE_LABELS[key]);
      }
    });
  });

  describe('formatImpactClassification', () => {
    it('maps known impact classifications', () => {
      expect(formatImpactClassification('stale')).toBe('Needs Update');
      expect(formatImpactClassification('impacted')).toBe('May Be Affected');
      expect(formatImpactClassification('conflicting')).toBe('Has Conflicts');
      expect(formatImpactClassification('blocked')).toBe('Blocked');
    });

    it('covers every key in IMPACT_CLASSIFICATION_LABELS', () => {
      for (const key of Object.keys(IMPACT_CLASSIFICATION_LABELS)) {
        expect(formatImpactClassification(key)).toBe(IMPACT_CLASSIFICATION_LABELS[key]);
      }
    });
  });

  describe('formatReconcileRecordStatus', () => {
    it('maps known reconcile record statuses', () => {
      expect(formatReconcileRecordStatus('created')).toBe('New');
      expect(formatReconcileRecordStatus('visible')).toBe('Visible');
      expect(formatReconcileRecordStatus('pending')).toBe('Pending');
      expect(formatReconcileRecordStatus('in_progress')).toBe('In Progress');
      expect(formatReconcileRecordStatus('resolved')).toBe('Resolved');
      expect(formatReconcileRecordStatus('dismissed')).toBe('Dismissed');
      expect(formatReconcileRecordStatus('re_opened')).toBe('Re-opened');
    });

    it('covers every key in RECONCILE_RECORD_STATUS_LABELS', () => {
      for (const key of Object.keys(RECONCILE_RECORD_STATUS_LABELS)) {
        expect(formatReconcileRecordStatus(key)).toBe(RECONCILE_RECORD_STATUS_LABELS[key]);
      }
    });
  });

  describe('formatImpactReportStatus', () => {
    it('maps known impact report statuses', () => {
      expect(formatImpactReportStatus('open')).toBe('Open');
      expect(formatImpactReportStatus('partially_resolved')).toBe('Partially Resolved');
      expect(formatImpactReportStatus('resolved')).toBe('Resolved');
    });

    it('covers every key in IMPACT_REPORT_STATUS_LABELS', () => {
      for (const key of Object.keys(IMPACT_REPORT_STATUS_LABELS)) {
        expect(formatImpactReportStatus(key)).toBe(IMPACT_REPORT_STATUS_LABELS[key]);
      }
    });
  });
});
