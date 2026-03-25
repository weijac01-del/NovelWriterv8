import { useParams, Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { getArtifactDetail, getArtifactDiff } from '../api/client';
import { Card } from '../components/shared/Card';
import { MetadataRow } from '../components/shared/MetadataRow';
import { DiffPanel } from '../components/shared/DiffPanel';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';

export function ComparePage() {
  const { artifactId, otherRevision } = useParams<{
    artifactId: string;
    otherRevision: string;
  }>();

  const artifactQuery = useQuery({
    queryKey: ['artifact', artifactId],
    queryFn: () => getArtifactDetail(artifactId!),
    enabled: !!artifactId,
  });

  const diffQuery = useQuery({
    queryKey: ['diff', artifactId, otherRevision],
    queryFn: () => getArtifactDiff(artifactId!, otherRevision!),
    enabled: !!artifactId && !!otherRevision,
  });

  if (artifactQuery.isLoading || diffQuery.isLoading) {
    return <LoadingSpinner message="Loading comparison…" />;
  }

  if (artifactQuery.isError || diffQuery.isError) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Failed to load comparison data.</p>
        <button className="btn btn-secondary" onClick={() => {
          artifactQuery.refetch();
          diffQuery.refetch();
        }}>
          Retry
        </button>
      </div>
    );
  }

  const artifact = artifactQuery.data?.artifact;
  const diff = diffQuery.data?.diff ?? '';

  return (
    <div>
      {/* Breadcrumb */}
      <div className="breadcrumb">
        <Link to="/artifacts">Artifacts</Link>
        <span className="breadcrumb-separator">/</span>
        <Link to={`/artifacts/${encodeURIComponent(artifactId!)}`}>{artifactId}</Link>
        <span className="breadcrumb-separator">/</span>
        <span>Compare</span>
      </div>

      <div className="page-header">
        <div>
          <h1 className="page-title">Compare Revisions</h1>
          <p className="page-subtitle">
            {artifact?.revision_id ?? 'current'} ↔ {otherRevision}
          </p>
        </div>
        <div className="page-actions">
          <Link
            to={`/artifacts/${encodeURIComponent(artifactId!)}`}
            className="btn btn-secondary"
          >
            ← Back to Artifact
          </Link>
        </div>
      </div>

      {/* Metadata comparison */}
      <div className="mb-6">
        <Card title="Metadata">
          <MetadataRow label="Artifact ID" value={artifactId ?? '—'} />
          <MetadataRow label="Type" value={artifact?.metadata.type ?? '—'} />
          <MetadataRow label="Current Revision" value={artifact?.revision_id ?? '—'} />
          <MetadataRow label="Comparing To" value={otherRevision ?? '—'} />
          <MetadataRow label="Status" value={artifact?.metadata.status ?? '—'} />
        </Card>
      </div>

      {/* Diff */}
      <Card title="Payload Diff">
        <DiffPanel diff={diff} />
      </Card>
    </div>
  );
}
