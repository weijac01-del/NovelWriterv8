import { useNavigate } from 'react-router-dom';

interface ProjectContextGateProps {
  surfaceLabel: string;
  invalidProjectId?: string | null;
  message?: string;
  secondaryAction?: {
    label: string;
    onClick: () => void;
  };
}

export function ProjectContextGate({
  surfaceLabel,
  invalidProjectId,
  message,
  secondaryAction,
}: ProjectContextGateProps) {
  const navigate = useNavigate();
  const title = invalidProjectId
    ? 'This link does not resolve to a valid project.'
    : `Select a project to open ${surfaceLabel}.`;
  const detail = message
    ?? (invalidProjectId
      ? `The requested project "${invalidProjectId}" could not be opened. Re-select a project to restore context.`
      : `${surfaceLabel} always works against an active project. Choose a project first, or use an explicitly global view where available.`);

  return (
    <div className="card">
      <div className="card-body">
        <div className="empty-state">
          <div className="empty-state-icon">{invalidProjectId ? '⚠️' : '📚'}</div>
          <p className="empty-state-message" style={{ marginBottom: '0.5rem' }}>
            {title}
          </p>
          <p className="text-sm text-muted" style={{ marginBottom: '1rem', textAlign: 'center', maxWidth: 520 }}>
            {detail}
          </p>
          <div className="flex gap-2" style={{ justifyContent: 'center', flexWrap: 'wrap' }}>
            <button className="btn btn-primary" onClick={() => navigate('/projects')}>
              Choose Project
            </button>
            {secondaryAction && (
              <button className="btn btn-secondary" onClick={secondaryAction.onClick}>
                {secondaryAction.label}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
