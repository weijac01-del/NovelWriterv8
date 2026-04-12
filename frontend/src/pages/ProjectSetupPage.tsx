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
  effects: string[];
}> = [
  {
    key: 'hybrid',
    title: 'Guided & Flexible',
    subtitle: 'Full creative freedom with structured checkpoints.',
    description: 'Edit your Blueprint anytime, revise as you go. Stale documents produce warnings, not hard blockers. Ideal for most writers.',
    badge: 'Recommended',
    effects: [
      'Blueprint can be edited after locking (with review)',
      'Stale documents show warnings, not blockers',
      'Standard planning rigor and review tolerance',
      'Relaxed readiness threshold for drafting',
    ],
  },
  {
    key: 'quick_draft',
    title: 'Fast & Focused',
    subtitle: 'Streamlined path to a complete draft.',
    description: 'Stronger locks, fewer decisions, faster output. Your Blueprint must be locked before drafting begins. Best when you want speed over flexibility.',
    effects: [
      'Blueprint must be locked before drafting begins',
      'Stale documents block progress until resolved',
      'Stronger lock posture across all documents',
      'Strict readiness threshold and review tolerance',
    ],
  },
];

export function ProjectSetupPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const addToast = useAppStore((s) => s.addToast);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const setMode = useModeStore((s) => s.setMode);

  const [title, setTitle] = useState('');
  const [genre, setGenre] = useState('');
  const [targetChapters, setTargetChapters] = useState('');
  const [targetWordCount, setTargetWordCount] = useState('');
  const [structureModel, setStructureModel] = useState('');
  const [premise, setPremise] = useState('');
  const [workflowMode, setWorkflowMode] = useState<SupportedSetupMode>('hybrid');

  const createProjectMutation = useMutation({
    mutationFn: () => {
      const context: Record<string, string> = {};
      if (genre) context.genre = genre;
      if (targetChapters.trim()) context.target_chapters = targetChapters.trim();
      if (targetWordCount.trim()) context.target_word_count = targetWordCount.trim();
      if (structureModel) context.structure_model = structureModel;
      const trimmedPremise = premise.trim();
      if (trimmedPremise) context.premise = trimmedPremise;
      return createProject({
        title: title.trim(),
        workflow_mode: workflowMode,
        context,
      });
    },
    onSuccess: (project) => {
      setCurrentProject(project, project.title);
      setMode(project.workflow_mode ?? workflowMode);
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      addToast('Project created — opening Blueprint.', 'success');
      // Navigate to Blueprint so the seeded project data is immediately visible.
      // Blueprint reads from the project record and allows generating or manually
      // writing all planning documents from there.
      navigate(buildProjectPath('/blueprint', project.project_id));
    },
    onError: (error: Error) => {
      addToast(`Failed to create project: ${error.message}`, 'error');
    },
  });

  const submitDisabled = !title.trim() || createProjectMutation.isPending;

  return (
    <div className="new-project-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">New Project</h1>
          <p className="page-subtitle new-project-subtitle">
            Give your novel a working title and choose how you want to work. You can always change details later.
          </p>
          <p className="text-sm text-muted new-project-required-note">
            Required: <strong>Working title</strong>. All other fields are optional setup helpers.
          </p>
        </div>
      </div>

      <div className="card new-project-card">
        <div className="card-body new-project-form">
          {/* Title — only required field */}
          <label className="new-project-field">
            <div className="text-sm new-project-field-label">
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
              <p className="text-xs text-muted new-project-helper">
                A working title is the only thing you need to get started.
              </p>
            )}
          </label>

          {/* Genre */}
          <label className="new-project-field">
            <div className="text-sm new-project-field-label">
              Genre <span className="new-project-optional">Optional</span>
            </div>
            <select
              className="select"
              value={genre}
              onChange={(e) => setGenre(e.target.value)}
            >
              <option value="">Select a genre…</option>
              <option value="Fantasy">Fantasy</option>
              <option value="Science Fiction">Science Fiction</option>
              <option value="Mystery">Mystery</option>
              <option value="Thriller">Thriller</option>
              <option value="Romance">Romance</option>
              <option value="Literary Fiction">Literary Fiction</option>
              <option value="Historical Fiction">Historical Fiction</option>
              <option value="Horror">Horror</option>
              <option value="Young Adult">Young Adult</option>
              <option value="Other">Other</option>
            </select>
          </label>

          {/* Target chapter count & word count — side by side */}
          <div className="new-project-field-row">
            <label className="new-project-field">
              <div className="text-sm new-project-field-label">
                Target chapter count <span className="new-project-optional">Optional</span>
              </div>
              <input
                className="input"
                type="number"
                min={1}
                inputMode="numeric"
                placeholder="e.g., 25"
                value={targetChapters}
                onChange={(e) => setTargetChapters(e.target.value)}
              />
            </label>
            <label className="new-project-field">
              <div className="text-sm new-project-field-label">
                Target word count <span className="new-project-optional">Optional</span>
              </div>
              <input
                className="input"
                type="number"
                min={1}
                inputMode="numeric"
                placeholder="e.g., 80000"
                value={targetWordCount}
                onChange={(e) => setTargetWordCount(e.target.value)}
              />
            </label>
          </div>

          {/* Story structure model */}
          <label className="new-project-field">
            <div className="text-sm new-project-field-label">
              Story structure model <span className="new-project-optional">Optional</span>
            </div>
            <p className="text-xs text-muted new-project-helper">
              Choose a framework to shape chapter pacing and Blueprint guidance.
            </p>
            <select
              className="select"
              value={structureModel}
              onChange={(e) => setStructureModel(e.target.value)}
            >
              <option value="">Select a framework…</option>
              <option value="Three-Act Structure">Three-Act Structure</option>
              <option value="Hero's Journey">Hero&apos;s Journey</option>
              <option value="Save the Cat">Save the Cat</option>
              <option value="Freytag's Pyramid">Freytag&apos;s Pyramid</option>
              <option value="Seven-Point Story Structure">Seven-Point Story Structure</option>
              <option value="Snowflake Method">Snowflake Method</option>
              <option value="Other">Other</option>
            </select>
          </label>

          {/* Short premise */}
          <label className="new-project-field">
            <div className="text-sm new-project-field-label">
              Short premise <span className="new-project-optional">Optional</span>
            </div>
            <textarea
              className="input new-project-premise-input"
              rows={3}
              maxLength={500}
              placeholder="A one-sentence description of your novel's core concept"
              value={premise}
              onChange={(e) => setPremise(e.target.value)}
            />
            <p className="text-xs text-muted new-project-counter">
              {premise.length}/500
            </p>
          </label>

          {/* Mode selection — writer-intent framing */}
          <div>
            <div className="text-sm new-project-field-label" style={{ marginBottom: '0.5rem' }}>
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
                  {option.effects.length > 0 && (
                    <ul className={`mode-card-effects ${workflowMode === option.key ? 'mode-card-effects--active' : ''}`}>
                      {option.effects.map((effect) => (
                        <li key={effect} className="text-xs text-muted">{effect}</li>
                      ))}
                    </ul>
                  )}
                </button>
              ))}
            </div>
          </div>

          {/* Actions */}
          <div className="new-project-actions">
            <button
              className="btn btn-primary btn-lg"
              disabled={submitDisabled}
              onClick={() => createProjectMutation.mutate()}
            >
              {createProjectMutation.isPending ? 'Creating…' : 'Create Project'}
            </button>
            <button className="btn btn-secondary btn-lg" type="button" onClick={() => navigate('/projects')}>
              Cancel
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
