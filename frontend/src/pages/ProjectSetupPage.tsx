import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { createProject } from '../api/client';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { buildProjectPath } from '../utils/projectRoutes';

type SupportedSetupMode = 'hybrid' | 'quick_draft';

export function ProjectSetupPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const addToast = useAppStore((s) => s.addToast);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const setMode = useModeStore((s) => s.setMode);

  const [title, setTitle] = useState('');
  const [workflowMode, setWorkflowMode] = useState<SupportedSetupMode>('hybrid');
  const [premise, setPremise] = useState('');
  const [audience, setAudience] = useState('');
  const [constraints, setConstraints] = useState('');
  const [createdProjectId, setCreatedProjectId] = useState<string | null>(null);

  const createProjectMutation = useMutation({
    mutationFn: () =>
      createProject({
        title: title.trim(),
        workflow_mode: workflowMode,
        context: {
          premise: premise.trim(),
          audience: audience.trim(),
          constraints: constraints.trim(),
        },
      }),
    onSuccess: (project) => {
      setCreatedProjectId(project.project_id);
      setCurrentProject(project, project.title);
      setMode(project.workflow_mode ?? workflowMode);
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      addToast('Project created. Project context is now active.', 'success');
      navigate(buildProjectPath('/dashboard', project.project_id));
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
          <h1 className="page-title">New Project Setup</h1>
          <p className="page-subtitle">
            Start by creating a project record, selecting operating mode, and capturing initial context.
          </p>
        </div>
      </div>

      <div className="card" style={{ maxWidth: '860px' }}>
        <div className="card-body" style={{ display: 'grid', gap: '1rem' }}>
          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Project title</div>
            <input
              className="form-input"
              placeholder="e.g., The Last Cartographer"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
          </label>

          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Operating mode</div>
            <select
              className="form-input"
              value={workflowMode}
              onChange={(e) => setWorkflowMode(e.target.value as SupportedSetupMode)}
            >
              <option value="hybrid">Hybrid</option>
              <option value="quick_draft">Quick Draft</option>
            </select>
          </label>

          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Core premise</div>
            <textarea
              className="form-input"
              rows={3}
              placeholder="One-paragraph premise for the story and its narrative promise."
              value={premise}
              onChange={(e) => setPremise(e.target.value)}
            />
          </label>

          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Audience and tone</div>
            <textarea
              className="form-input"
              rows={2}
              placeholder="Target readers, tone, and positioning notes."
              value={audience}
              onChange={(e) => setAudience(e.target.value)}
            />
          </label>

          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Initial constraints</div>
            <textarea
              className="form-input"
              rows={2}
              placeholder="Any guardrails, must-haves, or production constraints."
              value={constraints}
              onChange={(e) => setConstraints(e.target.value)}
            />
          </label>

          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            <button className="btn btn-primary" disabled={submitDisabled} onClick={() => createProjectMutation.mutate()}>
              {createProjectMutation.isPending ? 'Creating…' : 'Create Project'}
            </button>
            {createdProjectId && (
              <button className="btn btn-secondary" onClick={() => navigate(buildProjectPath('/new-run', createdProjectId))}>
                Continue to Workflow
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
