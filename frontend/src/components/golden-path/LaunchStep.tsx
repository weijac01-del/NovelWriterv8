import { useState } from 'react';

interface LaunchStepProps {
  onLaunch: (input: LaunchInput) => void;
  isSubmitting: boolean;
}

export interface LaunchInput {
  projectName: string;
  genre: string;
  themes: string;
  seed: string;
  chapterCount: number;
}

const GENRE_OPTIONS = [
  'Literary Fiction',
  'Science Fiction',
  'Fantasy',
  'Mystery / Thriller',
  'Romance',
  'Historical Fiction',
  'Horror',
  'Young Adult',
  'Other',
];

export function LaunchStep({ onLaunch, isSubmitting }: LaunchStepProps) {
  const [projectName, setProjectName] = useState('');
  const [genre, setGenre] = useState('');
  const [themes, setThemes] = useState('');
  const [seed, setSeed] = useState('');
  const [chapterCount, setChapterCount] = useState(12);

  const canLaunch = projectName.trim().length > 0;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!canLaunch || isSubmitting) return;
    onLaunch({
      projectName: projectName.trim(),
      genre,
      themes: themes.trim(),
      seed: seed.trim(),
      chapterCount,
    });
  };

  return (
    <form className="gp-launch" onSubmit={handleSubmit}>
      <div className="gp-launch-header">
        <h2 className="gp-launch-title">Start a New Novel Run</h2>
        <p className="gp-launch-subtitle">
          Provide a project name and optional inspiration. NovelWriter will generate concepts,
          build a spec, plan chapters, draft your novel, and run quality checks — all automatically.
        </p>
      </div>

      <div className="gp-launch-form">
        {/* Project name — required */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-project-name">
            Project Name <span className="gp-field-required">*</span>
          </label>
          <input
            id="gp-project-name"
            type="text"
            className="gp-field-input"
            placeholder="e.g. The Midnight Garden"
            value={projectName}
            onChange={(e) => setProjectName(e.target.value)}
            autoFocus
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">A name for this novel project. This is the only required field.</span>
        </div>

        {/* Genre — optional */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-genre">
            Genre <span className="gp-field-optional">optional</span>
          </label>
          <select
            id="gp-genre"
            className="gp-field-input"
            value={genre}
            onChange={(e) => setGenre(e.target.value)}
            disabled={isSubmitting}
          >
            <option value="">— Select a genre —</option>
            {GENRE_OPTIONS.map((g) => (
              <option key={g} value={g}>{g}</option>
            ))}
          </select>
          <span className="gp-field-hint">Helps guide concept generation. The system will choose if left blank.</span>
        </div>

        {/* Themes — optional */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-themes">
            Themes &amp; Keywords <span className="gp-field-optional">optional</span>
          </label>
          <input
            id="gp-themes"
            type="text"
            className="gp-field-input"
            placeholder="e.g. redemption, family secrets, coastal town"
            value={themes}
            onChange={(e) => setThemes(e.target.value)}
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">Comma-separated themes or keywords to inspire the story.</span>
        </div>

        {/* Seed / inspiration — optional */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-seed">
            Seed Inspiration <span className="gp-field-optional">optional</span>
          </label>
          <textarea
            id="gp-seed"
            className="gp-field-textarea"
            placeholder="A brief premise, an opening line, a mood, a world detail — anything that sparks the story…"
            rows={4}
            value={seed}
            onChange={(e) => setSeed(e.target.value)}
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">Free-form text the system will use as creative input. Completely optional.</span>
        </div>

        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-chapter-count">
            Chapter Count <span className="gp-field-optional">optional</span>
          </label>
          <input
            id="gp-chapter-count"
            type="number"
            min={3}
            max={60}
            className="gp-field-input"
            value={chapterCount}
            onChange={(e) => setChapterCount(Number(e.target.value || 12))}
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">Controls the scope of the generated chapter plan and draft.</span>
        </div>
      </div>

      {/* What happens next */}
      <div className="gp-launch-explainer">
        <h3 className="gp-launch-explainer-title">What happens when you click Run?</h3>
        <ol className="gp-launch-steps-preview">
          <li><strong>Concept Generation</strong> — The system creates and evaluates multiple story concepts</li>
          <li><strong>Novel Spec</strong> — A detailed specification is built and validated</li>
          <li><strong>Spec Lock</strong> — The spec is locked to ensure consistency</li>
          <li><strong>Chapter Planning &amp; Drafting</strong> — Chapters are planned and written</li>
          <li><strong>Quality Assurance</strong> — Continuity checks and evaluation run automatically</li>
          <li><strong>Export</strong> — Your finished draft is packaged for download</li>
        </ol>
      </div>

      <div className="gp-launch-actions">
        <button
          type="submit"
          className="btn btn-primary gp-launch-btn"
          disabled={!canLaunch || isSubmitting}
        >
          {isSubmitting ? 'Launching…' : '🚀 Run NovelWriter'}
        </button>
        {!canLaunch && (
          <span className="gp-launch-hint">Enter a project name to begin</span>
        )}
      </div>
    </form>
  );
}
