import { useNavigate } from 'react-router-dom';
import { AlertTriangle, BookOpen } from 'lucide-react';
import { EmptyState } from './EmptyState';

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
  const Icon = invalidProjectId ? AlertTriangle : BookOpen;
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
        <EmptyState
          variant={invalidProjectId ? 'error' : 'empty'}
          icon={Icon}
          title={title}
          detail={detail}
          action={{
            label: 'Choose a project',
            onClick: () => navigate('/projects'),
          }}
        />
        {secondaryAction && (
          <div className="flex" style={{ justifyContent: 'center', marginTop: '0.75rem' }}>
            <button className="btn btn-secondary" onClick={secondaryAction.onClick}>
              {secondaryAction.label}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
