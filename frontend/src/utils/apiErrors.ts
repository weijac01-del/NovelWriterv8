export type ApiErrorKind =
  | 'missing_project'
  | 'invalid_payload'
  | 'feature_unavailable'
  | 'save_failed'
  | 'fetch_failed'
  | 'unknown';


function looksLikeMissingProjectMessage(message: unknown): boolean {
  if (typeof message !== 'string') return false;
  const normalized = message.toLowerCase();
  return normalized.includes('missing project')
    || normalized.includes('project not found')
    || normalized.includes('could not be found')
    || normalized.includes('no longer available');
}

export function classifyApiError(error: unknown): ApiErrorKind {
  const errorLike = (typeof error === 'object' && error)
    ? (error as {
      status?: unknown;
      endpoint?: unknown;
      message?: unknown;
      payload?: unknown;
      errorCode?: unknown;
    })
    : null;
  const payloadLike = (typeof errorLike?.payload === 'object' && errorLike.payload)
    ? errorLike.payload as Record<string, unknown>
    : null;
  const status = errorLike && 'status' in errorLike
    ? Number(errorLike.status)
    : null;
  const structuredDetail = (typeof payloadLike?.detail === 'object' && payloadLike.detail)
    ? payloadLike.detail as Record<string, unknown>
    : null;
  const endpoint = typeof errorLike?.endpoint === 'string' ? errorLike.endpoint.toLowerCase() : '';
  const message = typeof errorLike?.message === 'string'
    ? errorLike.message
    : (typeof structuredDetail?.message === 'string' ? structuredDetail.message : '');
  const errorCode = typeof errorLike?.errorCode === 'string'
    ? errorLike.errorCode
    : (
      typeof payloadLike?.error_code === 'string'
        ? payloadLike.error_code
        : (
          typeof structuredDetail?.code === 'string'
            ? structuredDetail.code
            : (typeof payloadLike?.code === 'string' ? payloadLike.code : '')
        )
    );
  if (errorCode === 'missing_project') return 'missing_project';
  if (errorCode === 'invalid_payload') return 'invalid_payload';
  if (errorCode === 'feature_unavailable') return 'feature_unavailable';
  if (errorCode === 'fetch_failed') return 'fetch_failed';
  if ((status == null || Number.isNaN(status)) && looksLikeMissingProjectMessage(message)) {
    return 'missing_project';
  }
  if (status == null || Number.isNaN(status)) return 'unknown';
  if (status === 404) {
    if (endpoint.includes('/workstation/')) {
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
