export type ApiErrorKind =
  | 'missing_project'
  | 'invalid_payload'
  | 'feature_unavailable'
  | 'save_failed'
  | 'fetch_failed'
  | 'unknown';

export function classifyApiError(error: unknown): ApiErrorKind {
  const errorLike = (typeof error === 'object' && error)
    ? (error as {
      status?: unknown;
      endpoint?: unknown;
      message?: unknown;
      payload?: unknown;
    })
    : null;
  const status = errorLike && 'status' in errorLike
    ? Number(errorLike.status)
    : null;
  const endpoint = typeof errorLike?.endpoint === 'string' ? errorLike.endpoint.toLowerCase() : '';
  const message = error instanceof Error ? error.message.toLowerCase() : '';
  const payloadDetail = errorLike?.payload && typeof errorLike.payload === 'object'
    ? JSON.stringify(errorLike.payload).toLowerCase()
    : '';
  if (status == null || Number.isNaN(status)) return 'unknown';
  if (status === 404) {
    if (
      endpoint.includes('/planning-grid')
      || endpoint.includes('/chapter-packets')
      || endpoint.includes('/workstation')
      || message.includes('planning-grid')
      || message.includes('chapter-packets')
      || payloadDetail.includes('planning-grid')
      || payloadDetail.includes('chapter-packets')
    ) {
      return 'feature_unavailable';
    }
    return 'missing_project';
  }
  if (status === 400 || status === 422) return 'invalid_payload';
  if (status >= 500) return 'fetch_failed';
  return 'save_failed';
}

export function describeApiError(error: unknown, fallback: string): string {
  const kind = classifyApiError(error);
  if (kind === 'missing_project') return 'The selected project is no longer available.';
  if (kind === 'invalid_payload') return 'Save failed because the document payload is invalid.';
  if (kind === 'feature_unavailable') return 'This feature is unavailable for the current project.';
  if (kind === 'fetch_failed') return 'Could not load data from the server. Please retry.';
  if (kind === 'save_failed') return 'Save failed. Review your changes and try again.';
  return fallback;
}
