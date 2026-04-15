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
    ? 'That project link is no longer available.'
    : `Choose a project to continue in ${surfaceLabel}.`;
  const detail = message
    ?? (invalidProjectId
      ? `The project "${invalidProjectId}" is not available in this workspace anymore. Choose another project to keep writing.`
      : `${surfaceLabel} needs an active project. Choose one below, or create a new project before you continue.`);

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
              Choose a project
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
