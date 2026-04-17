import { useState } from 'react';

export interface StructureModelOption {
  id: string;
  label: string;
}

/** Fallback options used when governed content is unavailable. */
const FALLBACK_STRUCTURE_MODEL_OPTIONS: StructureModelOption[] = [
  { id: 'Three-Act Structure', label: 'Three-Act Structure' },
  { id: "Hero's Journey", label: "Hero's Journey" },
  { id: 'Save the Cat', label: 'Save the Cat' },
  { id: "Freytag's Pyramid", label: "Freytag's Pyramid" },
  { id: 'Seven-Point Story Structure', label: 'Seven-Point Story Structure' },
  { id: 'Snowflake Method', label: 'Snowflake Method' },
  { id: 'Other', label: 'Other' },
];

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
  /** Governed structure model options. Falls back to hardcoded if empty. */
  structureModelOptions?: StructureModelOption[];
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
  structureModelOptions,
}: LaunchStepProps) {
  const models = structureModelOptions && structureModelOptions.length > 0
    ? structureModelOptions
    : FALLBACK_STRUCTURE_MODEL_OPTIONS;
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
        <h2 className="gp-launch-title">Start your guided project setup</h2>
        <p className="gp-launch-subtitle">
          Start with a working title and a story spark. Guided Workflow will help you choose the
          strongest direction, shape your Blueprint, and hand the project off to the main writing
          surfaces.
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
          <span className="gp-field-hint">Helps steer the concept options. NovelWriter can choose a fit if you leave this blank.</span>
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
          <span className="gp-field-hint">Add a few themes, moods, or keywords to guide the story direction.</span>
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
          <span className="gp-field-hint">A premise seed, opening image, mood, or stray idea NovelWriter can build from.</span>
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
          <span className="gp-field-hint">Sets the rough scope for planning and drafting.</span>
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
          <span className="gp-field-hint">Optional overall draft target. If blank, NovelWriter estimates one from your chapter count.</span>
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
            {models.map((model) => (
              <option key={model.id} value={model.label}>{model.label}</option>
            ))}
          </select>
          <span className="gp-field-hint">Gives Guided Workflow a preferred story shape. NovelWriter can choose one for you if needed.</span>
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
            <span>Use AI drafting for chapter prose, with template fallback if AI is unavailable.</span>
          </label>
          <span className="gp-field-hint">
            Leave this on for a fuller guided pass, or turn it off if you want template-only drafting support.
          </span>
        </div>
      </div>

      <div className="gp-launch-explainer">
        <h3 className="gp-launch-explainer-title">What happens next</h3>
        <p className="gp-field-hint" style={{ margin: 0 }}>
          You&apos;ll review concept options, lock your Blueprint, and then continue into planning,
          drafting, and editorial review.
        </p>
      </div>

      <div className="gp-launch-actions">
        <button
          type="submit"
          className="btn btn-primary gp-launch-btn"
          disabled={!canLaunch || isSubmitting}
        >
          {isSubmitting ? 'Starting…' : '🚀 Start guided setup'}
        </button>
        {!canLaunch && (
          <span className="gp-launch-hint">Enter a working title to begin</span>
        )}
      </div>
    </form>
  );
}
