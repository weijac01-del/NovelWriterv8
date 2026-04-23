import { useEffect, useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { globalSearch } from '../api/client';
import { useAppStore } from '../store/appStore';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { buildProjectPath } from '../utils/projectRoutes';
import { formatSearchResultKind, formatSearchResultFallbackTitle } from '../utils/displayLabels';
import { classifyWriterDocumentType, WRITER_SURFACE_LABELS } from '../config/surfaceModel';

const SCOPE_DESCRIPTIONS: Record<'all' | 'run' | 'artifact', string> = {
  all: 'Search projects and documents together, with workflow runs included.',
  run: 'Find workflow checkpoints and resumable runs.',
  artifact: 'Find compatibility artifacts with ownership cues to Blueprint, Planning Studio, and Writing Studio.',
};

const QUICK_SEARCH_SUGGESTIONS = [
  'Blueprint',
  'Chapter draft',
  'Editorial review',
  'Planning',
];

export function SearchPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const initial = searchParams.get('q') ?? '';
  const [query, setQuery] = useState(initial);
  const initialScope = searchParams.get('scope');
  const [scope, setScope] = useState<'all' | 'run' | 'artifact'>(
    initialScope === 'run' || initialScope === 'artifact' ? initialScope : 'all',
  );
  const [recentQueries, setRecentQueries] = useState<string[]>(() => {
    const trimmed = initial.trim();
    return trimmed.length >= 2 ? [trimmed] : [];
  });

  const applyQuery = (nextQuery: string) => {
    setQuery(nextQuery);
    const value = nextQuery.trim();
    if (value.length < 2) return;
    setRecentQueries((current) => {
      if (current[0] === value) return current;
      const withoutDuplicate = current.filter((q) => q !== value);
      return [value, ...withoutDuplicate].slice(0, 4);
    });
  };

  useEffect(() => {
    const input = document.getElementById('search-page-input');
    if (input instanceof HTMLInputElement) {
      input.focus();
    }
  }, []);

  useEffect(() => {
    const next = new URLSearchParams();
    if (query.trim()) next.set('q', query.trim());
    if (scope !== 'all') next.set('scope', scope);
    setSearchParams(next, { replace: true });
  }, [query, scope, setSearchParams]);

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
    <div className="search-page search-page--desktop-split">
      <div className="page-header search-page-header">
        <div>
          <h1 className="page-title">Search</h1>
          <p className="page-subtitle">Find projects, workflows, and documents.</p>
        </div>
      </div>

      <div className="search-layout">
        <aside className="search-sidebar">
          <div className="card search-toolbar-card">
            <div className="card-body" style={{ display: 'grid', gap: '0.75rem' }}>
              <input
                id="search-page-input"
                className="input search-main-input"
                placeholder="Search project name, chapter title, workflow, or document…"
                value={query}
                onChange={(e) => applyQuery(e.target.value)}
                aria-label="Project, workflow, and document search"
              />
              {query.trim().length > 0 && query.trim().length < 2 && (
                <p className="text-xs text-muted">Type one more character to start searching.</p>
              )}
              <div className="search-scope-toggle" role="group" aria-label="Search scope">
                <button className={`btn btn-sm ${scope === 'all' ? 'btn-primary' : 'btn-secondary'} search-scope-btn`} onClick={() => setScope('all')}>All results</button>
                <button className={`btn btn-sm ${scope === 'run' ? 'btn-primary' : 'btn-secondary'} search-scope-btn`} onClick={() => setScope('run')}>Workflow runs</button>
                <button className={`btn btn-sm ${scope === 'artifact' ? 'btn-primary' : 'btn-secondary'} search-scope-btn`} onClick={() => setScope('artifact')}>Compatibility docs</button>
              </div>
              <p className="text-xs text-muted">{SCOPE_DESCRIPTIONS[scope]}</p>
            </div>
          </div>

          {query.trim().length < 2 && (
            <div className="search-empty-note search-sidebar-empty">
              <p className="search-empty-title">Search everything in your project</p>
              <p className="search-empty-body">Find chapter drafts, Blueprint documents, editorial reviews, and workflow history from one place.</p>
              <div className="search-suggestion-row">
                {QUICK_SEARCH_SUGGESTIONS.map((suggestion) => (
                  <button key={suggestion} type="button" className="search-suggestion-chip" onClick={() => applyQuery(suggestion)}>
                    {suggestion}
                  </button>
                ))}
              </div>
              {recentQueries.length > 0 && (
                <div>
                  <p className="text-xs text-muted" style={{ marginTop: '0.7rem', marginBottom: '0.35rem' }}>Recent</p>
                  <div className="search-suggestion-row">
                    {recentQueries.map((recent) => (
                      <button key={recent} type="button" className="search-suggestion-chip" onClick={() => applyQuery(recent)}>
                        {recent}
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </aside>

        <main className="search-main">
          {query.trim().length < 2 ? (
            <div className="search-main-empty" data-testid="search-main-empty-hint">
              <p className="search-empty-body">Type in the search box to get started.</p>
            </div>
          ) : searchQuery.isLoading ? (
            <LoadingSpinner message="Searching..." />
          ) : searchQuery.isError ? (
            <section className="search-results">
              <div className="search-results-header">
                <h3 className="card-title">Search unavailable</h3>
              </div>
              <EmptyState
                variant="error"
                title="Couldn’t load search results"
                message="Search is temporarily unavailable."
                detail="Retry to restore document and workflow search results."
                action={{ label: 'Retry search', onClick: () => searchQuery.refetch() }}
              />
            </section>
          ) : (
            <section className="search-results">
              <div className="search-results-header">
                <h3 className="card-title">Results ({results.length})</h3>
              </div>
              {results.length === 0 ? (
                <div className="search-empty-note">No matches found. Try a different term — project title, chapter name, or a word from your Blueprint.</div>
              ) : (
                <div className="space-y-3">
                  {Object.entries(grouped).map(([kind, items]) => (
                    <div key={kind}>
                      <h4 className="text-sm" style={{ marginBottom: '0.5rem', fontWeight: 600 }}>{formatSearchResultKind(kind)}</h4>
                      <div className="space-y-2">
                        {items.map((result) => {
                          const summary = result.summary as Record<string, unknown>;
                          const projectId = typeof summary.project_id === 'string' ? summary.project_id : null;
                          const projectTitle = typeof summary.project_title === 'string' ? summary.project_title : projectId;
                          const artifactType = typeof summary.artifact_type === 'string'
                            ? summary.artifact_type
                            : typeof summary.document_type === 'string'
                              ? summary.document_type
                              : typeof summary.type === 'string'
                                ? summary.type
                                : null;
                          const artifactId = typeof summary.artifact_id === 'string'
                            ? summary.artifact_id
                            : result.id;
                          const chapterId = typeof summary.chapter_id === 'string' && summary.chapter_id.trim().length > 0
                            ? summary.chapter_id
                            : null;
                          const packetId = typeof summary.packet_id === 'string' && summary.packet_id.trim().length > 0
                            ? summary.packet_id
                            : null;
                          const ownerClass = classifyWriterDocumentType(artifactType);
                          const ownerLabel = ownerClass === 'blueprint_section'
                            ? WRITER_SURFACE_LABELS.blueprint
                            : ownerClass === 'planning_document'
                              ? WRITER_SURFACE_LABELS.planning_studio
                              : ownerClass === 'chapter_text'
                                ? WRITER_SURFACE_LABELS.writing_studio
                                : null;
                          const returnTo = buildProjectPath('/search', projectId, {
                            q: query.trim(),
                            scope: scope === 'all' ? null : scope,
                          });
                          const openPrimary = () => {
                            if (projectId) setCurrentProject(projectId, projectTitle ?? projectId);
                            if (result.kind === 'run') {
                              navigate(buildProjectPath('/new-run', projectId, { run_id: result.id, resume: 1 }));
                              return;
                            }
                            if (ownerClass === 'blueprint_section') {
                              navigate(buildProjectPath('/blueprint', projectId, {
                                artifact_id: artifactId,
                                from: 'search',
                                return_to: returnTo,
                              }));
                              return;
                            }
                            if (ownerClass === 'planning_document') {
                              navigate(buildProjectPath('/planning', projectId, {
                                artifact_id: artifactId,
                                from: 'search',
                                return_to: returnTo,
                              }));
                              return;
                            }
                            if (ownerClass === 'chapter_text') {
                              navigate(buildProjectPath('/workstation', projectId, {
                                ...(chapterId ? { chapter_id: chapterId } : {}),
                                ...(!chapterId && packetId ? { packet_id: packetId } : {}),
                                ...(!chapterId && !packetId ? { artifact_id: artifactId } : {}),
                                from: 'search',
                                return_to: returnTo,
                              }));
                              return;
                            }
                            navigate(buildProjectPath(`/artifacts/${encodeURIComponent(artifactId)}`, projectId, {
                              from: 'search',
                              return_to: returnTo,
                            }));
                          };
                          const openInspection = () => {
                            navigate(buildProjectPath(`/artifacts/${encodeURIComponent(artifactId)}`, projectId, {
                              from: 'search',
                              return_to: returnTo,
                            }));
                          };
                          return (
                            <div key={`${result.kind}-${result.id}`} className="binder-row">
                              <div>
                                <strong>
                                  {typeof summary.title === 'string' && summary.title
                                    ? summary.title
                                    : formatSearchResultFallbackTitle(result.kind)}
                                </strong>
                                <div className="text-sm text-muted">
                                  {projectTitle ? `${projectTitle} · ` : ''}
                                  {formatSearchResultKind(result.kind)}
                                </div>
                                {result.kind === 'artifact' && (
                                  <div className="text-xs text-muted" style={{ marginTop: '0.25rem' }}>
                                    {ownerLabel
                                      ? `Owned by ${ownerLabel}`
                                      : 'Compatibility document (no owner surface)'}
                                  </div>
                                )}
                              </div>
                              <div className="flex items-center gap-2">
                                <button className="btn btn-secondary btn-sm" onClick={openPrimary}>
                                  {result.kind === 'run'
                                    ? 'Open Workflow'
                                    : ownerLabel
                                      ? `Open ${ownerLabel}`
                                      : 'Open Compatibility Detail'}
                                </button>
                                {result.kind === 'artifact' && ownerLabel && (
                                  <button className="btn btn-ghost btn-sm" onClick={openInspection}>
                                    Inspect Compatibility Detail
                                  </button>
                                )}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}
        </main>
      </div>
    </div>
  );
}
