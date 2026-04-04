/**
 * GovernancePanel — renders a project-level or document-level governance
 * dashboard showing impact reports, reconcile records, and actionable
 * consequences.
 *
 * This is the Phase 3 governance visibility surface. It replaces badge-only
 * governance with an inspectable, actionable panel that writers can use
 * to understand *what changed*, *what is affected*, *why it matters*, and
 * *what they need to do next*.
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Badge } from './Badge';
import {
  getGovernanceSummary,
  getGovernanceImpactReports,
  getGovernanceReconcileRecords,
  resolveGovernanceReconcile,
  dismissGovernanceReconcile,
  getGovernanceExportReadiness,
} from '../../api/client';
import {
  formatImpactClassification,
  formatReconcileRecordStatus,
  formatImpactReportStatus,
  formatDependencyRelation,
  formatArtifactType,
} from '../../utils/displayLabels';
import type {
  GovernanceProjectSummary,
  GovernanceImpactReport,
  GovernanceReconcileRecord,
} from '../../types/api';

interface GovernancePanelProps {
  projectId: string;
  documentId?: string;
  compact?: boolean;
}

// ---------------------------------------------------------------------------
// Severity helpers
// ---------------------------------------------------------------------------

function severityVariant(severity: string): 'error' | 'warning' | 'info' | 'neutral' {
  switch (severity) {
    case 'blocking': return 'error';
    case 'warning': return 'warning';
    case 'informational': return 'info';
    default: return 'neutral';
  }
}

function reportStatusVariant(status: string): 'error' | 'warning' | 'success' | 'neutral' {
  switch (status) {
    case 'open': return 'error';
    case 'partially_resolved': return 'warning';
    case 'resolved': return 'success';
    default: return 'neutral';
  }
}

function reconcileStatusVariant(status: string): 'error' | 'warning' | 'info' | 'success' | 'neutral' {
  switch (status) {
    case 'created':
    case 'visible':
    case 'pending':
    case 're_opened':
      return 'warning';
    case 'in_progress':
      return 'info';
    case 'resolved':
      return 'success';
    case 'dismissed':
      return 'neutral';
    default:
      return 'neutral';
  }
}

// ---------------------------------------------------------------------------
// Compact summary sub-component
// ---------------------------------------------------------------------------

function CompactGovernanceSummary({ summary }: { summary: GovernanceProjectSummary }) {
  const hasIssues = summary.blocking_count > 0 || summary.warning_count > 0 ||
    summary.unresolved_reconcile_count > 0;

  if (!hasIssues && summary.total_dependencies === 0) return null;

  return (
    <div className="flex gap-2 flex-wrap" data-testid="governance-panel-compact">
      {summary.blocking_count > 0 && (
        <Badge label={`${summary.blocking_count} Blocker${summary.blocking_count !== 1 ? 's' : ''}`} variant="error" />
      )}
      {summary.warning_count > 0 && (
        <Badge label={`${summary.warning_count} Warning${summary.warning_count !== 1 ? 's' : ''}`} variant="warning" />
      )}
      {summary.unresolved_reconcile_count > 0 && (
        <Badge label={`${summary.unresolved_reconcile_count} Reconcile Pending`} variant="warning" />
      )}
      {summary.export_blocked && (
        <Badge label="Export Blocked" variant="error" />
      )}
      {!hasIssues && summary.total_dependencies > 0 && (
        <Badge label="Governance OK" variant="success" />
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Impact report list sub-component
// ---------------------------------------------------------------------------

function ImpactReportList({ reports }: { reports: GovernanceImpactReport[] }) {
  if (reports.length === 0) {
    return <p className="text-xs text-muted">No governance impact reports are open.</p>;
  }

  return (
    <div data-testid="governance-impact-reports">
      <h4 className="text-sm font-semibold mb-2">Impact Reports</h4>
      {reports.map((report) => (
        <div key={report.report_id} className="card" style={{ marginBottom: 8, padding: 12 }}>
          <div className="flex items-center gap-2 mb-1">
            <Badge label={formatImpactReportStatus(report.status)} variant={reportStatusVariant(report.status)} />
            <span className="text-xs text-muted">{new Date(report.timestamp).toLocaleString()}</span>
          </div>
          <p className="text-sm mb-1">
            <strong>Changed:</strong>{' '}
            {formatArtifactType(report.triggering_document_type)} ({report.triggering_document_id})
          </p>
          <p className="text-xs text-muted mb-2">{report.triggering_change_description}</p>
          <p className="text-sm">{report.summary}</p>
          {report.affected_items.length > 0 && (
            <ul style={{ listStyle: 'none', padding: 0, margin: '8px 0 0 0' }}>
              {report.affected_items.map((item) => (
                <li
                  key={`${report.report_id}-${item.document_id}`}
                  className="flex items-center gap-2 py-1"
                  style={{ borderBottom: '1px solid var(--border-color, #eee)' }}
                >
                  <Badge
                    label={formatImpactClassification(item.impact_classification)}
                    variant={severityVariant(item.severity)}
                  />
                  <span className="text-sm">{formatArtifactType(item.document_type)}</span>
                  <span className="text-xs text-muted truncate" style={{ flex: 1 }}>
                    {item.document_id}
                  </span>
                  {item.resolved && <Badge label="Resolved" variant="success" />}
                </li>
              ))}
            </ul>
          )}
        </div>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Reconcile records sub-component
// ---------------------------------------------------------------------------

function ReconcileRecordList({
  records,
  projectId,
}: {
  records: GovernanceReconcileRecord[];
  projectId: string;
}) {
  const queryClient = useQueryClient();

  const resolveMutation = useMutation({
    mutationFn: ({ recordId, outcome }: { recordId: string; outcome: string }) =>
      resolveGovernanceReconcile(projectId, recordId, outcome),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['governance-reconcile', projectId] });
      queryClient.invalidateQueries({ queryKey: ['governance-summary', projectId] });
      queryClient.invalidateQueries({ queryKey: ['governance-impact-reports', projectId] });
    },
  });

  const dismissMutation = useMutation({
    mutationFn: (recordId: string) =>
      dismissGovernanceReconcile(projectId, recordId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['governance-reconcile', projectId] });
      queryClient.invalidateQueries({ queryKey: ['governance-summary', projectId] });
      queryClient.invalidateQueries({ queryKey: ['governance-impact-reports', projectId] });
    },
  });

  const unresolvedRecords = records.filter(
    (r) => !['resolved', 'dismissed'].includes(r.status),
  );
  const resolvedRecords = records.filter(
    (r) => ['resolved', 'dismissed'].includes(r.status),
  );

  if (records.length === 0) {
    return <p className="text-xs text-muted">No governance reconcile actions are currently required.</p>;
  }

  return (
    <div data-testid="governance-reconcile-records">
      <h4 className="text-sm font-semibold mb-2">
        Reconcile Actions
        {unresolvedRecords.length > 0 && (
          <Badge label={`${unresolvedRecords.length} pending`} variant="warning" />
        )}
      </h4>

      {unresolvedRecords.map((rec) => (
        <div key={rec.record_id} className="card" style={{ marginBottom: 8, padding: 12 }}>
          <div className="flex items-center gap-2 mb-1">
            <Badge
              label={formatReconcileRecordStatus(rec.status)}
              variant={reconcileStatusVariant(rec.status)}
            />
            <Badge
              label={formatDependencyRelation(rec.dependency_type)}
              variant="info"
            />
          </div>
          <p className="text-sm mb-1">
            <strong>Document:</strong> {formatArtifactType(rec.source_document_type)} ({rec.source_document_id})
          </p>
          <p className="text-sm mb-1">
            <strong>Caused by:</strong> {formatArtifactType(rec.upstream_cause_type)} ({rec.upstream_cause_id})
          </p>
          <p className="text-xs text-muted mb-2">{rec.reason}</p>
          <p className="text-xs mb-2">
            <strong>Action required:</strong> {rec.required_action}
          </p>
          <div className="flex gap-2">
            <button
              className="btn btn-sm btn-primary"
              onClick={() =>
                resolveMutation.mutate({ recordId: rec.record_id, outcome: 'Reconciled by user' })
              }
              disabled={resolveMutation.isPending}
            >
              Resolve
            </button>
            <button
              className="btn btn-sm btn-secondary"
              onClick={() => dismissMutation.mutate(rec.record_id)}
              disabled={dismissMutation.isPending}
            >
              Dismiss
            </button>
          </div>
        </div>
      ))}

      {resolvedRecords.length > 0 && (
        <details style={{ marginTop: 8 }}>
          <summary className="text-xs text-muted cursor-pointer">
            {resolvedRecords.length} resolved action{resolvedRecords.length !== 1 ? 's' : ''}
          </summary>
          {resolvedRecords.map((rec) => (
            <div key={rec.record_id} className="flex items-center gap-2 py-1 text-xs text-muted">
              <Badge label={formatReconcileRecordStatus(rec.status)} variant={reconcileStatusVariant(rec.status)} />
              <span>{rec.source_document_id}</span>
              {rec.resolution_outcome && <span>— {rec.resolution_outcome}</span>}
            </div>
          ))}
        </details>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Next Actions sub-component
// ---------------------------------------------------------------------------

function NextActions({ actions }: { actions: string[] }) {
  if (actions.length === 0) return null;
  return (
    <div data-testid="governance-next-actions" style={{ marginTop: 8 }}>
      <h4 className="text-sm font-semibold mb-1">What to Do Next</h4>
      <ul style={{ margin: 0, paddingLeft: 16 }}>
        {actions.map((action, i) => (
          <li key={i} className="text-sm" style={{ marginBottom: 2 }}>
            {action}
          </li>
        ))}
      </ul>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Export readiness sub-component
// ---------------------------------------------------------------------------

function ExportReadiness({ projectId }: { projectId: string }) {
  const { data } = useQuery({
    queryKey: ['governance-export-readiness', projectId],
    queryFn: () => getGovernanceExportReadiness(projectId),
    retry: false,
  });

  if (!data) return null;

  return (
    <div data-testid="governance-export-readiness" style={{ marginTop: 8 }}>
      <div className="flex items-center gap-2">
        <span className="text-sm font-semibold">Export Readiness:</span>
        <Badge
          label={data.ready ? 'Ready' : 'Blocked'}
          variant={data.ready ? 'success' : 'error'}
        />
      </div>
      {!data.ready && data.blocking_reasons.length > 0 && (
        <ul style={{ margin: '4px 0 0 16px', padding: 0 }}>
          {data.blocking_reasons.map((reason, i) => (
            <li key={i} className="text-xs text-muted">{reason}</li>
          ))}
        </ul>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Main GovernancePanel component
// ---------------------------------------------------------------------------

export function GovernancePanel({ projectId, documentId, compact = false }: GovernancePanelProps) {
  const summaryQuery = useQuery({
    queryKey: ['governance-summary', projectId, documentId],
    queryFn: () => getGovernanceSummary(projectId, documentId),
    retry: false,
  });

  const reportsQuery = useQuery({
    queryKey: ['governance-impact-reports', projectId],
    queryFn: () => getGovernanceImpactReports(projectId),
    enabled: !compact,
    retry: false,
  });

  const reconcileQuery = useQuery({
    queryKey: ['governance-reconcile', projectId, documentId],
    queryFn: () => getGovernanceReconcileRecords(projectId, documentId),
    enabled: !compact,
    retry: false,
  });

  // If we have no data yet, show nothing (non-blocking)
  if (!summaryQuery.data) return null;

  const summary = summaryQuery.data;

  // Compact mode: just show badges
  if (compact) {
    return <CompactGovernanceSummary summary={summary} />;
  }

  // Full mode: show everything
  return (
    <div className="card" style={{ padding: 16, marginBottom: 16 }} data-testid="governance-panel">
      <h3 className="text-sm font-semibold mb-3">Governance Status</h3>

      <CompactGovernanceSummary summary={summary} />

      <NextActions actions={summary.next_actions} />

      <ExportReadiness projectId={projectId} />

      {reportsQuery.data && (
        <div style={{ marginTop: 12 }}>
          <ImpactReportList reports={reportsQuery.data} />
        </div>
      )}

      {reconcileQuery.data && (
        <div style={{ marginTop: 12 }}>
          <ReconcileRecordList records={reconcileQuery.data} projectId={projectId} />
        </div>
      )}
    </div>
  );
}
