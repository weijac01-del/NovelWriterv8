import { useMemo, useState, useCallback, useEffect } from 'react';
import { useQuery, useQueries } from '@tanstack/react-query';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { getArtifacts, getArtifactDetail } from '../api/client';
import { DataTable } from '../components/shared/DataTable';
import { FilterBar } from '../components/shared/FilterBar';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import ModeIndicator from '../components/shared/ModeIndicator';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { useAppStore } from '../store/appStore';
import type { ArtifactSummary } from '../types/api';
import { formatArtifactType, formatLockStatus } from '../utils/displayLabels';
import { buildProjectPath } from '../utils/projectRoutes';
import { classifyWriterDocumentType, WRITER_SURFACE_LABELS } from '../config/surfaceModel';
import '../styles/workspace-density.css';

const SORT_OPTIONS = [
  { label: 'Document Type (A-Z)', value: 'type-asc' },
  { label: 'Document Type (Z-A)', value: 'type-desc' },
  { label: 'Document Type', value: 'type' },
];

function getOwnedSurfacePath(type: string, projectId: string | null | undefined): string | null {
  if (!projectId) return null;
  if (!projectId) return null;
  const documentClass = classifyWriterDocumentType(type);
  if (documentClass === 'blueprint_section') return buildProjectPath('/blueprint', projectId);
  if (documentClass === 'planning_document') return buildProjectPath('/planning', projectId);
  if (documentClass === 'chapter_text') return buildProjectPath('/workstation', projectId);
  return null;
}

function getOwnedSurfaceLabel(type: string, projectId?: string | null): string | null {
  if (!projectId) return null;
  const documentClass = classifyWriterDocumentType(type);
  if (documentClass === 'blueprint_section') return WRITER_SURFACE_LABELS.blueprint;
  if (documentClass === 'planning_document') return WRITER_SURFACE_LABELS.planning_studio;
  if (documentClass === 'chapter_text') return WRITER_SURFACE_LABELS.writing_studio;
  return null;
}

