import { useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import {
  getArtifactDetail,
  validateArtifact,
  lockArtifact,
  unlockArtifact,
  getArtifactHistory,
  getArtifactLineage,
  getArtifactDiff,
} from '../api/client';
import { useAppStore } from '../store/appStore';
import { Tabs } from '../components/shared/Tabs';
import { Badge } from '../components/shared/Badge';
import { Card } from '../components/shared/Card';
import { MetadataRow } from '../components/shared/MetadataRow';
import { DiffPanel } from '../components/shared/DiffPanel';
import { ValidationCallout } from '../components/shared/ValidationCallout';
import { RevisionTimeline } from '../components/shared/RevisionTimeline';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { ConfirmDialog } from '../components/shared/ConfirmDialog';
import type { ValidationError } from '../types/api';

const ARTIFACT_TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'raw', label: 'Raw' },
  { id: 'validation', label: 'Validation' },
  { id: 'history', label: 'History' },
  { id: 'lineage', label: 'Lineage' },
  { id: 'diff', label: 'Diff' },
];

export function ArtifactDetailPage() {
  const { artifactId } = useParams<{ artifactId: string }>();
  const navigate = useNavigate();
  const addToast = useAppStore((s) => s.addToast);

  const [activeTab, setActiveTab] = useState('overview');
  const [validationErrors, setValidationErrors] = useState<ValidationError[]>([]);
  const [isValid, setIsValid] = useState<boolean | null>(null);
  const [diffRevision, setDiffRevision] = useState('');
  const [confirmLock, setConfirmLock] = useState<'lock' | 'unlock' | null>(null);

  const artifactQuery = useQuery({
    queryKey: ['artifact', artifactId],
    queryFn: () => getArtifactDetail(artifactId!),
    enabled: !!artifactId,
  });

  const historyQuery = useQuery({
    queryKey: ['artifact-history', artifactId],
    queryFn: () => getArtifactHistory(artifactId!),
    enabled: !!artifactId && (activeTab === 'history' || activeTab === 'diff'),
  });

  const lineageQuery = useQuery({
    queryKey: ['artifact-lineage', artifactId],
    queryFn: () => getArtifactLineage(artifactId!),
    enabled: !!artifactId && activeTab === 'lineage',
  });

  const diffQuery = useQuery({
    queryKey: ['diff', artifactId, diffRevision],
    queryFn: () => getArtifactDiff(artifactId!, diffRevision),
    enabled: !!artifactId && !!diffRevision && activeTab === 'diff',
  });

  const validateMutation = useMutation({
    mutationFn: () => {
      const artifact = artifactQuery.data?.artifact;
      const payload = { ...artifact } as Record<string, unknown>;
      return validateArtifact(artifactId!, payload);
    },
    onSuccess: (result) => {
      setIsValid(result.ok);
      setValidationErrors(result.errors ?? []);
      addToast(
        result.ok ? 'Validation passed' : `Validation failed with ${result.errors?.length ?? 0} errors`,
        result.ok ? 'success' : 'warning',
      );
    },
    onError: () => {
      addToast('Validation request failed', 'error');
    },
  });

  const lockMutation = useMutation({
    mutationFn: () => lockArtifact(artifactId!),
    onSuccess: () => {
      artifactQuery.refetch();
      addToast('Artifact locked', 'success');
      setConfirmLock(null);
    },
    onError: () => {
      addToast('Failed to lock artifact', 'error');
      setConfirmLock(null);
    },
  });

  const unlockMutation = useMutation({
    mutationFn: () => unlockArtifact(artifactId!),
    onSuccess: () => {
      artifactQuery.refetch();
      addToast('Artifact unlocked', 'success');
      setConfirmLock(null);
    },
    onError: () => {
      addToast('Failed to unlock artifact', 'error');
      setConfirmLock(null);
    },
  });

  if (artifactQuery.isLoading) {
    return <LoadingSpinner message="Loading artifact…" />;
  }

  if (artifactQuery.isError || !artifactQuery.data) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Failed to load artifact.</p>
        <button className="btn btn-secondary" onClick={() => artifactQuery.refetch()}>
          Retry
        </button>
      </div>
    );
  }

  const artifact = artifactQuery.data.artifact;
  const isLocked = artifact.lock_status === 'locked';
  const revisions = historyQuery.data?.revisions ?? artifact.revision_history ?? [];

  const renderOverview = () => {
    const meta = artifact.metadata;
    const payload = artifact as Record<string, unknown>;

    return (
      <div className="flex flex-col gap-6">
        {/* Core metadata */}
        <Card title="Metadata">
          <MetadataRow label="ID" value={<span className="text-mono">{meta.id}</span>} />
          <MetadataRow label="Type" value={<Badge label={meta.type} variant="neutral" />} />
          <MetadataRow label="Status" value={meta.status} />
          <MetadataRow label="Version" value={meta.version} />
          <MetadataRow label="Created" value={meta.created} />
          <MetadataRow label="Updated" value={meta.updated} />
          {meta.summary && <MetadataRow label="Summary" value={meta.summary} />}
          {meta.tags && meta.tags.length > 0 && (
            <MetadataRow
              label="Tags"
              value={
                <div className="flex gap-1">
                  {meta.tags.map((tag) => (
                    <span key={tag} className="badge badge-info">{tag}</span>
                  ))}
                </div>
              }
            />
          )}
          {meta.depends_on && meta.depends_on.length > 0 && (
            <MetadataRow
              label="Dependencies"
              value={meta.depends_on.join(', ')}
            />
          )}
        </Card>

        {/* Novel Spec specific rendering */}
        {(meta.type === 'novel_spec' || !!payload['story_architecture']) && (
          <>
            {payload['story_architecture'] ? (
              <Card title="Story Architecture">
                {renderObjectFields(payload['story_architecture'] as Record<string, unknown>)}
              </Card>
            ) : null}
            {payload['characters'] ? (
              <Card title="Characters">
                {renderArrayOrObject(payload['characters'])}
              </Card>
            ) : null}
            {payload['settings'] ? (
              <Card title="Settings">
                {renderArrayOrObject(payload['settings'])}
              </Card>
            ) : null}
            {payload['chapter_plan'] ? (
              <Card title="Chapter Plan">
                {renderArrayOrObject(payload['chapter_plan'])}
              </Card>
            ) : null}
            {payload['style_controls'] ? (
              <Card title="Style Controls">
                {renderObjectFields(payload['style_controls'] as Record<string, unknown>)}
              </Card>
            ) : null}
          </>
        )}

        {/* Generic fields for other artifact types */}
        {meta.type !== 'novel_spec' && !payload['story_architecture'] ? (
          <Card title="Payload">
            {renderObjectFields(
              Object.fromEntries(
                Object.entries(payload).filter(
                  ([k]) => k !== 'metadata' && k !== 'revision_id' && k !== 'parent_revision' &&
                    k !== 'revision_history' && k !== 'updated_by' && k !== 'updated_at' &&
                    k !== 'lock_status',
                ),
              ),
            )}
          </Card>
        ) : null}
      </div>
    );
  };

  const renderObjectFields = (obj: Record<string, unknown>) => {
    return Object.entries(obj).map(([key, value]) => (
      <MetadataRow
        key={key}
        label={key.replace(/_/g, ' ')}
        value={
          typeof value === 'object' && value !== null
            ? <pre className="code-block">{JSON.stringify(value, null, 2)}</pre>
            : String(value ?? '—')
        }
      />
    ));
  };

  const renderArrayOrObject = (data: unknown) => {
    if (Array.isArray(data)) {
      return data.map((item, i) => (
        <div key={i} className="mb-4">
          {typeof item === 'object' && item !== null ? (
            <div className="card">
              <div className="card-body">
                {renderObjectFields(item as Record<string, unknown>)}
              </div>
            </div>
          ) : (
            <MetadataRow label={`#${i + 1}`} value={String(item)} />
          )}
        </div>
      ));
    }
    if (typeof data === 'object' && data !== null) {
      return renderObjectFields(data as Record<string, unknown>);
    }
    return <pre className="code-block">{String(data)}</pre>;
  };

  const renderRaw = () => (
    <pre className="code-block">
      {JSON.stringify(artifact, null, 2)}
    </pre>
  );

  const renderValidation = () => (
    <div className="flex flex-col gap-4">
      <button
        className="btn btn-primary"
        onClick={() => validateMutation.mutate()}
        disabled={validateMutation.isPending}
      >
        {validateMutation.isPending ? 'Validating…' : '🔍 Run Validation'}
      </button>
      {isValid !== null && (
        <ValidationCallout errors={validationErrors} isValid={isValid} />
      )}
    </div>
  );

  const renderHistory = () => {
    if (historyQuery.isLoading) return <LoadingSpinner size="sm" message="Loading history…" />;

    return (
      <RevisionTimeline
        revisions={revisions}
        current={artifact.revision_id ?? ''}
        onSelect={(rev) =>
          navigate(`/compare/${encodeURIComponent(artifactId!)}/${encodeURIComponent(rev)}`)
        }
      />
    );
  };

  const renderLineage = () => {
    if (lineageQuery.isLoading) return <LoadingSpinner size="sm" message="Loading lineage…" />;

    const lineage = lineageQuery.data;
    if (!lineage) return <p className="text-muted text-sm">No lineage data available.</p>;

    return (
      <div className="lineage-tree">
        {/* Parent */}
        {lineage.parent_revision && (
          <>
            <Link
              to={`/compare/${encodeURIComponent(artifactId!)}/${encodeURIComponent(lineage.parent_revision)}`}
              className="lineage-node"
            >
              <span>⬆️</span>
              <span>Parent: {lineage.parent_revision}</span>
            </Link>
            <div className="lineage-connector">↓</div>
          </>
        )}

        {/* Current */}
        <div className="lineage-node current">
          <span>📌</span>
          <span>Current: {artifactId}</span>
        </div>

        {/* Children */}
        {lineage.children.length > 0 && (
          <>
            <div className="lineage-connector">↓</div>
            {lineage.children.map((child) => (
              <Link
                key={child}
                to={`/compare/${encodeURIComponent(artifactId!)}/${encodeURIComponent(child)}`}
                className="lineage-node"
              >
                <span>⬇️</span>
                <span>Child: {child}</span>
              </Link>
            ))}
          </>
        )}
      </div>
    );
  };

  const renderDiff = () => {
    return (
      <div className="flex flex-col gap-4">
        <div className="flex items-center gap-3">
          <select
            className="select"
            value={diffRevision}
            onChange={(e) => setDiffRevision(e.target.value)}
          >
            <option value="">Select revision to compare…</option>
            {revisions
              .filter((r) => r !== artifact.revision_id)
              .map((rev) => (
                <option key={rev} value={rev}>
                  {rev}
                </option>
              ))}
          </select>
        </div>

        {diffRevision && diffQuery.isLoading && (
          <LoadingSpinner size="sm" message="Computing diff…" />
        )}

        {diffRevision && diffQuery.data && (
          <DiffPanel diff={diffQuery.data.diff} />
        )}

        {diffRevision && diffQuery.isError && (
          <p className="text-muted">Failed to load diff.</p>
        )}

        {!diffRevision && (
          <p className="text-muted text-sm">Select a revision above to see the diff.</p>
        )}
      </div>
    );
  };

  const tabContent: Record<string, () => React.ReactNode> = {
    overview: renderOverview,
    raw: renderRaw,
    validation: renderValidation,
    history: renderHistory,
    lineage: renderLineage,
    diff: renderDiff,
  };

  return (
    <div>
      {/* Breadcrumb */}
      <div className="breadcrumb">
        <Link to="/artifacts">Artifacts</Link>
        <span className="breadcrumb-separator">/</span>
        <span>{artifactId}</span>
      </div>

      {/* Header */}
      <div className="page-header">
        <div>
          <h1 className="page-title">{artifactId}</h1>
          <div className="flex items-center gap-3 mt-2">
            <Badge label={artifact.metadata.type} variant="neutral" />
            <Badge
              label={isLocked ? 'Locked' : 'Unlocked'}
              variant={isLocked ? 'locked' : 'unlocked'}
            />
            {artifact.revision_id && (
              <span className="text-sm text-muted text-mono">
                rev: {artifact.revision_id}
              </span>
            )}
          </div>
        </div>

        {/* Action toolbar */}
        <div className="page-actions">
          <button
            className="btn btn-primary"
            onClick={() => navigate(`/editor/${encodeURIComponent(artifactId!)}`)}
          >
            ✏️ Edit
          </button>
          <button
            className="btn btn-secondary"
            onClick={() => setConfirmLock(isLocked ? 'unlock' : 'lock')}
          >
            {isLocked ? '🔓 Unlock' : '🔒 Lock'}
          </button>
          <button
            className="btn btn-secondary"
            onClick={() => validateMutation.mutate()}
            disabled={validateMutation.isPending}
          >
            ✓ Validate
          </button>
        </div>
      </div>

      {/* Tabs */}
      <Tabs tabs={ARTIFACT_TABS} activeTab={activeTab} onTabChange={setActiveTab}>
        {tabContent[activeTab]?.()}
      </Tabs>

      {/* Confirm lock/unlock dialog */}
      <ConfirmDialog
        open={confirmLock !== null}
        title={confirmLock === 'lock' ? 'Lock Artifact' : 'Unlock Artifact'}
        message={
          confirmLock === 'lock'
            ? 'Locking this artifact will prevent direct edits. You can still save as new revisions.'
            : 'Unlocking this artifact will allow direct edits. Are you sure?'
        }
        onConfirm={() => {
          if (confirmLock === 'lock') lockMutation.mutate();
          else unlockMutation.mutate();
        }}
        onCancel={() => setConfirmLock(null)}
      />
    </div>
  );
}
