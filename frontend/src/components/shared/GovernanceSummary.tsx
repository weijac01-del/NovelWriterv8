/**
 * GovernanceSummary — renders a compact freshness / reconcile / governance
 * status bar for documents and dependency relationships.
 *
 * This component makes dependency consequences visible without requiring
 * the user to understand the underlying graph model.
 */

import { Badge } from './Badge';
import {
  formatFreshnessState,
  formatReconcileState,
  formatGoverningState,
  formatWorkflowMode,
} from '../../utils/displayLabels';

interface GovernanceSummaryProps {
  freshnessState?: string | null;
  reconcileState?: string | null;
  governingState?: string | null;
  workflowMode?: string | null;
  compact?: boolean;
}

function freshnessVariant(state: string): 'success' | 'warning' | 'error' | 'info' | 'neutral' {
  switch (state) {
    case 'fresh': return 'success';
    case 'impacted': return 'warning';
    case 'stale': return 'error';
    case 'conflicting': return 'error';
    default: return 'neutral';
  }
}

function reconcileVariant(state: string): 'success' | 'warning' | 'error' | 'info' | 'neutral' {
  switch (state) {
    case 'not_required': return 'neutral';
    case 'required': return 'warning';
    case 'in_progress': return 'info';
    case 'completed': return 'success';
    default: return 'neutral';
  }
}

export function GovernanceSummary({
  freshnessState,
  reconcileState,
  governingState,
  workflowMode,
  compact = false,
}: GovernanceSummaryProps) {
  if (!freshnessState && !reconcileState && !governingState && !workflowMode) {
    return null;
  }

  const items = [
    workflowMode ? {
      key: 'mode',
      title: 'Workflow mode',
      value: formatWorkflowMode(workflowMode),
      detail: 'The active governance posture for this document.',
      variant: 'info' as const,
    } : null,
    governingState ? {
      key: 'governing',
      title: 'Document state',
      value: formatGoverningState(governingState),
      detail: governingState === 'locked'
        ? 'This version is serving as the governing baseline.'
        : 'This document can still change before the next governed step.',
      variant: (governingState === 'locked' ? 'locked' : governingState === 'governing' ? 'success' : 'neutral') as const,
    } : null,
    freshnessState && freshnessState !== 'fresh' ? {
      key: 'freshness',
      title: 'Downstream freshness',
      value: formatFreshnessState(freshnessState),
      detail: 'Signals whether linked work is still aligned with this document.',
      variant: freshnessVariant(freshnessState),
    } : null,
    reconcileState && reconcileState !== 'not_required' ? {
      key: 'reconcile',
      title: 'Reconcile status',
      value: formatReconcileState(reconcileState),
      detail: 'Shows whether follow-on review or reconcile work is required.',
      variant: reconcileVariant(reconcileState),
    } : null,
  ].filter(Boolean) as Array<{
    key: string;
    title: string;
    value: string;
    detail: string;
    variant: 'success' | 'warning' | 'error' | 'info' | 'neutral' | 'locked';
  }>;

  if (!items.length) return null;

  if (!compact) {
    return (
      <div className="governance-summary-grid" data-testid="governance-summary">
        {items.map((item) => (
          <div key={item.key} className={`governance-summary-card governance-summary-card--${item.variant}`}>
            <span className="governance-summary-title">{item.title}</span>
            <strong className="governance-summary-value">{item.value}</strong>
            <span className="governance-summary-detail">{item.detail}</span>
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="flex gap-2 flex-wrap" data-testid="governance-summary">
      {workflowMode && (
        <Badge
          label={`Mode: ${formatWorkflowMode(workflowMode)}`}
          variant="info"
        />
      )}
      {governingState && (
        <Badge
          label={compact ? formatGoverningState(governingState) : `State: ${formatGoverningState(governingState)}`}
          variant={governingState === 'locked' ? 'locked' : governingState === 'governing' ? 'success' : 'neutral'}
        />
      )}
      {freshnessState && freshnessState !== 'fresh' && (
        <Badge
          label={formatFreshnessState(freshnessState)}
          variant={freshnessVariant(freshnessState)}
        />
      )}
      {reconcileState && reconcileState !== 'not_required' && (
        <Badge
          label={formatReconcileState(reconcileState)}
          variant={reconcileVariant(reconcileState)}
        />
      )}
    </div>
  );
}
