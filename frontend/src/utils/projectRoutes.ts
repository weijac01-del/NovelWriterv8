export function buildProjectRoute(
  path: string,
  projectId: string,
  params?: Record<string, string | null | undefined>,
): string {
  const search = new URLSearchParams();
  search.set('project_id', projectId);
  Object.entries(params ?? {}).forEach(([key, value]) => {
    if (value) {
      search.set(key, value);
    }
  });
  const query = search.toString();
  return query ? `${path}?${query}` : path;
}

export function buildGlobalDocumentsRoute(params?: Record<string, string | null | undefined>): string {
  const search = new URLSearchParams();
  search.set('scope', 'all');
  Object.entries(params ?? {}).forEach(([key, value]) => {
    if (value) {
      search.set(key, value);
    }
  });
  const query = search.toString();
  return query ? `/artifacts?${query}` : '/artifacts';
}
