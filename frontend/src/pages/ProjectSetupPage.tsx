import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { createProject } from '../api/client';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { buildProjectPath } from '../utils/projectRoutes';

type SupportedSetupMode = 'hybrid' | 'quick_draft';

const MODE_OPTIONS: Array<{
  key: SupportedSetupMode;
  title: string;
  subtitle: string;
  description: string;
  badge?: string;
}> = [
  {
    key: 'hybrid',
    title: 'Guided & Flexible',
    subtitle: 'Full creative freedom with structured checkpoints.',
    description: 'Edit your Blueprint anytime, revise as you go. Stale documents produce warnings, not hard blockers. Ideal for most writers.',
    badge: 'Recommended',
  },
  {
    key: 'quick_draft',
    title: 'Fast & Focused',
    subtitle: 'Streamlined path to a complete draft.',
    description: 'Stronger locks, fewer decisions, faster output. Blueprint must be locked before drafting. Best when you want speed over flexibility.',
  },
];

export function ProjectSetupPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const addToast = useAppStore((s) => s.addToast);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const setMode = useModeStore((s) => s.setMode);

  const [title, setTitle] = useState('');
  const [workflowMode, setWorkflowMode] = useState<SupportedSetupMode>('hybrid');

  const createProjectMutation = useMutation({
    mutationFn: () =>
      createProject({
        title: title.trim(),
        workflow_mode: workflowMode,
        context: {},
      }),
    onSuccess: (project) => {
      setCurrentProject(project, project.title);
      setMode(project.workflow_mode ?? workflowMode);
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      addToast('Project created — opening guided Workflow.', 'success');
      // Auto-advance directly to guided workflow
      navigate(buildProjectPath('/new-run', project.project_id));
    },
    onError: (error: Error) => {
      addToast(`Failed to create project: ${error.message}`, 'error');
    },
  });

  const submitDisabled = !title.trim() || createProjectMutation.isPending;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">New Project</h1>
          <p className="page-subtitle">
            Give your novel a working title and choose how you want to work. You can always change details later.
          </p>
        </div>
      </div>

      <div className="card" style={{ maxWidth: '860px' }}>
        <div className="card-body" style={{ display: 'grid', gap: '1.25rem' }}>
          {/* Title — only required field */}
          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>
              Working title <span style={{ color: 'var(--color-error)' }}>*</span>
            </div>
            <input
              className="input"
              placeholder="e.g., The Last Cartographer"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              autoFocus
            />
            {!title.trim() && (
              <p className="text-xs text-muted" style={{ marginTop: '0.25rem' }}>
                A working title is the only thing you need to get started.
              </p>
            )}
          </label>

          {/* Mode selection — writer-intent framing */}
          <div>
            <div className="text-sm" style={{ marginBottom: '0.5rem', fontWeight: 600 }}>
              How do you want to work?
            </div>
            <div className="mode-cards">
              {MODE_OPTIONS.map((option) => (
                <button
                  key={option.key}
                  type="button"
                  className={`mode-card ${workflowMode === option.key ? 'mode-card--selected' : ''}`}
                  onClick={() => setWorkflowMode(option.key)}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <div className="mode-card-title">{option.title}</div>
                    {option.badge && <span className="mode-card-badge">{option.badge}</span>}
                  </div>
                  <div className="mode-card-desc">
                    <strong>{option.subtitle}</strong> {option.description}
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Time estimate */}
          <div className="time-estimate">
            ⏱ Your first draft outline in ~3 minutes
          </div>

          {/* Actions */}
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            <button
              className="btn btn-primary btn-lg"
              disabled={submitDisabled}
              onClick={() => createProjectMutation.mutate()}
            >
              {createProjectMutation.isPending ? 'Creating…' : 'Create Project & Start Workflow'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
