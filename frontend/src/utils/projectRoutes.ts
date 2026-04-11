export const PROJECT_QUERY_PARAM = 'project_id';

const PROJECT_SURFACE_PREFIXES = [
  '/dashboard',
  '/blueprint',
  '/runs',
  '/artifacts',
  '/workstation',
  '/planning',
  '/analytics',
  '/editor',
  '/compare',
  '/export',
];

export function getProjectIdFromSearch(search: string): string | null {
  const value = new URLSearchParams(search).get(PROJECT_QUERY_PARAM)?.trim();
  return value ? value : null;
}

export function buildProjectPath(
  path: string,
  projectId?: string | null,
  extraParams: Record<string, string | number | boolean | null | undefined> = {},
): string {
  const [pathname, rawSearch = ''] = path.split('?');
  const params = new URLSearchParams(rawSearch);
  if (projectId) {
    params.set(PROJECT_QUERY_PARAM, projectId);
  } else {
    params.delete(PROJECT_QUERY_PARAM);
  }
  for (const [key, value] of Object.entries(extraParams)) {
    if (value == null || value === '') {
      params.delete(key);
      continue;
    }
    params.set(key, String(value));
  }
  const query = params.toString();
  return query ? `${pathname}?${query}` : pathname;
}

export function rewriteProjectScopedPath(path: string, projectId: string): string {
  if (!path.startsWith('/')) {
    return buildProjectPath('/dashboard', projectId);
  }
  try {
    const url = new URL(path, 'https://novelwriter.local');
    if (!isProjectFacingPath(url.pathname)) {
      return `${url.pathname}${url.search}${url.hash}`;
    }
    return buildProjectPath(`${url.pathname}${url.search}`, projectId) + url.hash;
  } catch {
    return buildProjectPath('/dashboard', projectId);
  }
}

export function isProjectFacingPath(pathname: string): boolean {
  return PROJECT_SURFACE_PREFIXES.some(
    (prefix) => pathname === prefix || pathname.startsWith(`${prefix}/`),
  );
}
