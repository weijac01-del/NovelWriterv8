import { useNavigate } from 'react-router-dom';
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
  const title = invalidProjectId
    ? `${surfaceLabel} project link is no longer available.`
    : `${surfaceLabel} requires an active project.`;
  const detail = message
    ?? (invalidProjectId
      ? `The project "${invalidProjectId}" is not available in this workspace. This surface stays blocked until you choose another project.`
      : `Choose a project to continue. This surface stays blocked until project context is available.`);

  return (
    <div style={{ display: 'grid', gap: '0.75rem' }}>
      <EmptyState
        variant="blocked"
        title={title}
        message={detail}
        action={{ label: 'Choose a project', onClick: () => navigate('/projects') }}
      />
      {secondaryAction && (
        <div className="flex gap-2" style={{ justifyContent: 'center', flexWrap: 'wrap' }}>
          <button className="btn btn-secondary" onClick={secondaryAction.onClick}>
            {secondaryAction.label}
          </button>
        </div>
      )}
    </div>
  );
}
