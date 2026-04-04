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
    default: return 'warning';
  }
}

function reconcileVariant(state: string): 'success' | 'warning' | 'error' | 'info' | 'neutral' {
  switch (state) {
    case 'not_required': return 'neutral';
    case 'required': return 'warning';
    case 'in_progress': return 'info';
    case 'completed': return 'success';
    default: return 'warning';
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

  if (compact) {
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
            label={formatGoverningState(governingState)}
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

  return (
    <div className="governance-summary" data-testid="governance-summary">
      {workflowMode && (
        <article className="governance-card governance-card--info">
          <p className="governance-card-title">Workflow mode</p>
          <p className="governance-card-value">{formatWorkflowMode(workflowMode)}</p>
        </article>
      )}
      {governingState && (
        <article className={`governance-card governance-card--${governingState === 'locked' ? 'locked' : governingState === 'governing' ? 'success' : 'neutral'}`}>
          <p className="governance-card-title">Governance state</p>
          <p className="governance-card-value">{formatGoverningState(governingState)}</p>
        </article>
      )}
      {freshnessState && (
        <article className={`governance-card governance-card--${freshnessVariant(freshnessState)}`}>
          <p className="governance-card-title">Freshness</p>
          <p className="governance-card-value">{formatFreshnessState(freshnessState)}</p>
        </article>
      )}
      {reconcileState && (
        <article className={`governance-card governance-card--${reconcileVariant(reconcileState)}`}>
          <p className="governance-card-title">Reconcile</p>
          <p className="governance-card-value">{formatReconcileState(reconcileState)}</p>
        </article>
      )}
    </div>
  );
}
