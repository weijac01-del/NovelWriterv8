import { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { createProject } from '../api/client';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { buildProjectPath } from '../utils/projectRoutes';
import { SETUP_MODE_ICONS } from '../lib/icons/uiIcons';

type SupportedSetupMode = 'hybrid' | 'quick_draft';

const MODE_OPTIONS: Array<{
  key: SupportedSetupMode;
  title: string;
  description: string;
  detail: string;
  badge?: string;
}> = [
  {
    key: 'hybrid',
    title: 'Hybrid',
    description: 'Work through each stage with structured guidance — planning, world-building, then chapters.',
    detail: 'Best when you want full structure and step-by-step direction through your first draft.',
    badge: 'Recommended',
  },
  {
    key: 'quick_draft',
    title: 'Quick Draft',
    description: 'After Blueprint setup, go straight to chapter drafting without stage-by-stage guidance.',
    detail: 'Best when you already know your story and want a leaner, faster drafting path.',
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
  const [showOptionalSetup, setShowOptionalSetup] = useState(false);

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
      // Navigate to Blueprint first because it is the upstream governing
      // design surface for the project. Planning documents are authored later
      // in Planning Studio under Blueprint guidance.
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
          <p className="page-subtitle new-project-subtitle">Give your novel a working title, choose your writing mode, and begin.</p>
          <p className="text-sm text-muted new-project-required-note">Only the title is required right now.</p>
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
                This is the only required field.
              </p>
            )}
          </label>

          <section className="new-project-optional-section">
            <div className="new-project-optional-header">
              <div>
                <div className="text-sm new-project-field-label">Optional Blueprint setup</div>
                <p className="text-xs text-muted new-project-helper">Add details now if you want Blueprint to start with more context.</p>
              </div>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => setShowOptionalSetup((show) => !show)}
                aria-expanded={showOptionalSetup}
              >
                {showOptionalSetup ? 'Hide optional setup' : 'Customize setup'}
              </button>
            </div>

            {showOptionalSetup && (
              <div className="new-project-optional-grid">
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
                    placeholder="One sentence about your novel's core conflict"
                    value={premise}
                    onChange={(e) => setPremise(e.target.value)}
                  />
                  <p className="text-xs text-muted new-project-counter">
                    {premise.length}/500
                  </p>
                </label>
              </div>
            )}
          </section>

          {/* Mode selection — writer-intent framing */}
          <div>
            <div className="text-sm new-project-field-label" style={{ marginBottom: '0.5rem' }}>
              Writing mode
            </div>
            <div className="mode-cards">
              {MODE_OPTIONS.map((option) => {
                const ModeIcon = SETUP_MODE_ICONS[option.key];
                return (
                  <button
                    key={option.key}
                    type="button"
                    className={`mode-card ${workflowMode === option.key ? 'mode-card--selected' : ''}`}
                    onClick={() => setWorkflowMode(option.key)}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      <span aria-hidden="true" style={{ display: 'inline-flex', color: 'var(--color-text-muted)' }}>
                        <ModeIcon size={16} />
                      </span>
                      <div className="mode-card-title">{option.title}</div>
                      {option.badge && <span className="mode-card-badge">{option.badge}</span>}
                    </div>
                    <div className="mode-card-desc">{option.description}</div>
                  </button>
                );
              })}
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
                  <div className="mode-card-desc">{option.description}</div>
                  <div className="mode-card-detail">{option.detail}</div>
                </button>
              ))}
            </div>
          </div>

          {/* Actions */}
          <div className="new-project-actions">
            <p className="text-xs text-muted new-project-actions-note">You can adjust setup details later in Blueprint.</p>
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
