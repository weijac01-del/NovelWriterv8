import type { ValidationError } from '../../types/api';

interface ValidationCalloutProps {
  errors: ValidationError[];
  isValid: boolean;
}

export function ValidationCallout({ errors, isValid }: ValidationCalloutProps) {
  if (isValid) {
    return (
      <div className="validation-callout valid">
        <div className="validation-callout-header">
          <span>✓</span>
          <span>Validation passed — artifact is valid</span>
        </div>
      </div>
    );
  }

  return (
    <div className="validation-callout invalid">
      <div className="validation-callout-header">
        <span>✕</span>
        <span>{errors.length} validation error{errors.length !== 1 ? 's' : ''} found</span>
      </div>
      {errors.map((err) => (
        <div key={`${err.field}-${err.type}`} className="validation-error-item">
          <span className="validation-error-field">{err.field}</span>
          <span>{err.message}</span>
        </div>
      ))}
    </div>
  );
}
