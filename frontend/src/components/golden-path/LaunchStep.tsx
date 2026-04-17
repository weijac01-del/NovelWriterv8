import { useEffect, useReducer, useState } from 'react';

export interface StructureModelOption {
  /** Governed asset ID — the canonical selection value. */
  id: string;
  /** Human-readable display label. */
  label: string;
}

/**
 * Fallback options used only when the governed bundle is unavailable (degraded mode).
 *
 * Must cover every governed ID that normalizeStructureModelId() can intentionally
 * return without governed bundle options present (i.e. all IDs in GOVERNED_STRUCTURE_MODEL_IDS
 * in goldenPath.ts). Labels must match the live governed bundle labels exactly so
 * that degraded-mode display is coherent with governed-mode display.
 */
const FALLBACK_STRUCTURE_MODEL_OPTIONS: StructureModelOption[] = [
  { id: 'save_the_cat', label: 'Save the Cat' },
  { id: 'hero_journey', label: "Hero's Journey" },
  { id: 'snowflake_progression', label: 'Snowflake 3-Disaster Spine' },
  { id: 'chapter_24', label: '24-Chapter / 25-Beat Commercial Spine' },
  { id: 'seven_basic_plots', label: 'Seven Basic Plots' },
  { id: 'custom', label: 'Custom / Freeform' },
];

interface LaunchStepProps {
  onLaunch: (input: LaunchInput) => void;
  isSubmitting: boolean;
  initialTitle?: string;
  initialGenre?: string;
  initialThemes?: string;
  initialSeed?: string;
  initialChapterCount?: number;
  initialStructureModelId?: string;
  structureModelHydrationKey?: string;
  initialWordCount?: number | null;
  /**
   * Governed structure model options from the guided_workflow bundle.
   * When provided and non-empty, these are the live authoritative source.
   * When absent or empty, FALLBACK_STRUCTURE_MODEL_OPTIONS activates (degraded mode).
   */
  structureModelOptions?: StructureModelOption[];
}

export interface LaunchInput {
  projectName: string;
  genre: string;
  themes: string;
  seed: string;
  chapterCount: number;
  useAiDrafting: boolean;
  /** Governed structure model asset ID, or empty string for no preference. */
  structureModelId: string;
  /** Human-readable label for the selected structure model (for display/seed). */
  structureModelLabel: string;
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

type StructureModelSelectionState = {
  selectedId: string;
  hydrationKey: string;
  userHasChosen: boolean;
};

type StructureModelSelectionAction =
  | {
    type: 'hydrate';
    initialStructureModelId: string;
    hydrationKey: string;
  }
  | {
    type: 'user_select';
    value: string;
  };

function structureModelSelectionReducer(
  state: StructureModelSelectionState,
  action: StructureModelSelectionAction,
): StructureModelSelectionState {
  if (action.type === 'user_select') {
    return {
      ...state,
      selectedId: action.value,
      userHasChosen: true,
    };
  }

  if (action.hydrationKey !== state.hydrationKey) {
    return {
      selectedId: action.initialStructureModelId,
      hydrationKey: action.hydrationKey,
      userHasChosen: false,
    };
  }

  if (state.userHasChosen || state.selectedId === action.initialStructureModelId) {
    return state;
  }

  return {
    ...state,
    selectedId: action.initialStructureModelId,
  };
}

export function LaunchStep({
  onLaunch,
  isSubmitting,
  initialTitle = '',
  initialGenre = '',
  initialThemes = '',
  initialSeed = '',
  initialChapterCount = 12,
  initialStructureModelId = '',
  structureModelHydrationKey = '',
  initialWordCount = null,
  structureModelOptions,
}: LaunchStepProps) {
  // Use governed options when available; fall back to hardcoded in degraded mode.
  const models =
    structureModelOptions && structureModelOptions.length > 0
      ? structureModelOptions
      : FALLBACK_STRUCTURE_MODEL_OPTIONS;

  const [projectName, setProjectName] = useState(initialTitle);
  const [genre, setGenre] = useState(initialGenre);
  const [themes, setThemes] = useState(initialThemes);
  const [seed, setSeed] = useState(initialSeed);
  const [chapterCount, setChapterCount] = useState(initialChapterCount);
  const [useAiDrafting, setUseAiDrafting] = useState(true);
  const [structureModelSelection, dispatchStructureModelSelection] = useReducer(
    structureModelSelectionReducer,
    {
      selectedId: initialStructureModelId,
      hydrationKey: structureModelHydrationKey,
      userHasChosen: false,
    },
  );
  const [wordCount, setWordCount] = useState<number | null>(initialWordCount);

  useEffect(() => {
    dispatchStructureModelSelection({
      type: 'hydrate',
      initialStructureModelId,
      hydrationKey: structureModelHydrationKey,
    });
  }, [initialStructureModelId, structureModelHydrationKey]);

  const canLaunch = projectName.trim().length > 0;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!canLaunch || isSubmitting) return;
    const selectedModel = models.find((m) => m.id === structureModelSelection.selectedId);
    onLaunch({
      projectName: projectName.trim(),
      genre,
      themes: themes.trim(),
      seed: seed.trim(),
      chapterCount,
      useAiDrafting,
      structureModelId: structureModelSelection.selectedId,
      structureModelLabel: selectedModel?.label ?? '',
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

        {/* Structure model — governed-ID-first select */}
        <div className="gp-field">
          <label className="gp-field-label" htmlFor="gp-structure-model">
            Story Structure Model <span className="gp-field-optional">optional</span>
          </label>
          <select
            id="gp-structure-model"
            name="gp-structure-model"
            className="gp-field-input"
            value={structureModelSelection.selectedId}
            onChange={(e) => {
              dispatchStructureModelSelection({ type: 'user_select', value: e.target.value });
            }}
            disabled={isSubmitting}
          >
            <option value="">— No preference —</option>
            {/* option value is the governed asset ID; display text is the human label */}
            {models.map((model) => (
              <option key={model.id} value={model.id}>{model.label}</option>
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
