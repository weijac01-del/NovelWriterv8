/**
 * ImpactSummary — renders a compact list of dependency impacts for a document.
 *
 * Surfaces stale / impacted / conflicting documents and their reconcile status
 * so writers can see downstream consequences without navigating the full graph.
 */

import { Link } from 'react-router-dom';
import { Badge } from './Badge';
import {
  formatFreshnessState,
  formatReconcileState,
  formatDependencyRelation,
  formatImpactLevel,
} from '../../utils/displayLabels';
import { buildProjectPath } from '../../utils/projectRoutes';

interface DependencyItem {
  document_id: string;
  document_type?: string;
  relation?: string;
  impact_level?: string;
  freshness_state?: string;
  reconcile_state?: string;
  summary?: string;
  needs_review?: boolean;
  needs_reconcile?: boolean;
  impact_summary?: string;
  impacted_surfaces?: Array<{
    surface: 'workflow' | 'writing-studio' | 'analytics';
    label: string;
    path: string;
  }>;
}

interface ImpactSummaryProps {
  dependencies: DependencyItem[];
  title?: string;
  projectId?: string | null;
  showSurfaceLinks?: boolean;
}

function freshnessVariant(state: string): 'success' | 'warning' | 'error' | 'neutral' {
  switch (state) {
    case 'fresh': return 'success';
    case 'impacted': return 'warning';
    case 'stale': return 'error';
    case 'conflicting': return 'error';
    default: return 'warning';
  }
}

export function ImpactSummary({
  dependencies,
  title = 'Linked Documents',
  projectId,
  showSurfaceLinks = false,
}: ImpactSummaryProps) {
  if (!dependencies || dependencies.length === 0) return null;

  const impactedDeps = dependencies.filter(
    (d) => d.freshness_state && d.freshness_state !== 'fresh',
  );
  const reconcileRequired = dependencies.filter(
    (d) => d.needs_reconcile || d.reconcile_state === 'required' || d.reconcile_state === 'in_progress',
  );

  return (
    <div className="card" data-testid="impact-summary">
      <h3 className="text-sm font-semibold mb-2">{title}</h3>
      {impactedDeps.length > 0 && (
        <div className="mb-2">
          <span className="text-xs text-muted">
            {impactedDeps.length} document{impactedDeps.length !== 1 ? 's' : ''} may need attention
          </span>
        </div>
      )}
      {reconcileRequired.length > 0 && (
        <div className="mb-2">
          <Badge
            label={`${reconcileRequired.length} reconcile action${reconcileRequired.length !== 1 ? 's' : ''} pending`}
            variant="warning"
          />
        </div>
      )}
      <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
        {dependencies.map((dep) => (
          <li
            key={dep.document_id}
            className="flex items-center gap-2 py-1"
            style={{ borderBottom: '1px solid var(--border-color, #eee)' }}
          >
            <span className="text-sm font-medium" style={{ minWidth: 80 }}>
              {dep.relation ? formatDependencyRelation(dep.relation) : '—'}
            </span>
            <span className="text-sm truncate" style={{ flex: 1 }}>
              {dep.summary || dep.document_id}
            </span>
            <div className="flex gap-1">
              {dep.freshness_state && (
                <Badge
                  label={formatFreshnessState(dep.freshness_state)}
                  variant={freshnessVariant(dep.freshness_state)}
                />
              )}
              {dep.impact_level && dep.impact_level !== 'advisory' && (
                <Badge
                  label={formatImpactLevel(dep.impact_level)}
                  variant={dep.impact_level === 'blocking' || dep.impact_level === 'export_critical' ? 'error' : 'warning'}
                />
              )}
              {dep.reconcile_state && dep.reconcile_state !== 'not_required' && (
                <Badge
                  label={formatReconcileState(dep.reconcile_state)}
                  variant={dep.reconcile_state === 'required' ? 'warning' : 'info'}
                />
              )}
              {(dep.needs_reconcile || dep.needs_review || (dep.freshness_state && dep.freshness_state !== 'fresh')) && (
                <Badge
                  label={dep.needs_reconcile ? 'Needs Reconcile' : 'Needs Review'}
                  variant={dep.needs_reconcile ? 'warning' : 'info'}
                />
              )}
            </div>
            {dep.impact_summary && (
              <p className="text-xs text-muted" style={{ margin: '4px 0 2px 88px', width: '100%' }}>
                {dep.impact_summary}
              </p>
            )}
          </li>
        ))}
      </ul>
      {showSurfaceLinks && (
        <div className="mt-3 flex gap-2 flex-wrap">
          <span className="text-xs text-muted">Review impacted surfaces:</span>
          <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/runs', projectId ?? undefined)}>Workflow History</Link>
          <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/workstation', projectId ?? undefined)}>Writing Studio</Link>
          <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/analytics', projectId ?? undefined)}>Progress &amp; Quality</Link>
        </div>
      )}
    </div>
  );
}
