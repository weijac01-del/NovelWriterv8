import { useState, useCallback } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { getArtifacts } from '../api/client';
import { DataTable } from '../components/shared/DataTable';
import { FilterBar } from '../components/shared/FilterBar';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import type { ArtifactSummary } from '../types/api';

export function ArtifactBrowserPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [search, setSearch] = useState(() => searchParams.get('q') ?? '');
  const [typeFilter, setTypeFilter] = useState('');

  const { data, isLoading, isError, refetch } = useQuery({
    queryKey: ['artifacts', search, typeFilter],
    queryFn: () =>
      getArtifacts({
        query: search || undefined,
        artifact_type: typeFilter || undefined,
      }),
  });

  const handleFilterChange = useCallback((_label: string, value: string) => {
    setTypeFilter(value);
  }, []);

  const handleClear = useCallback(() => {
    setSearch('');
    setTypeFilter('');
  }, []);

  const artifacts = data?.artifacts ?? [];

  const columns = [
    {
      key: 'artifact_id',
      label: 'Artifact ID',
      render: (row: ArtifactSummary) => (
        <span className="text-mono text-sm truncate">{row.artifact_id}</span>
      ),
    },
    {
      key: 'type',
      label: 'Type',
      render: (row: ArtifactSummary) => (
        <span className="badge badge-neutral">{row.type}</span>
      ),
    },
    {
      key: 'producer_step',
      label: 'Producer',
      render: (row: ArtifactSummary) => (
        <span className="text-sm">{row.producer_step || '—'}</span>
      ),
    },
    {
      key: 'project_id',
      label: 'Project',
      render: (row: ArtifactSummary) => (
        <span className="text-sm">{row.project_id || '—'}</span>
      ),
    },
    {
      key: '_actions',
      label: 'Actions',
      render: (row: ArtifactSummary) => (
        <div className="flex gap-2">
          <button
            className="btn btn-ghost btn-sm"
            onClick={(e) => {
              e.stopPropagation();
              navigate(`/editor/${encodeURIComponent(row.artifact_id)}`);
            }}
          >
            ✏️ Edit
          </button>
        </div>
      ),
    },
  ];

  if (isLoading) return <LoadingSpinner message="Loading artifacts…" />;

  if (isError) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Failed to load artifacts.</p>
        <button className="btn btn-secondary" onClick={() => refetch()}>Retry</button>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Artifacts</h1>
          <p className="page-subtitle">{artifacts.length} artifact{artifacts.length !== 1 ? 's' : ''}</p>
        </div>
      </div>

      <div className="mb-4">
        <FilterBar
          filters={[
            {
              label: 'Type',
              value: typeFilter,
              options: [
                { label: 'Novel Spec', value: 'novel_spec' },
                { label: 'Character Sheet', value: 'character_sheet' },
                { label: 'World Bible', value: 'world_bible' },
                { label: 'Chapter Draft', value: 'chapter_draft' },
                { label: 'Style Guide', value: 'style_guide' },
                { label: 'Plot Outline', value: 'plot_outline' },
              ],
            },
          ]}
          searchValue={search}
          onSearchChange={setSearch}
          onFilterChange={handleFilterChange}
          onClear={handleClear}
        />
      </div>

      <div className="card">
        <DataTable<ArtifactSummary>
          columns={columns}
          data={artifacts}
          onRowClick={(row) =>
            navigate(`/artifacts/${encodeURIComponent(row.artifact_id)}`)
          }
          emptyMessage="No artifacts found"
        />
      </div>
    </div>
  );
}
