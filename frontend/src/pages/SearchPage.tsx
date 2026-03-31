import { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { globalSearch } from '../api/client';
import { useAppStore } from '../store/appStore';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { buildProjectPath } from '../utils/projectRoutes';

export function SearchPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const initial = searchParams.get('q') ?? '';
  const [query, setQuery] = useState(initial);

  useEffect(() => {
    const next = new URLSearchParams();
    if (query.trim()) next.set('q', query.trim());
    setSearchParams(next, { replace: true });
  }, [query, setSearchParams]);

  const searchQuery = useQuery({
    queryKey: ['global-search', query],
    queryFn: () => globalSearch(query),
    enabled: query.trim().length >= 2,
  });

  const results = searchQuery.data?.results ?? [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Search</h1>
          <p className="page-subtitle">Global search across projects, workflows, and documents.</p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '1rem' }}>
        <div className="card-body">
          <input
            className="input"
            placeholder="Search all project data…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
      </div>

      {query.trim().length < 2 ? (
        <p className="text-sm text-muted">Enter at least 2 characters to search globally.</p>
      ) : searchQuery.isLoading ? (
        <LoadingSpinner message="Searching..." />
      ) : (
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Results ({results.length})</h3>
          </div>
          <div className="card-body">
            {results.length === 0 ? (
              <p className="text-sm text-muted">No results found.</p>
            ) : (
              <div className="space-y-3">
                {results.map((result) => {
                  const summary = result.summary as Record<string, unknown>;
                  const projectId = typeof summary.project_id === 'string' ? summary.project_id : null;
                  const projectTitle = typeof summary.project_title === 'string' ? summary.project_title : projectId;
                  const isRun = result.kind === 'run';
                  const actionLabel = isRun ? 'Open Workflow' : 'Open Document';
                  const action = () => {
                    if (projectId) setCurrentProject(projectId, projectTitle ?? projectId);
                    if (isRun) {
                      navigate(buildProjectPath('/new-run', projectId, { run_id: result.id, resume: 1 }));
                    } else {
                      navigate(buildProjectPath(`/artifacts/${encodeURIComponent(result.id)}`, projectId));
                    }
                  };
                  return (
                    <div key={`${result.kind}-${result.id}`} className="binder-row">
                      <div>
                        <strong>{result.id}</strong>
                        <div className="text-sm text-muted">
                          {result.kind} {projectId ? `• ${projectTitle}` : ''}
                        </div>
                      </div>
                      <button className="btn btn-secondary btn-sm" onClick={action}>{actionLabel}</button>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
