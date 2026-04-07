import { useState } from 'react';

interface LaunchStepProps {
  onLaunch: (input: LaunchInput) => void;
  isSubmitting: boolean;
  initialTitle?: string;
  initialGenre?: string;
  initialThemes?: string;
  initialSeed?: string;
  initialChapterCount?: number;
  initialStructureModel?: string;
  initialWordCount?: number | null;
}

export interface LaunchInput {
  projectName: string;
  genre: string;
  themes: string;
  seed: string;
  chapterCount: number;
  useAiDrafting: boolean;
  structureModel: string;
  wordCount: number | null;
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

export function LaunchStep({
  onLaunch,
  isSubmitting,
  initialTitle = '',
  initialGenre = '',
  initialThemes = '',
  initialSeed = '',
  initialChapterCount = 12,
  initialStructureModel = '',
  initialWordCount = null,
}: LaunchStepProps) {
  const [projectName, setProjectName] = useState(initialTitle);
  const [genre, setGenre] = useState(initialGenre);
  const [themes, setThemes] = useState(initialThemes);
  const [seed, setSeed] = useState(initialSeed);
  const [chapterCount, setChapterCount] = useState(initialChapterCount);
  const [useAiDrafting, setUseAiDrafting] = useState(true);
  const [structureModel, setStructureModel] = useState(initialStructureModel);
  const [wordCount, setWordCount] = useState<number | null>(initialWordCount);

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
      useAiDrafting,
      structureModel,
      wordCount,
    });
  };

  return (
    <form className="gp-launch" onSubmit={handleSubmit}>
      <div className="gp-launch-header">
        <h2 className="gp-launch-title">Start a New Novel Project</h2>
        <p className="gp-launch-subtitle">
          Enter a working title and optional story seed. NovelWriter will develop your concept,
          build a blueprint, plan chapters, draft your manuscript, and run editorial checks — all automatically.
        </p>
      </div>

      <div className="gp-launch-form">
        {/* Working title — required */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-project-name">
            Working Title <span className="gp-field-required">*</span>
          </label>
          <input
            id="gp-project-name"
            name="gp-project-name"
            type="text"
            className="gp-field-input"
            placeholder="e.g. The Midnight Garden"
            value={projectName}
            onChange={(e) => setProjectName(e.target.value)}
            autoFocus
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">Your working title. This is the only required field.</span>
        </div>

        {/* Genre — optional */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-genre">
            Genre <span className="gp-field-optional">optional</span>
          </label>
          <select
            id="gp-genre"
            name="gp-genre"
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
          <span className="gp-field-hint">Helps guide concept development. The system will choose if left blank.</span>
        </div>

        {/* Themes — optional */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-themes">
            Themes &amp; Keywords <span className="gp-field-optional">optional</span>
          </label>
          <input
            id="gp-themes"
            name="gp-themes"
            type="text"
            className="gp-field-input"
            placeholder="e.g. redemption, family secrets, coastal town"
            value={themes}
            onChange={(e) => setThemes(e.target.value)}
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">Comma-separated themes or keywords to inspire the story.</span>
        </div>

        {/* Story Seed — optional */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-seed">
            Story Seed <span className="gp-field-optional">optional</span>
          </label>
          <textarea
            id="gp-seed"
            name="gp-seed"
            className="gp-field-textarea"
            placeholder="A premise seed, opening image, mood, or stray idea the system can build from…"
            rows={4}
            value={seed}
            onChange={(e) => setSeed(e.target.value)}
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">A premise seed, opening image, mood, or stray idea the system can build from. Completely optional.</span>
        </div>

        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-chapter-count">
            Chapter Count <span className="gp-field-optional">optional</span>
          </label>
          <input
            id="gp-chapter-count"
            name="gp-chapter-count"
            type="number"
            min={3}
            max={60}
            className="gp-field-input"
            value={chapterCount}
            onChange={(e) => setChapterCount(Number(e.target.value || 12))}
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">Controls the scope of the generated chapter outline and draft.</span>
        </div>

        {/* Target word count — optional */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-word-count">
            Target Word Count <span className="gp-field-optional">optional</span>
          </label>
          <input
            id="gp-word-count"
            name="gp-word-count"
            type="number"
            min={5000}
            step={1000}
            className="gp-field-input"
            placeholder="e.g. 80000"
            value={wordCount ?? ''}
            onChange={(e) => {
              const val = e.target.value;
              setWordCount(val ? Number(val) : null);
            }}
            disabled={isSubmitting}
          />
          <span className="gp-field-hint">Overall manuscript target in words. Defaults to chapter count × 5,000 if left blank.</span>
        </div>

        {/* Structure model — optional */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-structure-model">
            Story Structure Model <span className="gp-field-optional">optional</span>
          </label>
          <select
            id="gp-structure-model"
            name="gp-structure-model"
            className="gp-field-input"
            value={structureModel}
            onChange={(e) => setStructureModel(e.target.value)}
            disabled={isSubmitting}
          >
            <option value="">— No preference —</option>
            <option value="Three-Act Structure">Three-Act Structure</option>
            <option value="Hero's Journey">Hero's Journey</option>
            <option value="Save the Cat">Save the Cat</option>
            <option value="Freytag's Pyramid">Freytag's Pyramid</option>
            <option value="Seven-Point Story Structure">Seven-Point Story Structure</option>
            <option value="Snowflake Method">Snowflake Method</option>
            <option value="Other">Other</option>
          </select>
          <span className="gp-field-hint">Shapes the chapter outline structure. The system will choose if left blank.</span>
        </div>

        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-use-ai-drafting">
            AI Drafting <span className="gp-field-optional">recommended</span>
          </label>
          <label className="flex gap-2" htmlFor="gp-use-ai-drafting">
            <input
              id="gp-use-ai-drafting"
              name="gp-use-ai-drafting"
              type="checkbox"
              checked={useAiDrafting}
              onChange={(e) => setUseAiDrafting(e.target.checked)}
              disabled={isSubmitting}
            />
            <span>Use AI drafting for chapter prose with template fallback if AI is unavailable.</span>
          </label>
          <span className="gp-field-hint">
            Guided Workflow now defaults to AI drafting, but you can switch back to deterministic drafting if needed.
          </span>
        </div>
      </div>

      {/* What happens next */}
      <div className="gp-launch-explainer">
        <h3 className="gp-launch-explainer-title">What happens next?</h3>
        <ol className="gp-launch-steps-preview">
          <li><strong>Concept Development</strong> — The system creates and evaluates multiple story concepts</li>
          <li><strong>Novel Blueprint</strong> — A detailed blueprint is built and validated</li>
          <li><strong>Blueprint Lock</strong> — The blueprint is locked to ensure consistency across all stages</li>
          <li><strong>Chapter Planning &amp; Drafting</strong> — Chapters are planned and written</li>
          <li><strong>Editorial Review</strong> — Continuity checks and quality assessment run automatically</li>
          <li><strong>Export Package</strong> — Your finished draft is assembled for download</li>
        </ol>
      </div>

      <div className="gp-launch-actions">
        <button
          type="submit"
          className="btn btn-primary gp-launch-btn"
          disabled={!canLaunch || isSubmitting}
        >
          {isSubmitting ? 'Launching…' : '🚀 Start Guided Workflow'}
        </button>
        {!canLaunch && (
          <span className="gp-launch-hint">Enter a working title to begin</span>
        )}
      </div>
    </form>
  );
}