export function ArtifactBrowserPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const openInspector = useAppStore((s) => s.openInspector);
  const { currentProjectId, currentProjectTitle, requestedProjectId, resolution, hasProject, setCurrentProject } = useResolvedProject();

  const explicitScope = searchParams.get('scope');
  const [scope, setScope] = useState<'project' | 'global'>(() => {
    if (explicitScope === 'global') return 'global';
    return 'project';
  });
  const [search, setSearch] = useState(() => searchParams.get('q') ?? '');
  const [typeFilter, setTypeFilter] = useState(() => searchParams.get('type') ?? '');
  const [sortBy, setSortBy] = useState(() => searchParams.get('sort') ?? 'type-asc');
  const [lockFilter, setLockFilter] = useState(() => searchParams.get('lock') ?? '');
  const [revisionFilter, setRevisionFilter] = useState(() => searchParams.get('revision') ?? '');

  const effectiveScope = scope === 'global' ? 'global' : 'project';
  const canLoadArtifacts = effectiveScope === 'global' || hasProject;

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['artifacts', search, typeFilter, effectiveScope, currentProjectId],
    queryFn: () =>
      getArtifacts({
        query: search || undefined,
        artifact_type: typeFilter || undefined,
        project_id: effectiveScope === 'project' ? currentProjectId ?? undefined : undefined,
      }),
    enabled: canLoadArtifacts,
  });

  const artifacts = useMemo(() => data?.artifacts ?? [], [data?.artifacts]);

  const detailQueries = useQueries({
    queries: artifacts.map((artifact) => ({
      queryKey: ['artifact-quick-meta', artifact.artifact_id],
      queryFn: () => getArtifactDetail(artifact.artifact_id),
      staleTime: 60_000,
    })),
  });

  const detailMap = useMemo(() => {
    const map = new Map<string, { lockStatus: string; hasRevision: boolean; revisionId: string }>();
    detailQueries.forEach((query, index) => {
      const artifact = query.data?.artifact;
      if (!artifact) return;
      const canonicalArtifactId = artifacts[index]?.artifact_id;
      const key = canonicalArtifactId ?? artifact.metadata?.id;
      if (!key) return;
      map.set(key, {
        lockStatus: artifact.lock_status ?? 'unknown',
        hasRevision: !!artifact.revision_id,
        revisionId: artifact.revision_id ?? '—',
      });
    });
    return map;
  }, [detailQueries, artifacts]);

  useEffect(() => {
    const next = new URLSearchParams();
    if (search) next.set('q', search);
    if (typeFilter) next.set('type', typeFilter);
    if (sortBy && sortBy !== 'type-asc') next.set('sort', sortBy);
    if (lockFilter) next.set('lock', lockFilter);
    if (revisionFilter) next.set('revision', revisionFilter);
    if (scope === 'global') next.set('scope', 'global');
    setSearchParams(next, { replace: true });
  }, [search, typeFilter, sortBy, lockFilter, revisionFilter, scope, setSearchParams]);

  const typeOptions = useMemo(
    () =>
      Array.from(new Set(artifacts.map((a) => a.type).filter(Boolean)))
        .sort((a, b) => a.localeCompare(b))
        .map((type) => ({ label: formatArtifactType(type), value: type })),
    [artifacts],
  );

  const filteredArtifacts = useMemo(() => {
    const result = artifacts.filter((artifact) => {
      const details = detailMap.get(artifact.artifact_id);
      const lockStatus = artifact.lock_status ?? details?.lockStatus;
      if (lockFilter === 'locked' && lockStatus !== 'locked') return false;
      if (lockFilter === 'unlocked' && lockStatus === 'locked') return false;
      const hasRevision = artifact.revision_id ? true : details?.hasRevision ?? false;
      if (revisionFilter === 'has-revision' && !hasRevision) return false;
      if (revisionFilter === 'missing-revision' && hasRevision) return false;
      return true;
    });

    result.sort((a, b) => {
      if (sortBy === 'type-desc') return formatArtifactType(b.type).localeCompare(formatArtifactType(a.type));
      if (sortBy === 'type') return a.type.localeCompare(b.type);
      return formatArtifactType(a.type).localeCompare(formatArtifactType(b.type));
    });

    return result;
  }, [artifacts, detailMap, lockFilter, revisionFilter, sortBy]);

  const handleFilterChange = useCallback((label: string, value: string) => {
    if (label === 'Document Type') setTypeFilter(value);
    if (label === 'Lock Status') setLockFilter(value);
    if (label === 'Version') setRevisionFilter(value);
  }, []);

  const handleClear = useCallback(() => {
    setSearch('');
    setTypeFilter('');
    setLockFilter('');
    setRevisionFilter('');
    setSortBy('type-asc');
  }, []);

  const openArtifactRoute = useCallback((path: string, row: ArtifactSummary) => {
    if (row.project_id) {
      setCurrentProject(row.project_id);
    }
    navigate(buildProjectPath(path, row.project_id ?? null));
  }, [navigate, setCurrentProject]);

  const openOwningSurface = useCallback((row: ArtifactSummary) => {
    const ownedSurfacePath = getOwnedSurfacePath(row.type, row.project_id);
    if (ownedSurfacePath) {
      if (row.project_id) setCurrentProject(row.project_id);
      navigate(ownedSurfacePath);
      return;
    }
    openArtifactRoute(`/editor/${encodeURIComponent(row.artifact_id)}`, row);
  }, [navigate, openArtifactRoute, setCurrentProject]);

  const columns = [
    {
      key: 'type',
      label: 'Document',
      render: (row: ArtifactSummary) => (
        <div style={{ display: 'grid', gap: 2 }}>
          <span className="badge badge-neutral">{formatArtifactType(row.type)}</span>
          <span className="text-xs text-muted text-mono">{row.artifact_id}</span>
        </div>
      ),
    },
    {
      key: 'summary',
      label: 'Owning Surface',
      render: (row: ArtifactSummary) => {
        const ownedSurfaceLabel = getOwnedSurfaceLabel(row.type, row.project_id);
        return (
          <span className="text-sm">
            {ownedSurfaceLabel ? `Open in ${ownedSurfaceLabel}` : 'Open in Document Editor'}
          </span>
        );
      },
    },
    {
      key: 'revision',
      label: 'Version',
      render: (row: ArtifactSummary) => {
        const meta = detailMap.get(row.artifact_id);
        const display = row.revision_id ?? meta?.revisionId ?? '—';
        return <span className="text-sm text-mono">{display}</span>;
      },
    },
    {
      key: 'lock',
      label: 'Lock Status',
      render: (row: ArtifactSummary) => {
        const lockStatus = row.lock_status ?? detailMap.get(row.artifact_id)?.lockStatus;
        if (!lockStatus || lockStatus === 'unknown') return <span className="badge badge-neutral">—</span>;
        return <span className={`badge ${lockStatus === 'locked' ? 'badge-success' : 'badge-neutral'}`}>{formatLockStatus(lockStatus)}</span>;
      },
    },
    {
      key: '_actions',
      label: 'Actions',
      render: (row: ArtifactSummary) => (
        <div className="flex gap-2 workspace-library-actions">
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              openInspector('Document Quick Preview', {
                artifact_id: row.artifact_id,
                type: row.type,
                project_id: row.project_id,
                checkpoint_id: row.checkpoint_id,
                producer_step: row.producer_step,
                lock_status: detailMap.get(row.artifact_id)?.lockStatus ?? 'loading',
                revision_id: detailMap.get(row.artifact_id)?.revisionId ?? 'loading',
              });
            }}
          >
            👁 Quick Preview
          </button>
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              openOwningSurface(row);
            }}
          >
            ✏️ {getOwnedSurfaceLabel(row.type, row.project_id) ? `Open ${getOwnedSurfaceLabel(row.type, row.project_id)}` : 'Edit'}
          </button>
        </div>
      ),
    },
  ];

  if (resolution === 'resolving' && scope !== 'global') return <LoadingSpinner message="Resolving project context…" />;

  if (scope === 'project' && !hasProject) {
    return (
      <div>
        <div className="page-header">
          <div>
            <h1 className="page-title">Document Library</h1>
            <p className="page-subtitle">Browse project documents and route each one to its owning surface — Blueprint, Planning Studio, Writing Studio, or document detail.</p>
          </div>
          <div className="flex gap-2">
            <button className="btn btn-secondary" onClick={() => setScope('global')}>
              Open Global Library
            </button>
          </div>
        </div>
        <ProjectContextGate
          surfaceLabel="Documents"
          invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
          secondaryAction={{ label: 'Open Global Library', onClick: () => setScope('global') }}
        />
      </div>
    );
  }

  if (isLoading) return <LoadingSpinner message="Loading documents…" />;

  if (isError) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load documents"
        message="Document Library is temporarily unavailable."
        detail="Retry to reload project documents and workflow outputs."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  return (
    <div className="workspace-density workspace-library-page">
      {/* Secondary-view notice: Document Library now routes users back to owning surfaces */}
      <div
        className="card"
        style={{
          marginBottom: 'var(--space-4)',
          padding: 'var(--space-3) var(--space-4)',
          background: 'var(--color-surface-raised, #f9fafb)',
          borderLeft: '3px solid var(--color-primary, #3b82f6)',
        }}
        data-testid="artifact-browser-secondary-notice"
      >
        <p className="text-sm" style={{ margin: 0 }}>
          <strong>Document Library is now a compatibility view.</strong>{' '}
          Use{' '}
          <a href={buildProjectPath('/blueprint', currentProjectId)} className="text-sm" style={{ textDecoration: 'underline' }}>Blueprint</a>,{' '}
          <a href={buildProjectPath('/planning', currentProjectId)} className="text-sm" style={{ textDecoration: 'underline' }}>Planning Studio</a>, or{' '}
          <a href={buildProjectPath('/workstation', currentProjectId)} className="text-sm" style={{ textDecoration: 'underline' }}>Writing Studio</a>{' '}
          based on the material you are opening. This page remains available for direct links, search, and preview only.
        </p>
      </div>
      <div className="page-header workspace-library-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Document Library</h1>
            {effectiveScope === 'project' && <ModeIndicator compact />}
          </div>
          <p className="page-subtitle">
            {effectiveScope === 'project'
              ? `${currentProjectTitle ?? currentProjectId} — Project document library for governed writing documents`
              : 'Global document library across all projects'}
          </p>
        </div>
        <div className="flex gap-2 workspace-library-scope">
          <button
            className={`btn btn-sm ${effectiveScope === 'project' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setScope('project')}
            disabled={!hasProject}
            title={!hasProject ? 'Open a project to filter by project scope' : undefined}
          >
            Current Project
          </button>
          <button
            className={`btn btn-sm ${effectiveScope === 'global' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setScope('global')}
          >
            All Projects
          </button>
          <select className="select workspace-library-sort" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
            {SORT_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>{option.label}</option>
            ))}
          </select>
        </div>
      </div>

      <p className="text-sm text-muted mb-4 workspace-library-count">
        {filteredArtifacts.length} visible / {artifacts.length} loaded
      </p>

      <div className="mb-4 workspace-library-filter-row">
        <FilterBar
          filters={[
            {
              label: 'Document Type',
              value: typeFilter,
              options: typeOptions,
            },
            {
              label: 'Lock Status',
              value: lockFilter,
              options: [
                { label: 'Locked', value: 'locked' },
                { label: 'Unlocked', value: 'unlocked' },
              ],
            },
            {
              label: 'Version',
              value: revisionFilter,
              options: [
                { label: 'Has Version', value: 'has-revision' },
                { label: 'No Version', value: 'missing-revision' },
              ],
            },
          ]}
          searchValue={search}
          onSearchChange={setSearch}
          onFilterChange={handleFilterChange}
          onClear={handleClear}
        />
      </div>

      <div className="card workspace-library-table">
        {filteredArtifacts.length === 0 ? (
          <EmptyState
            message="No documents match the active filters."
            action={{ label: 'Clear Filters', onClick: handleClear }}
          />
        ) : (
          <DataTable<ArtifactSummary>
            columns={columns}
            data={filteredArtifacts}
            onRowClick={(row) => {
              openArtifactRoute(`/artifacts/${encodeURIComponent(row.artifact_id)}`, row);
            }}
            emptyMessage="No documents found"
          />
        )}
      </div>
    </div>
  );
}
