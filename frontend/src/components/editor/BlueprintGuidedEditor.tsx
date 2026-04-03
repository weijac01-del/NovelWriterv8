import type { RuntimeControlOption, ValidationError } from '../../types/api';

interface BlueprintGuidedEditorProps {
  data: Record<string, unknown>;
  readonly?: boolean;
  validationErrors: ValidationError[];
  frameworkOptions?: RuntimeControlOption[];
  styleLabel?: string | null;
  onChange: (next: Record<string, unknown>) => void;
}

type SectionStatus = 'complete' | 'attention';

type CharacterEntry = Record<string, unknown>;

const DANGEROUS_KEYS = new Set(['__proto__', 'constructor', 'prototype']);

function cloneData<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T;
}

function getNestedValue(obj: Record<string, unknown>, path: string): unknown {
  return path.split('.').reduce<unknown>((acc, key) => {
    if (acc && typeof acc === 'object' && key in (acc as Record<string, unknown>)) {
      return (acc as Record<string, unknown>)[key];
    }
    return undefined;
  }, obj);
}

function setNestedValue(obj: Record<string, unknown>, path: string, value: unknown): Record<string, unknown> {
  const clone = cloneData(obj);
  const keys = path.split('.');
  if (keys.some((key) => DANGEROUS_KEYS.has(key))) return clone;
  let target: Record<string, unknown> = clone;
  for (const key of keys.slice(0, -1)) {
    const existing = target[key];
    if (!existing || typeof existing !== 'object' || Array.isArray(existing)) {
      target[key] = {};
    }
    target = target[key] as Record<string, unknown>;
  }
  target[keys[keys.length - 1]] = value;
  return clone;
}

function isFilled(value: unknown): boolean {
  if (Array.isArray(value)) return value.length > 0;
  if (typeof value === 'string') return value.trim().length > 0;
  if (typeof value === 'number') return Number.isFinite(value);
  if (typeof value === 'boolean') return true;
  if (value && typeof value === 'object') return Object.keys(value as Record<string, unknown>).length > 0;
  return value != null;
}

function fieldErrorCount(errors: ValidationError[], prefixes: readonly string[]): number {
  return errors.filter((error) => prefixes.some((prefix) => error.field === prefix || error.field.startsWith(`${prefix}.`))).length;
}

function statusVariant(status: SectionStatus): 'success' | 'warning' {
  return status === 'complete' ? 'success' : 'warning';
}

function sectionStatus(errorCount: number, completed: number, total: number): { status: SectionStatus; label: string } {
  if (errorCount > 0 || completed < total) {
    return { status: 'attention', label: `${completed}/${total} complete` };
  }
  return { status: 'complete', label: 'Complete' };
}

function asStringArray(value: unknown): string[] {
  return Array.isArray(value) ? value.filter((item): item is string => typeof item === 'string') : [];
}

function asCharacters(value: unknown): CharacterEntry[] {
  return Array.isArray(value)
    ? value.filter((item): item is CharacterEntry => !!item && typeof item === 'object' && !Array.isArray(item))
    : [];
}

function ErrorList({ errors, prefix }: { errors: ValidationError[]; prefix: string }) {
  const matching = errors.filter((error) => error.field === prefix || error.field.startsWith(`${prefix}.`));
  if (!matching.length) return null;
  return (
    <div className="blueprint-guided-errors">
      {matching.map((error, index) => (
        <p key={`${prefix}-${index}`} className="form-error">{error.message}</p>
      ))}
    </div>
  );
}

