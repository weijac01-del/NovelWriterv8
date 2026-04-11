/**
 * Standard error classification utility for user-facing error messages.
 *
 * Maps API errors and network failures to writer-friendly messages that
 * can be displayed via EmptyState or toast notifications.
 */

export type ErrorType =
  | 'save_failed'
  | 'fetch_failed'
  | 'feature_unavailable'
  | 'missing_project'
  | 'invalid_payload'
  | 'unknown';

export interface ClassifiedError {
  type: ErrorType;
  userMessage: string;
  canRetry: boolean;
}

/**
 * Classify an unknown error into a user-friendly message.
 */
export function classifyError(error: unknown): ClassifiedError {
  if (!error) {
    return { type: 'unknown', userMessage: 'An unexpected error occurred.', canRetry: true };
  }

  // Handle API errors with status codes
  const status = (error as { status?: number }).status;
  const message = (error as { message?: string }).message ?? '';

  if (status === 404) {
    return {
      type: 'fetch_failed',
      userMessage: 'This resource could not be found.',
      canRetry: false,
    };
  }
  if (status === 422) {
    return {
      type: 'invalid_payload',
      userMessage: "The data couldn't be saved — check for missing or invalid fields.",
      canRetry: false,
    };
  }
  if (status === 500) {
    return {
      type: 'save_failed',
      userMessage: 'Something went wrong on the server.',
      canRetry: true,
    };
  }
  if (status != null && status >= 400 && status < 500) {
    return {
      type: 'fetch_failed',
      userMessage: message || 'The request could not be completed.',
      canRetry: false,
    };
  }
  if (status != null && status >= 500) {
    return {
      type: 'save_failed',
      userMessage: 'Something went wrong on the server.',
      canRetry: true,
    };
  }

  // Network / connection errors
  if (
    message.toLowerCase().includes('network') ||
    message.toLowerCase().includes('failed to fetch') ||
    message.toLowerCase().includes('connection')
  ) {
    return {
      type: 'fetch_failed',
      userMessage: 'Connection issue — check your network.',
      canRetry: true,
    };
  }

  return {
    type: 'unknown',
    userMessage: message || 'An unexpected error occurred.',
    canRetry: true,
  };
}
