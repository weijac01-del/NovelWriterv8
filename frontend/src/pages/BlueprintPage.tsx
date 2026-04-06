import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getArtifacts, listChildDocuments, getChildDocumentLabels } from '../api/client';
import { Badge } from '../components/shared/Badge';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import ModeIndicator from '../components/shared/ModeIndicator';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { buildProjectPath } from '../utils/projectRoutes';
import { formatArtifactType, formatLockStatus } from '../utils/displayLabels';
import { CHILD_DOCUMENT_LABELS } from '../types/api';
import type { ArtifactSummary, ChildDocumentType } from '../types/api';

/** Planning / structural document types that live under the Blueprint umbrella. */
const BLUEPRINT_ARTIFACT_TYPES = new Set([
  'novel_spec',
  'beat_sheet',
  'character_summary',
  'chapter_outline',
  'world_notes',
  'theme_statement',
  'scene_cards',
]);

function artifactIsBlueprint(a: ArtifactSummary): boolean {
  return BLUEPRINT_ARTIFACT_TYPES.has(a.type);
}

export function BlueprintPage() {
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();

  const { handoff, isExportReady } = useProjectHandoffState(currentProjectId);

  const artifactsQuery = useQuery({
    queryKey: ['blueprint-artifacts', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
  });

  const childDocsQuery = useQuery({
    queryKey: ['blueprint-child-docs', currentProjectId],
    queryFn: () => listChildDocuments(currentProjectId!),
    enabled: hasProject,
  });

  const labelsQuery = useQuery({
    queryKey: ['child-doc-labels'],
    queryFn: () => getChildDocumentLabels(),
    staleTime: 300_000,
  });

  const specArtifact = useMemo(() => {
    return (artifactsQuery.data?.artifacts ?? []).find((a) => a.type === 'novel_spec') ?? null;
  }, [artifactsQuery.data?.artifacts]);

  const planningDocs = useMemo(() => {
    return (artifactsQuery.data?.artifacts ?? []).filter(
      (a) => artifactIsBlueprint(a) && a.type !== 'novel_spec',
    );
  }, [artifactsQuery.data?.artifacts]);

  const childDocuments = useMemo(() => {
    const docs = childDocsQuery.data?.documents ?? [];
    return docs.map((doc) => {
      const meta = doc.metadata as { id?: string; type?: string; version?: string; updated?: string; summary?: string } | undefined;
      return {
        id: meta?.id ?? String(doc.document_type ?? ''),
        type: (meta?.type ?? doc.document_type ?? 'unknown') as string,
        version: meta?.version ?? '—',
        updated: meta?.updated ?? null,
        summary: meta?.summary ?? null,
      };
    });
  }, [childDocsQuery.data?.documents]);

  const docLabels = labelsQuery.data?.labels ?? {};

  if (resolution === 'resolving') {
    return <LoadingSpinner message="Resolving project context…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Blueprint"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (artifactsQuery.isLoading) {
    return <LoadingSpinner message="Loading Blueprint…" />;
  }

  const specLocked = handoff?.spec_locked ?? false;

  return (
    <div>
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Blueprint</h1>
            <ModeIndicator compact />
            <Badge
              label={specLocked ? 'Locked' : 'Unlocked'}
              variant={specLocked ? 'success' : 'warning'}
            />
          </div>
          <p className="page-subtitle">{currentProjectTitle ?? currentProjectId}</p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            Your novel's conceptual design — structure, characters, and planning documents.
          </p>
        </div>
      </div>

      {/* Blueprint core — the governing spec */}
      <div className="card mb-4" data-testid="blueprint-spec-card">
        <div className="card-header">
          <h3 className="card-title">Blueprint</h3>
          <div className="flex gap-2 flex-wrap">
            <Badge label={formatLockStatus(specLocked ? 'locked' : 'unlocked')} variant={specLocked ? 'locked' : 'warning'} />
            {isExportReady && <Badge label="Export Ready" variant="success" />}
          </div>
        </div>
        <div className="card-body">
          {specArtifact ? (
            <>
              <div className="grid-stats" style={{ marginBottom: '0.75rem' }}>
                <div className="card stat-card">
                  <div className="stat-card-label">Document</div>
                  <div className="stat-card-value" style={{ fontSize: '0.85rem' }}>{formatArtifactType(specArtifact.type)}</div>
                </div>
                <div className="card stat-card">
                  <div className="stat-card-label">Lock Status</div>
                  <div className="stat-card-value" style={{ fontSize: '0.85rem' }}>{formatLockStatus(specArtifact.lock_status ?? 'unknown')}</div>
                </div>
                <div className="card stat-card">
                  <div className="stat-card-label">Versions</div>
                  <div className="stat-card-value">{specArtifact.revision_count ?? 1}</div>
                </div>
              </div>
              <div className="flex gap-2 flex-wrap">
                <Link
                  to={buildProjectPath('/workstation', currentProjectId, { artifact_id: specArtifact.artifact_id })}
                  className="btn btn-primary btn-sm"
                >
                  Edit in Writing Studio
                </Link>
                <Link
                  to={buildProjectPath(`/artifacts/${encodeURIComponent(specArtifact.artifact_id)}`, currentProjectId)}
                  className="btn btn-secondary btn-sm"
                >
                  View Details
                </Link>
              </div>
            </>
          ) : (
            <EmptyState
              message="No Blueprint has been generated yet. Start a guided workflow to create your novel's governing Blueprint."
              action={{
                label: 'Start Guided Workflow',
                onClick: () => { window.location.href = buildProjectPath('/new-run', currentProjectId); },
              }}
            />
          )}
        </div>
      </div>

      {/* Child Documents — governed planning documents */}
      {childDocuments.length > 0 && (
        <div className="card mb-4">
          <div className="card-header">
            <h3 className="card-title">Planning Documents</h3>
            <span className="text-xs text-muted">Blueprint-governed structural documents</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'grid', gap: 'var(--space-3)', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))' }}>
              {childDocuments.map((doc) => {
                const label = docLabels[doc.type] ?? CHILD_DOCUMENT_LABELS[doc.type as ChildDocumentType] ?? formatArtifactType(doc.type);
                return (
                  <div key={doc.id} className="card" style={{ padding: 'var(--space-4)' }}>
                    <div className="flex items-center justify-between gap-2" style={{ marginBottom: 4 }}>
                      <strong className="text-sm">{label}</strong>
                      <Badge label={doc.version} variant="neutral" />
                    </div>
                    {doc.summary && <p className="text-xs text-muted" style={{ marginBottom: 8 }}>{doc.summary}</p>}
                    {doc.updated && <p className="text-xs text-muted">Updated: {new Date(doc.updated).toLocaleDateString()}</p>}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* Legacy artifact-based planning documents */}
      {planningDocs.length > 0 && (
        <div className="card mb-4">
          <div className="card-header">
            <h3 className="card-title">Structural Documents</h3>
            <span className="text-xs text-muted">Planning documents created during workflows</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'grid', gap: 'var(--space-3)', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))' }}>
              {planningDocs.map((doc) => (
                <div key={doc.artifact_id} className="card" style={{ padding: 'var(--space-4)' }}>
                  <div className="flex items-center justify-between gap-2" style={{ marginBottom: 4 }}>
                    <strong className="text-sm">{formatArtifactType(doc.type)}</strong>
                    <Badge label={formatLockStatus(doc.lock_status ?? 'unknown')} variant={doc.lock_status === 'locked' ? 'locked' : 'neutral'} />
                  </div>
                  <p className="text-xs text-muted" style={{ marginBottom: 8 }}>{doc.revision_count ?? 1} version{(doc.revision_count ?? 1) !== 1 ? 's' : ''}</p>
                  <div className="flex gap-2">
                    <Link
                      to={buildProjectPath('/workstation', currentProjectId, { artifact_id: doc.artifact_id })}
                      className="btn btn-ghost btn-sm"
                    >
                      Edit in Writing Studio
                    </Link>
                    <Link
                      to={buildProjectPath(`/artifacts/${encodeURIComponent(doc.artifact_id)}`, currentProjectId)}
                      className="btn btn-ghost btn-sm"
                    >
                      Details
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Empty state when no planning documents exist yet */}
      {planningDocs.length === 0 && childDocuments.length === 0 && specArtifact && (
        <div className="card mb-4">
          <div className="card-header">
            <h3 className="card-title">Planning Documents</h3>
          </div>
          <div className="card-body">
            <EmptyState
              message="No planning documents yet. Planning documents like character summaries, beat sheets, and chapter outlines are created during guided workflows."
            />
          </div>
        </div>
      )}
    </div>
  );
}
