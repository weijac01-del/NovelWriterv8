import { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { globalSearch } from '../api/client';
import { EmptyState } from '../components/shared/EmptyState';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { useAppStore } from '../store/appStore';

function getStringField(summary: Record<string, unknown>, key: string): string | null {
  const value = summary[key];
  return typeof value === 'string' && value.trim() ? value : null;
}

export function SearchPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const setSearchQuery = useAppStore((s) => s.setSearchQuery);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const [query, setQuery] = useState(() => searchParams.get('q') ?? '');

  useEffect(() => {
    setSearchQuery(query);
  }, [query, setSearchQuery]);

  useEffect(() => {
    const next = new URLSearchParams();
    if (query.trim()) {
      next.set('q', query.trim());
    }
    setSearchParams(next, { replace: true });
  }, [query, setSearchParams]);

  const searchQuery = useQuery({
    queryKey: ['global-search', query.trim()],
    queryFn: () => globalSearch(query.trim()),
    enabled: query.trim().length > 0,
  });

  const openResult = (result: { kind: string; id: string; summary: Record<string, unknown> }) => {
    const projectId = getStringField(result.summary, 'project_id');
    const projectTitle = getStringField(result.summary, 'project_title') ?? projectId;
    if (projectId) {
      setCurrentProject(projectId, projectTitle);
    }

    if (result.kind === 'run') {
      navigate(`/new-run?run_id=${encodeURIComponent(result.id)}&resume=1`);
      return;
    }

    if (result.kind === 'artifact') {
      navigate(`/artifacts/${encodeURIComponent(result.id)}`);
      return;
    }

    navigate('/projects');
  };

  const results = searchQuery.data?.results ?? [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Search</h1>
          <p className="page-subtitle">Search across projects, workflows, and documents from one global surface</p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '1rem' }}>
        <div className="card-body">
          <label className="text-sm text-muted" htmlFor="global-search-input">Global Search</label>
          <div className="flex gap-3" style={{ marginTop: 12 }}>
            <input
              id="global-search-input"
              type="text"
              className="input"
              placeholder="Search projects, workflows, and documents…"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              style={{ flex: 1 }}
            />
          </div>
        </div>
      </div>

      {!query.trim() ? (
        <CardlessHint />
      ) : searchQuery.isLoading ? (
        <LoadingSpinner message="Searching across NovelWriter…" />
      ) : searchQuery.isError ? (
        <div className="error-state">
          <div className="error-state-icon">⚠️</div>
          <p className="error-state-message">Search is unavailable right now.</p>
          <button className="btn btn-secondary" onClick={() => searchQuery.refetch()}>Retry</button>
        </div>
      ) : results.length === 0 ? (
        <div className="card">
          <div className="card-body">
            <EmptyState message="No projects, workflows, or documents matched your search." />
          </div>
        </div>
      ) : (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Results</h3>
            <p className="text-sm text-muted">{results.length} matches</p>
          </div>
          <div className="card-body">
            <div className="space-y-3">
              {results.map((result) => {
                const kindLabel = result.kind === 'artifact' ? 'Document' : result.kind === 'run' ? 'Workflow' : 'Result';
                const projectId = getStringField(result.summary, 'project_id');
                const projectTitle = getStringField(result.summary, 'project_title') ?? projectId;
                const status = getStringField(result.summary, 'status');
                const type = getStringField(result.summary, 'type');
                return (
                  <button
                    key={`${result.kind}:${result.id}`}
                    className="project-selection-card"
                    onClick={() => openResult(result)}
                  >
                    <div className="flex items-center gap-2 flex-wrap">
                      <span className="badge badge-neutral">{kindLabel}</span>
                      {status ? <span className="badge badge-info">{status}</span> : null}
                      {type ? <span className="badge badge-neutral">{type}</span> : null}
                    </div>
                    <div className="project-selection-card-title">{result.id}</div>
                    {projectTitle ? (
                      <div className="text-sm text-muted">Project: {projectTitle}</div>
                    ) : null}
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function CardlessHint() {
  return (
    <div className="card">
      <div className="card-body">
        <EmptyState message="Search is global. Enter a query to look across projects, workflows, and documents." />
      </div>
    </div>
  );
}