export function BlueprintGuidedEditor({
  data,
  readonly = false,
  validationErrors,
  frameworkOptions = [],
  styleLabel,
  onChange,
}: BlueprintGuidedEditorProps) {
  const characters = asCharacters(data.characters);
  const chapterTargets = asStringArray(getNestedValue(data, 'chapter_plan.chapter_targets'));
  const settingRules = asStringArray(getNestedValue(data, 'setting_plan.rules'));
  const locations = asStringArray(getNestedValue(data, 'setting_plan.locations'));
  const canonicalFacts = asStringArray(getNestedValue(data, 'continuity_plan.canonical_facts'));
  const unresolvedThreads = asStringArray(getNestedValue(data, 'continuity_plan.unresolved_threads'));
  const bannedMoves = asStringArray(getNestedValue(data, 'style_controls.banned_moves'));

  const replaceArray = (path: string, value: unknown[]) => onChange(setNestedValue(data, path, value));
  const replaceCharacters = (nextCharacters: CharacterEntry[]) => onChange({ ...cloneData(data), characters: nextCharacters });
  const updateField = (path: string, value: unknown) => onChange(setNestedValue(data, path, value));

  const sections = [
    {
      key: 'positioning',
      title: 'Premise & Positioning',
      description: 'Clarify the core promise, audience, and project focus before drafting.',
      required: [
        'metadata.summary',
        'commercial_positioning.genre',
        'commercial_positioning.audience_segment',
        'commercial_positioning.promise_statement',
      ],
    },
    {
      key: 'structure',
      title: 'Story Structure',
      description: 'Shape the story spine, framework choice, and thematic direction.',
      required: [
        'story_architecture.beat_model',
        'story_architecture.act_summaries',
        'story_architecture.midpoint_turn',
        'story_architecture.climax_design',
        'story_architecture.theme_statement',
      ],
    },
    {
      key: 'cast',
      title: 'Cast',
      description: 'Define the core cast in story terms, not internal schema buckets.',
      required: ['characters'],
    },
    {
      key: 'world',
      title: 'World & Continuity',
      description: 'Capture setting rules, locations, and continuity anchors the draft must respect.',
      required: [
        'setting_plan.setting_overview',
        'setting_plan.rules',
        'continuity_plan.canonical_facts',
      ],
    },
    {
      key: 'chapters',
      title: 'Chapter Outline',
      description: 'Set chapter count, target length, and chapter-level intent.',
      required: [
        'chapter_plan.chapter_count',
        'chapter_plan.target_word_count',
        'chapter_plan.chapter_targets',
      ],
    },
    {
      key: 'controls',
      title: 'Story Controls',
      description: 'Tune framework and style guidance without exposing internal support packs.',
      required: ['story_architecture.framework_id', 'style_controls.palette_id'],
    },
  ] as const;

  const renderTextField = (
    label: string,
    path: string,
    options?: { multiline?: boolean; placeholder?: string; type?: 'text' | 'number' },
  ) => {
    const value = getNestedValue(data, path);
    const inputValue = value == null ? '' : String(value);
    const type = options?.type ?? 'text';
    const className = options?.multiline ? 'textarea' : 'input';
    if (readonly) {
      return (
        <div className="blueprint-guided-field">
          <label className="form-label">{label}</label>
          <div className="blueprint-guided-static">{inputValue || '—'}</div>
          <ErrorList errors={validationErrors} prefix={path} />
        </div>
      );
    }
    return (
      <div className="blueprint-guided-field">
        <label className="form-label">{label}</label>
        {options?.multiline ? (
          <textarea
            className={className}
            rows={4}
            value={inputValue}
            placeholder={options.placeholder}
            onChange={(event) => updateField(path, event.target.value)}
          />
        ) : (
          <input
            type={type}
            className={className}
            value={inputValue}
            placeholder={options?.placeholder}
            onChange={(event) => updateField(path, type === 'number' ? Number(event.target.value || 0) : event.target.value)}
          />
        )}
        <ErrorList errors={validationErrors} prefix={path} />
      </div>
    );
  };

  const renderStringList = (label: string, path: string, values: string[], placeholder: string) => (
    <div className="blueprint-guided-field blueprint-guided-field--wide">
      <label className="form-label">{label}</label>
      <div className="blueprint-guided-token-list">
        {values.length ? values.map((value, index) => (
          <span key={`${path}-${index}`} className="field-token">
            {value}
            {!readonly && (
              <button
                type="button"
                className="field-token-remove"
                aria-label={`Remove ${value}`}
                onClick={() => replaceArray(path, values.filter((_, currentIndex) => currentIndex !== index))}
              >
                ×
              </button>
            )}
          </span>
        )) : <span className="text-muted text-sm">Nothing added yet.</span>}
      </div>
      {!readonly && (
        <input
          type="text"
          className="input input-sm"
          placeholder={placeholder}
          onKeyDown={(event) => {
            if (event.key !== 'Enter') return;
            event.preventDefault();
            const target = event.target as HTMLInputElement;
            const nextValue = target.value.trim();
            if (!nextValue) return;
            replaceArray(path, [...values, nextValue]);
            target.value = '';
          }}
        />
      )}
      <ErrorList errors={validationErrors} prefix={path} />
    </div>
  );

  const renderSlider = (label: string, path: string) => {
    const value = getNestedValue(data, path);
    const numericValue = typeof value === 'number' ? value : Number(value ?? 0);
    const clamped = Math.max(0, Math.min(1, Number.isFinite(numericValue) ? numericValue : 0));
    return (
      <div className="blueprint-guided-slider">
        <div className="blueprint-guided-slider-header">
          <label className="form-label">{label}</label>
          <span className="text-sm text-muted">{Math.round(clamped * 100)}%</span>
        </div>
        {readonly ? (
          <div className="blueprint-guided-static">{Math.round(clamped * 100)}%</div>
        ) : (
          <input
            type="range"
            min={0}
            max={1}
            step={0.05}
            className="range"
            value={clamped}
            onChange={(event) => updateField(path, Number(event.target.value))}
          />
        )}
        <ErrorList errors={validationErrors} prefix={path} />
      </div>
    );
  };

  const renderFrameworkField = () => {
    const value = String(getNestedValue(data, 'story_architecture.framework_id') ?? '');
    return (
      <div className="blueprint-guided-field">
        <label className="form-label">Story framework</label>
        {readonly ? (
          <div className="blueprint-guided-static">
            {(frameworkOptions.find((option) => option.id === value)?.label ?? value) || 'Not selected yet'}
          </div>
        ) : frameworkOptions.length ? (
          <select className="select" value={value} onChange={(event) => updateField('story_architecture.framework_id', event.target.value)}>
            <option value="">Choose a framework</option>
            {frameworkOptions.map((option) => (
              <option key={option.id} value={option.id}>{option.label}</option>
            ))}
          </select>
        ) : (
          <input className="input" value={value} onChange={(event) => updateField('story_architecture.framework_id', event.target.value)} />
        )}
        <ErrorList errors={validationErrors} prefix="story_architecture.framework_id" />
      </div>
    );
  };

  const renderCharacters = () => (
    <div className="blueprint-guided-character-list">
      {characters.length ? characters.map((character, index) => {
        const characterLabel = String(character.name ?? '').trim() || `Character ${index + 1}`;
        return (
          <article key={`${characterLabel}-${index}`} className="blueprint-guided-character-card">
            <div className="blueprint-guided-character-head">
              <div>
                <h4>{characterLabel}</h4>
                <p className="text-sm text-muted">Story role, desire, wound, and arc direction.</p>
              </div>
              {!readonly && (
                <button
                  type="button"
                  className="btn btn-ghost btn-sm"
                  onClick={() => replaceCharacters(characters.filter((_, currentIndex) => currentIndex !== index))}
                >
                  Remove
                </button>
              )}
            </div>
            <div className="blueprint-guided-field-grid">
              {['name', 'role', 'wants', 'needs', 'wound', 'arc'].map((field) => (
                <div key={field} className="blueprint-guided-field">
                  <label className="form-label">{field === 'wants' ? 'Outer goal' : field === 'needs' ? 'Inner need' : field[0].toUpperCase() + field.slice(1)}</label>
                  {readonly ? (
                    <div className="blueprint-guided-static">{String(character[field] ?? '—')}</div>
                  ) : (
                    <input
                      type="text"
                      className="input"
                      value={String(character[field] ?? '')}
                      onChange={(event) => {
                        const nextCharacters = cloneData(characters);
                        nextCharacters[index] = { ...nextCharacters[index], [field]: event.target.value };
                        replaceCharacters(nextCharacters);
                      }}
                    />
                  )}
                </div>
              ))}
            </div>
          </article>
        );
      }) : <div className="blueprint-guided-empty">Add your main cast so the draft has a clear character baseline.</div>}
      {!readonly && (
        <button
          type="button"
          className="btn btn-secondary btn-sm"
          onClick={() => replaceCharacters([...characters, { name: '', role: '', wants: '', needs: '', wound: '', arc: '' }])}
        >
          + Add character
        </button>
      )}
      <ErrorList errors={validationErrors} prefix="characters" />
    </div>
  );

  return (
    <div className="blueprint-guided-editor" data-testid="blueprint-guided-editor">
      <div className="blueprint-guided-topline">
        <div>
          <h2 className="blueprint-guided-title">Blueprint Editor</h2>
          <p className="blueprint-guided-subtitle">
            Edit the writer-facing Blueprint directly. Internal governance and source details stay in advanced surfaces.
          </p>
        </div>
        <div className="blueprint-guided-step-list" role="list" aria-label="Blueprint editing flow">
          <span role="listitem">1. Edit the Blueprint</span>
          <span role="listitem">2. Save your changes</span>
          <span role="listitem">3. Run a readiness check</span>
          <span role="listitem">4. Lock the Blueprint for drafting</span>
        </div>
      </div>

      <div className="blueprint-guided-grid">
        {sections.map((section) => {
          const completed = section.required.filter((path) => isFilled(getNestedValue(data, path))).length;
          const errors = fieldErrorCount(validationErrors, section.required);
          const state = sectionStatus(errors, completed, section.required.length);
          return (
            <section key={section.key} className="blueprint-guided-card">
              <div className="blueprint-guided-card-head">
                <div>
                  <h3>{section.title}</h3>
                  <p>{section.description}</p>
                </div>
                <span className={`badge badge-${statusVariant(state.status)}`}>{state.label}</span>
              </div>

              {section.key === 'positioning' && (
                <div className="blueprint-guided-field-grid">
                  {renderTextField('Blueprint focus', 'metadata.summary', { multiline: true, placeholder: 'Summarize the core promise of the novel.' })}
                  {renderTextField('Genre', 'commercial_positioning.genre', { placeholder: 'Primary genre' })}
                  {renderTextField('Subgenre', 'commercial_positioning.subgenre', { placeholder: 'Optional subgenre' })}
                  {renderTextField('Audience', 'commercial_positioning.audience_segment', { placeholder: 'Who is this for?' })}
                  {renderTextField('Promise', 'commercial_positioning.promise_statement', { multiline: true, placeholder: 'What experience should the novel deliver?' })}
                  {renderTextField('Series plan', 'commercial_positioning.series_strategy', { placeholder: 'Standalone, duology, trilogy…' })}
                </div>
              )}

              {section.key === 'structure' && (
                <div className="blueprint-guided-field-grid">
                  {renderFrameworkField()}
                  {renderTextField('Beat model', 'story_architecture.beat_model', { placeholder: 'Three-act, save-the-cat…' })}
                  {renderStringList('Act summaries', 'story_architecture.act_summaries', asStringArray(getNestedValue(data, 'story_architecture.act_summaries')), 'Add an act summary and press Enter')}
                  {renderTextField('Midpoint turn', 'story_architecture.midpoint_turn', { multiline: true })}
                  {renderTextField('Climax design', 'story_architecture.climax_design', { multiline: true })}
                  {renderTextField('Theme statement', 'story_architecture.theme_statement', { multiline: true })}
                  {renderTextField('Framework notes', 'story_architecture.framework_notes', { multiline: true })}
                </div>
              )}

              {section.key === 'cast' && renderCharacters()}

              {section.key === 'world' && (
                <div className="blueprint-guided-field-grid">
                  {renderTextField('Setting overview', 'setting_plan.setting_overview', { multiline: true })}
                  {renderStringList('Setting rules', 'setting_plan.rules', settingRules, 'Add a setting rule and press Enter')}
                  {renderStringList('Key locations', 'setting_plan.locations', locations, 'Add a location and press Enter')}
                  {renderStringList('Canonical facts', 'continuity_plan.canonical_facts', canonicalFacts, 'Add a continuity fact and press Enter')}
                  {renderStringList('Unresolved threads', 'continuity_plan.unresolved_threads', unresolvedThreads, 'Add a thread and press Enter')}
                </div>
              )}

              {section.key === 'chapters' && (
                <div className="blueprint-guided-field-grid">
                  {renderTextField('Chapter count', 'chapter_plan.chapter_count', { type: 'number' })}
                  {renderTextField('Target word count', 'chapter_plan.target_word_count', { type: 'number' })}
                  {renderTextField('POV plan', 'chapter_plan.pov_plan')}
                  {renderTextField('Cliffhanger cadence', 'chapter_plan.cliffhanger_cadence')}
                  {renderStringList('Chapter targets', 'chapter_plan.chapter_targets', chapterTargets, 'Add a chapter target and press Enter')}
                </div>
              )}

              {section.key === 'controls' && (
                <div className="blueprint-guided-controls">
                  <div className="blueprint-guided-static-card">
                    <span className="blueprint-guided-static-label">Current style direction</span>
                    <strong>{styleLabel ?? String(getNestedValue(data, 'style_controls.palette_id') ?? 'Not selected yet')}</strong>
                    <span className="text-sm text-muted">Advanced support-pack IDs stay out of this editor.</span>
                  </div>
                  <div className="blueprint-guided-slider-grid">
                    {renderSlider('Tone', 'style_controls.tone')}
                    {renderSlider('Diction', 'style_controls.diction')}
                    {renderSlider('Rhythm', 'style_controls.rhythm')}
                    {renderSlider('Narration distance', 'style_controls.narration_distance')}
                    {renderSlider('Content intensity', 'style_controls.content_intensity')}
                  </div>
                  {renderStringList('Avoided moves', 'style_controls.banned_moves', bannedMoves, 'Add a banned move and press Enter')}
                </div>
              )}
            </section>
          );
        })}
      </div>

      <section className="blueprint-guided-card blueprint-guided-card--readiness">
        <div className="blueprint-guided-card-head">
          <div>
            <h3>Readiness</h3>
            <p>Use readiness to confirm the Blueprint is complete enough to lock for drafting.</p>
          </div>
          <span className={`badge badge-${validationErrors.length ? 'warning' : 'success'}`}>
            {validationErrors.length ? `${validationErrors.length} issues to resolve` : 'Ready to check'}
          </span>
        </div>
        <div className="blueprint-guided-readiness-list">
          <div>
            <strong>What to confirm next</strong>
            <ul>
              <li>The premise, audience, and promise are clear.</li>
              <li>The story structure and chapter intent match the book you want to draft.</li>
              <li>The cast, world, and continuity facts are usable without opening source JSON.</li>
            </ul>
          </div>
          <div>
            <strong>Current signals</strong>
            {validationErrors.length ? (
              <div className="blueprint-guided-errors">
                {validationErrors.map((error, index) => <p key={`readiness-${index}`} className="form-error">{error.message}</p>)}
              </div>
            ) : (
              <p className="text-sm text-muted">Save when ready, then run a readiness check from the action bar.</p>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
