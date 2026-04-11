import { useEffect, useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { globalSearch } from '../api/client';
import { useAppStore } from '../store/appStore';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { buildProjectPath } from '../utils/projectRoutes';

const KIND_LABELS: Record<string, string> = { run: 'Workflow', artifact: 'Document' };

export function SearchPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const initial = searchParams.get('q') ?? '';
  const [query, setQuery] = useState(initial);
  const [scope, setScope] = useState<'all' | 'run' | 'artifact'>('all');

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

  const results = useMemo(
    () => {
      const allResults = searchQuery.data?.results ?? [];
      return scope === 'all' ? allResults : allResults.filter((result) => result.kind === scope);
    },
    [scope, searchQuery.data?.results],
  );

  const grouped = useMemo(() => {
    return results.reduce<Record<string, typeof results>>((acc, result) => {
      const key = result.kind || 'other';
      if (!acc[key]) acc[key] = [];
      acc[key].push(result);
      return acc;
    }, {});
  }, [results]);

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Search</h1>
          <p className="page-subtitle">Search across your projects, workflows, and documents to pick up where you left off.</p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '1rem', maxWidth: '960px' }}>
        <div className="card-body" style={{ display: 'grid', gap: '0.75rem' }}>
          <input
            className="input"
            style={{ width: '100%' }}
            placeholder="Search all project data…"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <div className="flex gap-2 flex-wrap">
            <button className={`btn btn-sm ${scope === 'all' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setScope('all')}>All</button>
            <button className={`btn btn-sm ${scope === 'run' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setScope('run')}>Workflows</button>
            <button className={`btn btn-sm ${scope === 'artifact' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setScope('artifact')}>Documents</button>
          </div>
        </div>
      </div>

      {query.trim().length < 2 ? (
        <EmptyState
          title="Search your writing workspace"
          message="Use at least 2 characters to search projects, workflow history, and governed documents."
          detail="Tip: search by project title, workflow ID, or document type to narrow results quickly."
        />
      ) : searchQuery.isLoading ? (
        <LoadingSpinner message="Searching..." />
      ) : (
        <div className="card" style={{ maxWidth: '960px' }}>
          <div className="card-header">
            <h3 className="card-title">Results ({results.length})</h3>
          </div>
          <div className="card-body">
            {results.length === 0 ? (
              <EmptyState
                title="No matches yet"
                message="Try a broader term or switch the result scope."
                detail="Search checks workflow records and document metadata across all projects."
              />
            ) : (
              <div className="space-y-3">
                {Object.entries(grouped).map(([kind, items]) => (
                  <div key={kind}>
                    <h4 className="text-sm" style={{ marginBottom: '0.5rem', fontWeight: 600 }}>{KIND_LABELS[kind] ?? kind}</h4>
                    <div className="space-y-2">
                      {items.map((result) => {
                        const summary = result.summary as Record<string, unknown>;
                        const projectId = typeof summary.project_id === 'string' ? summary.project_id : null;
                        const projectTitle = typeof summary.project_title === 'string' ? summary.project_title : projectId;
                        const action = () => {
                          if (projectId) setCurrentProject(projectId, projectTitle ?? projectId);
                          if (result.kind === 'run') {
                            navigate(buildProjectPath('/new-run', projectId, { run_id: result.id, resume: 1 }));
                            return;
                          }
                          navigate(buildProjectPath(`/artifacts/${encodeURIComponent(result.id)}`, projectId));
                        };
                        return (
                          <div key={`${result.kind}-${result.id}`} className="binder-row">
                            <div>
                              <strong>
                                {typeof summary.title === 'string' && summary.title
                                  ? summary.title
                                  : result.id}
                              </strong>
                              <div className="text-sm text-muted">
                                {projectTitle ? `${projectTitle} · ` : ''}
                                {KIND_LABELS[result.kind] ?? result.kind}
                                {result.id !== summary.title ? ` · ${result.id}` : ''}
                              </div>
                            </div>
                            <div className="flex items-center gap-2">
                              <button className="btn btn-secondary btn-sm" onClick={action}>{result.kind === 'run' ? 'Open Workflow' : 'Open Document'}</button>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
