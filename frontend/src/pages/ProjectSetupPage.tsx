import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { createProject } from '../api/client';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { buildProjectPath } from '../utils/projectRoutes';

type SupportedSetupMode = 'hybrid' | 'quick_draft';

const MODE_DESCRIPTIONS: Record<SupportedSetupMode, { summary: string; details: string[] }> = {
  hybrid: {
    summary: 'Balanced governance with flexible upstream documents and standard readiness gates.',
    details: [
      'Blueprint lock recommended but not required before drafting',
      'Stale documents produce warnings (not hard blockers)',
      'Standard editorial tolerance with moderate planning rigor',
      'Optional deeper planning documents available',
    ],
  },
  quick_draft: {
    summary: 'Fastest path to a draft with the strongest lock posture and strict enforcement.',
    details: [
      'Blueprint must be locked before drafting',
      'Stale documents are blocking and must be resolved',
      'Strict readiness threshold and editorial tolerance',
      'Fewer document branches — minimal planning overhead',
    ],
  },
};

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
  const modeInfo = MODE_DESCRIPTIONS[workflowMode];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">New Project Setup</h1>
          <p className="page-subtitle">
            Create a project record, select an operating mode, and capture initial context.
          </p>
        </div>
      </div>

      <div className="card" style={{ maxWidth: '860px' }}>
        <div className="card-body" style={{ display: 'grid', gap: '1rem' }}>
          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Project title <span style={{ color: 'var(--color-error)' }}>*</span></div>
            <input
              className="input"
              placeholder="e.g., The Last Cartographer"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
            {!title.trim() && <p className="text-xs text-muted" style={{ marginTop: '0.25rem' }}>A title is required to create the project.</p>}
          </label>

          <div>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Operating mode</div>
            <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem' }}>
              <button
                type="button"
                className={`btn ${workflowMode === 'hybrid' ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setWorkflowMode('hybrid')}
              >
                Hybrid
              </button>
              <button
                type="button"
                className={`btn ${workflowMode === 'quick_draft' ? 'btn-primary' : 'btn-secondary'}`}
                onClick={() => setWorkflowMode('quick_draft')}
              >
                Quick Draft
              </button>
            </div>
            <div className="card" style={{ background: 'var(--color-bg-secondary)', padding: '0.75rem' }}>
              <p className="text-sm" style={{ marginBottom: '0.5rem', fontWeight: 500 }}>{modeInfo.summary}</p>
              <ul style={{ paddingLeft: '1.25rem', margin: 0 }}>
                {modeInfo.details.map((detail, i) => (
                  <li key={i} className="text-xs text-muted" style={{ marginBottom: '0.125rem' }}>{detail}</li>
                ))}
              </ul>
            </div>
          </div>

          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Core premise</div>
            <textarea
              className="textarea project-setup-textarea"
              rows={3}
              placeholder="One-paragraph premise for the story and its narrative promise."
              value={premise}
              onChange={(e) => setPremise(e.target.value)}
            />
          </label>

          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Audience and tone</div>
            <textarea
              className="textarea project-setup-textarea project-setup-textarea--compact"
              rows={2}
              placeholder="Target readers, tone, and positioning notes."
              value={audience}
              onChange={(e) => setAudience(e.target.value)}
            />
          </label>

          <label>
            <div className="text-sm" style={{ marginBottom: '0.375rem', fontWeight: 600 }}>Initial constraints</div>
            <textarea
              className="textarea project-setup-textarea project-setup-textarea--compact"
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
