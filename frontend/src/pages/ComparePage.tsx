import { useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getArtifactDetail, getArtifactDiff, getArtifactHistory } from '../api/client';
import { Card } from '../components/shared/Card';
import { MetadataRow } from '../components/shared/MetadataRow';
import { DiffPanel } from '../components/shared/DiffPanel';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import { formatLockStatus } from '../utils/displayLabels';
import '../styles/workspace-density.css';

function summarizeDiff(diff: string): { additions: number; deletions: number; changedBlocks: number } {
  let additions = 0;
  let deletions = 0;
  let changedBlocks = 0;
  const lines = diff.split('\n');
  lines.forEach((line) => {
    if (line.startsWith('+') && !line.startsWith('+++')) additions += 1;
    if (line.startsWith('-') && !line.startsWith('---')) deletions += 1;
    if (line.startsWith('@@')) changedBlocks += 1;
  });
  return { additions, deletions, changedBlocks };
}

export function ComparePage() {
  const { artifactId, otherRevision } = useParams<{ artifactId: string; otherRevision: string }>();
  const navigate = useNavigate();
  const { currentProjectId, setCurrentProject } = useResolvedProject();

  const artifactQuery = useQuery({
    queryKey: ['artifact', artifactId],
    queryFn: () => getArtifactDetail(artifactId!),
    enabled: !!artifactId,
  });

  const historyQuery = useQuery({
    queryKey: ['artifact-history', artifactId],
    queryFn: () => getArtifactHistory(artifactId!),
    enabled: !!artifactId,
  });

  const diffQuery = useQuery({
    queryKey: ['diff', artifactId, otherRevision],
    queryFn: () => getArtifactDiff(artifactId!, otherRevision!),
    enabled: !!artifactId && !!otherRevision,
  });

  useEffect(() => {
    if (!artifactQuery.data?.project_id) return;
    setCurrentProject(
      artifactQuery.data.project_id,
      artifactQuery.data.project_title ?? artifactQuery.data.project_id,
    );
  }, [artifactQuery.data?.project_id, artifactQuery.data?.project_title, setCurrentProject]);

  if (artifactQuery.isLoading || diffQuery.isLoading) return <LoadingSpinner message="Loading comparison…" />;

  if (artifactQuery.isError || diffQuery.isError) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load version comparison"
        message="Compare data is temporarily unavailable."
        detail="Retry to load revision metadata and side-by-side differences."
        action={{
          label: 'Retry',
          onClick: () => {
            artifactQuery.refetch();
            diffQuery.refetch();
          },
        }}
      />
    );
  }

  const artifact = artifactQuery.data?.artifact;
  const artifactProjectId = artifactQuery.data?.project_id ?? currentProjectId;
  const diff = diffQuery.data?.diff ?? '';
  const revisions = (historyQuery.data?.revisions ?? artifact?.revision_history ?? []).map(
    (r) => (typeof r === 'string' ? r : r.revision_id),
  );
  const revisionRows = (historyQuery.data?.revisions ?? artifact?.revision_history ?? [])
    .map((revision) => {
      if (typeof revision === 'string') {
        return { revisionId: revision, updatedAt: null, updatedBy: null, lockStatus: null };
      }
      return {
        revisionId: revision.revision_id,
        updatedAt: revision.updated_at ?? null,
        updatedBy: revision.updated_by ?? null,
        lockStatus: revision.lock_status ?? null,
      };
    })
    .filter((row) => row.revisionId);

  const comparableMetadata: Array<[string, string]> = !artifact
    ? []
    : [
      ['Document ID', artifactId ?? '—'],
      ['Type', artifact.metadata.type ?? '—'],
      ['Status', artifact.metadata.status ?? '—'],
      ['Current Revision', artifact.revision_id ?? '—'],
      ['Compared Revision', otherRevision ?? '—'],
      ['Lock State', artifact.lock_status ? formatLockStatus(artifact.lock_status) : '—'],
      ['Updated', (artifact.updated_at ?? artifact.metadata.updated ?? '—') as string],
    ];
  const comparedUpdatedAt = (artifact?.updated_at ?? artifact?.metadata.updated) as string | undefined;
  const diffSummary = summarizeDiff(diff);

  return (
    <div className="workspace-density workspace-compare-page">
      <div className="breadcrumb">
        <Link to={buildProjectPath('/artifacts', artifactProjectId)}>Documents</Link>
        <span className="breadcrumb-separator">/</span>
        <Link to={buildProjectPath(`/artifacts/${encodeURIComponent(artifactId!)}`, artifactProjectId)}>{artifactId}</Link>
        <span className="breadcrumb-separator">/</span>
        <span>Compare</span>
      </div>

      <div className="page-header">
        <div>
          <h1 className="page-title">Compare Versions</h1>
          <p className="page-subtitle">Comparing revision {artifact?.revision_id ?? 'current'} with revision {otherRevision} — see how the document changed between these versions</p>
          <p className="text-xs text-muted">
            Use this view to confirm exactly what changed before accepting, revising, or exporting the current document version.
          </p>
          {comparedUpdatedAt && (
            <p className="text-xs text-muted">
              Current version updated {new Date(comparedUpdatedAt).toLocaleString()}.
            </p>
          )}
        </div>
        <div className="page-actions">
          <select
            className="select"
            value={otherRevision}
            onChange={(e) => navigate(buildProjectPath(`/compare/${encodeURIComponent(artifactId!)}/${encodeURIComponent(e.target.value)}`, artifactProjectId))}
          >
            {(revisions.length > 0 ? revisions : [otherRevision ?? '']).map((rev) => (
              <option key={rev} value={rev}>{rev}</option>
            ))}
          </select>
          <Link to={buildProjectPath(`/artifacts/${encodeURIComponent(artifactId!)}`, artifactProjectId)} className="btn btn-secondary">← Back to Document</Link>
        </div>
      </div>

      <div className="mb-6">
        <Card title="Metadata Comparison">
          {comparableMetadata.map(([label, value]) => <MetadataRow key={label} label={label} value={value} />)}
        </Card>
      </div>

      <div className="mb-6">
        <Card title="Comparison Provenance" subtitle="Source identity for both versions being compared">
          <div className="flex flex-col gap-2">
            <div>
              <span className="text-xs font-semibold text-muted" style={{ textTransform: 'uppercase', letterSpacing: '0.05em' }}>Version A (Current)</span>
              <p className="text-sm">{artifact?.revision_id ?? '—'}</p>
              <p className="text-xs text-muted">
                {comparedUpdatedAt ? new Date(comparedUpdatedAt).toLocaleString() : 'Timestamp unavailable'}
              </p>
            </div>
            <div style={{ borderTop: '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: 8 }}>
              <span className="text-xs font-semibold text-muted" style={{ textTransform: 'uppercase', letterSpacing: '0.05em' }}>Version B (Compared)</span>
              <p className="text-sm">{otherRevision ?? '—'}</p>
              {(() => {
                const otherRow = revisionRows.find((r) => r.revisionId === otherRevision);
                return (
                  <p className="text-xs text-muted">
                    {otherRow?.updatedAt ? new Date(otherRow.updatedAt).toLocaleString() : 'Timestamp unavailable'}
                    {otherRow?.updatedBy ? ` · by ${otherRow.updatedBy}` : ''}
                  </p>
                );
              })()}
            </div>
            <p className="text-xs text-muted" style={{ marginTop: 4 }}>
              Use this provenance block to confirm which version each side of the diff came from before accepting or exporting.
            </p>
          </div>
        </Card>
      </div>

      <div className="mb-6">
        <Card title="Change Summary" subtitle="Before accepting, revising, or exporting">
          <div className="flex flex-wrap gap-2">
            <span className="badge badge-success">+ {diffSummary.additions} additions</span>
            <span className="badge badge-warning">- {diffSummary.deletions} removals</span>
            <span className="badge badge-info">{diffSummary.changedBlocks} changed section{diffSummary.changedBlocks === 1 ? '' : 's'}</span>
          </div>
          <ol className="text-sm text-muted" style={{ marginTop: 10, paddingLeft: 18 }}>
            <li>Confirm story intent is preserved for each changed section.</li>
            <li>Verify no governed constraints were unintentionally removed.</li>
            <li>If uncertain, return to Writing Studio and create a new revision before export.</li>
          </ol>
        </Card>
      </div>

      <details className="system-detail-zone">
        <summary style={{ cursor: 'pointer', fontWeight: 600, marginBottom: 8 }}>Advanced: Raw Diff</summary>
        <Card title="Raw Diff">
          <DiffPanel diff={diff} />
        </Card>
      </details>

      {revisionRows.length > 0 && (
        <div className="mt-6">
          <Card title="Revision Timeline" subtitle="Trust context for compare and acceptance decisions">
            <div className="revision-timeline">
              {revisionRows.map((row) => (
                <div key={row.revisionId} className="revision-item">
                  <span className="revision-dot" />
                  <div>
                    <div className="font-semibold text-sm">{row.revisionId}</div>
                    <div className="text-xs text-muted">
                      {(row.updatedAt ? new Date(row.updatedAt).toLocaleString() : 'Timestamp unavailable')}
                      {row.updatedBy ? ` · by ${row.updatedBy}` : ''}
                      {row.lockStatus ? ` · ${formatLockStatus(row.lockStatus)}` : ''}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}
    </div>
  );
}
