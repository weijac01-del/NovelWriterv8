export type ApiErrorKind =
  | 'missing_project'
  | 'invalid_payload'
  | 'feature_unavailable'
  | 'save_failed'
  | 'fetch_failed'
  | 'unknown';

export function classifyApiError(error: unknown): ApiErrorKind {
  const status = typeof error === 'object' && error && 'status' in error
    ? Number((error as { status?: unknown }).status)
    : null;
  const message = error instanceof Error ? error.message.toLowerCase() : '';
  if (status == null || Number.isNaN(status)) return 'unknown';
  if (status === 404) {
    if (message.includes('planning-grid') || message.includes('chapter-packets') || message.includes('workstation')) {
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
