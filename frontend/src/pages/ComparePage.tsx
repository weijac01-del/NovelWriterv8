import { useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getArtifactDetail, getArtifactDiff, getArtifactHistory } from '../api/client';
import { Card } from '../components/shared/Card';
import { MetadataRow } from '../components/shared/MetadataRow';
import { DiffPanel } from '../components/shared/DiffPanel';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import { formatLockStatus } from '../utils/displayLabels';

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
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Failed to load comparison data.</p>
        <button className="btn btn-secondary" onClick={() => { artifactQuery.refetch(); diffQuery.refetch(); }}>Retry</button>
      </div>
    );
  }

  const artifact = artifactQuery.data?.artifact;
  const artifactProjectId = artifactQuery.data?.project_id ?? currentProjectId;
  const diff = diffQuery.data?.diff ?? '';
  const revisions = (historyQuery.data?.revisions ?? artifact?.revision_history ?? []).map(
    (r) => (typeof r === 'string' ? r : r.revision_id),
  );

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

  return (
    <div>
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

      <details className="system-detail-zone">
        <summary style={{ cursor: 'pointer', fontWeight: 600, marginBottom: 8 }}>Advanced: Raw Diff</summary>
        <Card title="Raw Diff">
          <DiffPanel diff={diff} />
        </Card>
      </details>
    </div>
  );
}
