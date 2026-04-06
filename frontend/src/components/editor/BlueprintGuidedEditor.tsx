import { useState, type Dispatch, type ReactNode, type SetStateAction } from 'react';
import type {
  ArtifactEditorProfile,
  EditorProfileFieldOption,
  EditorProfileWriterSection,
  ValidationError,
} from '../../types/api';
import { Badge } from '../shared/Badge';

interface BlueprintGuidedEditorProps {
  data: Record<string, unknown>;
  readonly?: boolean;
  validationErrors?: ValidationError[];
  profile?: ArtifactEditorProfile | null;
  onChange: (data: Record<string, unknown>) => void;
  onRequestAdvancedMode?: () => void;
}

type StringMap = Record<string, string>;
type PlainObject = Record<string, unknown>;

const DEFAULT_SECTIONS: EditorProfileWriterSection[] = [
  {
    id: 'premise-positioning',
    label: 'Premise & Positioning',
    description: 'Shape the project promise, target audience, and market position.',
    field_paths: ['metadata.summary', 'commercial_positioning'],
  },
  {
    id: 'story-structure',
    label: 'Story Structure',
    description: 'Define the governing structure, beats, and thematic turn.',
    field_paths: ['story_architecture'],
  },
  {
    id: 'cast',
    label: 'Cast',
    description: 'Track major characters and the relationship pressure they carry.',
    field_paths: ['characters', 'relationships'],
  },
  {
    id: 'world-continuity',
    label: 'World & Continuity',
    description: 'Capture world and setting details, world rules, and continuity commitments.',
    field_paths: ['setting_plan', 'world_rules', 'continuity_plan'],
  },
  {
    id: 'chapter-outline',
    label: 'Chapter Outline',
    description: 'Keep the chapter plan explicit before drafting begins.',
    field_paths: ['chapter_plan'],
  },
  {
    id: 'story-controls',
    label: 'Story Controls',
    description: 'Choose the framework, style direction, and supporting control packs.',
    field_paths: ['style_controls', 'runtime_controls', 'qa_expectations'],
  },
  {
    id: 'revision-export',
    label: 'Revision & Export',
    description: 'Record revision priorities and export expectations.',
    field_paths: ['revision_posture', 'export_posture'],
  },
  {
    id: 'blueprint-details',
    label: 'Blueprint Details',
    description: 'Secondary document context and linked blueprint references.',
    field_paths: ['metadata', 'lock_status', 'child_document_summaries'],
    secondary: true,
  },
];

const DEFAULT_ADVANCED_ONLY_FIELDS = [
  'governance',
  'linked_documents',
  'dependencies',
  'mode_metadata',
  'governing_baseline',
  'compiled_governing_snapshot',
  'schema_authority',
];

const DEFAULT_FIELD_LABELS: Record<string, string> = {
  'metadata.summary': 'Blueprint Summary',
  'metadata.status': 'Document Status',
  'metadata.version': 'Document Version',
  'metadata.tags': 'Keywords',
  'commercial_positioning.genre': 'Genre',
  'commercial_positioning.subgenre': 'Subgenre',
  'commercial_positioning.audience_segment': 'Target Audience',
  'commercial_positioning.promise_statement': 'Reader Promise',
  'commercial_positioning.trope_bundle.must': 'Must-Have Tropes',
  'commercial_positioning.trope_bundle.prefer': 'Preferred Tropes',
  'commercial_positioning.trope_bundle.avoid': 'Avoid Tropes',
  'commercial_positioning.comps_shape': 'Comp Titles',
  'commercial_positioning.series_strategy': 'Series Plan',
  'story_architecture.beat_model': 'Story Structure Framework',
  'story_architecture.framework_id': 'Story Structure Framework',
  'story_architecture.framework_notes': 'Framework Notes',
  'story_architecture.act_summaries': 'Act Summaries',
  'story_architecture.midpoint_turn': 'Midpoint Turn',
  'story_architecture.climax_design': 'Climax Design',
  'story_architecture.theme_statement': 'Theme Statement',
  'story_architecture.twist_budget': 'Twist Budget',
  'chapter_plan.chapter_count': 'Chapter Count',
  'chapter_plan.target_word_count': 'Target Word Count',
  'chapter_plan.chapter_targets': 'Chapter Targets',
  'chapter_plan.pov_plan': 'POV Plan',
  'chapter_plan.cliffhanger_cadence': 'Cliffhanger Cadence',
  'style_controls.palette_id': 'Style Direction',
  'style_controls.tone': 'Tone',
  'style_controls.diction': 'Diction',
  'style_controls.rhythm': 'Rhythm',
  'style_controls.narration_distance': 'Narration Distance',
  'style_controls.content_intensity': 'Content Intensity',
  'style_controls.banned_moves': 'Avoid These Moves',
  'runtime_controls.genre_bundle_id': 'Genre Bundle',
  'runtime_controls.style_preset_id': 'Style Preset',
  'runtime_controls.selected_packs.voice_pack_id': 'Voice Pack',
  'runtime_controls.selected_packs.diction_pack_id': 'Diction Pack',
  'runtime_controls.selected_packs.scene_lexicon_pack_id': 'Scene Lexicon Pack',
  'runtime_controls.selected_packs.phrase_pattern_pack_id': 'Phrase Pattern Pack',
  'runtime_controls.selected_packs.editorial_rule_pack_id': 'Editorial Rules',
  'runtime_controls.selected_packs.narrative_graph_id': 'Narrative Graph',
  'runtime_controls.control_notes': 'Story Control Notes',
  qa_expectations: 'Readiness Expectations',
};

const EMPTY_BLUEPRINT: Record<string, unknown> = {
  commercial_positioning: {
    genre: '',
    subgenre: '',
    audience_segment: '',
    promise_statement: '',
    trope_bundle: { must: [], prefer: [], avoid: [] },
    comps_shape: [],
    series_strategy: '',
  },
  story_architecture: {
    beat_model: '',
    framework_id: null,
    framework_notes: '',
    act_summaries: [],
    midpoint_turn: '',
    climax_design: '',
    theme_statement: '',
    twist_budget: 0,
  },
  chapter_plan: {
    chapter_count: 0,
    target_word_count: 0,
    chapter_targets: [],
    pov_plan: '',
    cliffhanger_cadence: '',
  },
  setting_plan: {
    setting_overview: '',
    rules: [],
    locations: [],
  },
  continuity_plan: {
    canonical_facts: [],
    setup_payoff_pairs: [],
    unresolved_threads: [],
  },
  style_controls: {
    palette_id: '',
    tone: 0.5,
    diction: 0.5,
    rhythm: 0.5,
    narration_distance: 0.5,
    content_intensity: 0.5,
    banned_moves: [],
  },
  runtime_controls: {
    genre_bundle_id: null,
    style_preset_id: null,
    selected_packs: {
      voice_pack_id: null,
      diction_pack_id: null,
      scene_lexicon_pack_id: null,
      phrase_pattern_pack_id: null,
      editorial_rule_pack_id: null,
      narrative_graph_id: null,
    },
    control_notes: [],
  },
  revision_posture: {
    priorities: [],
    non_regression_constraints: [],
  },
  export_posture: {
    working_bundle: { scope: 'project', required_artifacts: [], audit_notes: [] },
    release_bundle: { scope: 'release', required_artifacts: [], audit_notes: [] },
  },
};

const sectionCardStyle = {
  border: '1px solid var(--color-border, #d1d5db)',
  borderRadius: 'var(--radius-lg, 16px)',
  padding: '16px',
  background: 'var(--color-surface, #fff)',
} as const;

function isPlainObject(value: unknown): value is PlainObject {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function deepClone<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T;
}

function toSegments(path: string): string[] {
  return path.split('.').filter(Boolean);
}

function getValue(source: Record<string, unknown>, path: string): unknown {
  return toSegments(path).reduce<unknown>((current, segment) => {
    if (Array.isArray(current)) {
      const index = Number(segment);
      return Number.isInteger(index) ? current[index] : undefined;
    }
    if (isPlainObject(current)) {
      return current[segment];
    }
    return undefined;
  }, source);
}

function setValue(source: Record<string, unknown>, path: string, value: unknown): Record<string, unknown> {
  const clone = deepClone(source);
  const segments = toSegments(path);
  if (segments.length === 0) return clone;

  let current: unknown = clone;
  for (let index = 0; index < segments.length - 1; index += 1) {
    const segment = segments[index];
    const nextSegment = segments[index + 1];
    if (Array.isArray(current)) {
      const arrayIndex = Number(segment);
      if (!Number.isInteger(arrayIndex)) return clone;
      if (current[arrayIndex] == null) current[arrayIndex] = /^\d+$/.test(nextSegment) ? [] : {};
      current = current[arrayIndex];
      continue;
    }
    if (!isPlainObject(current)) return clone;
    if (!Object.prototype.hasOwnProperty.call(current, segment) || current[segment] == null) {
      current[segment] = /^\d+$/.test(nextSegment) ? [] : {};
    }
    current = current[segment];
  }

  const finalSegment = segments[segments.length - 1];
  if (Array.isArray(current)) {
    const finalIndex = Number(finalSegment);
    if (Number.isInteger(finalIndex)) current[finalIndex] = value;
    return clone;
  }
  if (isPlainObject(current)) current[finalSegment] = value;
  return clone;
}

function ensureArray(value: unknown): unknown[] {
  return Array.isArray(value) ? value : [];
}

function ensureObject(value: unknown, fallback: Record<string, unknown>): Record<string, unknown> {
  return isPlainObject(value) ? value : deepClone(fallback);
}

function pathId(path: string): string {
  return `blueprint-path-${path.replace(/[^a-zA-Z0-9_-]/g, '-')}`;
}

function sectionId(section: string): string {
  return `blueprint-section-${section}`;
}

function fieldErrors(errors: ValidationError[], path: string): ValidationError[] {
  return errors.filter((error) => error.field === path || error.field.startsWith(`${path}.`));
}

function sectionIssueCount(errors: ValidationError[], section: EditorProfileWriterSection): number {
  return errors.filter((error) => section.field_paths.some((path) => error.field === path || error.field.startsWith(`${path}.`))).length;
}

function optionLabel(options: EditorProfileFieldOption[], id: string | null | undefined): string | null {
  if (!id) return null;
  return options.find((option) => option.id === id)?.label ?? id;
}

function optionSummary(options: EditorProfileFieldOption[], id: string | null | undefined): string | null {
  if (!id) return null;
  return options.find((option) => option.id === id)?.summary ?? null;
}

function titleCaseFallback(value: string): string {
  return value.replace(/_/g, ' ').replace(/\b\w/g, (match) => match.toUpperCase());
}

function StringListEditor({
  path,
  items,
  readonly,
  label,
  draftValues,
  setDraftValues,
  onUpdate,
  errors,
}: {
  path: string;
  items: string[];
  readonly: boolean;
  label: string;
  draftValues: StringMap;
  setDraftValues: Dispatch<SetStateAction<StringMap>>;
  onUpdate: (value: string[]) => void;
  errors: ValidationError[];
}) {
  return (
    <div data-blueprint-path={path} id={pathId(path)} style={{ display: 'grid', gap: 8 }}>
      <label className="form-label">{label}</label>
      {items.length === 0 ? <p className="text-xs text-muted">Nothing added yet.</p> : null}
      {items.map((item, index) => (
        <div key={`${path}-${index}`} style={{ display: 'flex', gap: 8, alignItems: 'center' }} data-blueprint-path={`${path}.${index}`}>
          <input
            className="input"
            value={item}
            onChange={(event) => {
              const next = [...items];
              next[index] = event.target.value;
              onUpdate(next);
            }}
            disabled={readonly}
          />
          {!readonly ? (
            <button className="btn btn-ghost btn-sm" type="button" onClick={() => onUpdate(items.filter((_, itemIndex) => itemIndex !== index))}>
              Remove
            </button>
          ) : null}
        </div>
      ))}
      {!readonly ? (
        <div style={{ display: 'flex', gap: 8 }}>
          <input
            className="input"
            value={draftValues[path] ?? ''}
            placeholder="Add item"
            onChange={(event) => setDraftValues((current) => ({ ...current, [path]: event.target.value }))}
          />
          <button
            className="btn btn-secondary btn-sm"
            type="button"
            onClick={() => {
              const nextValue = (draftValues[path] ?? '').trim();
              if (!nextValue) return;
              onUpdate([...items, nextValue]);
              setDraftValues((current) => ({ ...current, [path]: '' }));
            }}
          >
            Add
          </button>
        </div>
      ) : null}
      {fieldErrors(errors, path).map((error) => (
        <p key={`${path}-${error.field}-${error.type}`} className="form-error">{error.message}</p>
      ))}
    </div>
  );
}

export function BlueprintGuidedEditor({
  data,
  readonly = false,
  validationErrors = [],
  profile,
  onChange,
  onRequestAdvancedMode,
}: BlueprintGuidedEditorProps) {
  const sections = profile?.writer_sections?.length ? profile.writer_sections : DEFAULT_SECTIONS;
  const labels = { ...DEFAULT_FIELD_LABELS, ...(profile?.field_labels ?? {}) };
  const advancedOnlyFields = profile?.advanced_only_fields ?? DEFAULT_ADVANCED_ONLY_FIELDS;
  const fieldOptions = profile?.field_options ?? {};
  const [draftValues, setDraftValues] = useState<StringMap>({});
  const [openSectionsState, setOpenSections] = useState<Record<string, boolean>>(
    () => Object.fromEntries(sections.map((section) => [section.id, true])),
  );
  const openSections = sections.reduce<Record<string, boolean>>((acc, section) => {
    acc[section.id] = openSectionsState[section.id] ?? true;
    return acc;
  }, {});

  const update = (path: string, value: unknown) => onChange(setValue(data, path, value));
  const updateListItem = (path: string, index: number, key: string, value: unknown) => {
    const current = ensureArray(getValue(data, path));
    const next = current.map((item, itemIndex) => (
      itemIndex === index && isPlainObject(item)
        ? { ...item, [key]: value }
        : item
    ));
    update(path, next);
  };
  const addListItem = (path: string, template: Record<string, unknown>) => {
    const current = ensureArray(getValue(data, path));
    update(path, [...current, deepClone(template)]);
  };
  const removeListItem = (path: string, index: number) => {
    const current = ensureArray(getValue(data, path));
    update(path, current.filter((_, itemIndex) => itemIndex !== index));
  };

  const styleDirectionOptions = fieldOptions['style_controls.palette_id'] ?? [];
  const storyFrameworkOptions = fieldOptions['story_architecture.framework_id'] ?? [];
  const genreOptions = fieldOptions['runtime_controls.genre_bundle_id'] ?? [];
  const stylePresetOptions = fieldOptions['runtime_controls.style_preset_id'] ?? [];
  const voicePackOptions = fieldOptions['runtime_controls.selected_packs.voice_pack_id'] ?? [];
  const dictionPackOptions = fieldOptions['runtime_controls.selected_packs.diction_pack_id'] ?? [];
  const sceneLexiconOptions = fieldOptions['runtime_controls.selected_packs.scene_lexicon_pack_id'] ?? [];
  const phrasePatternOptions = fieldOptions['runtime_controls.selected_packs.phrase_pattern_pack_id'] ?? [];
  const editorialRuleOptions = fieldOptions['runtime_controls.selected_packs.editorial_rule_pack_id'] ?? [];
  const narrativeGraphOptions = fieldOptions['runtime_controls.selected_packs.narrative_graph_id'] ?? [];

  const metadata = ensureObject(getValue(data, 'metadata'), { summary: '', status: '', version: '', tags: [] });
  const commercialPositioning = ensureObject(getValue(data, 'commercial_positioning'), EMPTY_BLUEPRINT.commercial_positioning as Record<string, unknown>);
  const storyArchitecture = ensureObject(getValue(data, 'story_architecture'), EMPTY_BLUEPRINT.story_architecture as Record<string, unknown>);
  const settingPlan = ensureObject(getValue(data, 'setting_plan'), EMPTY_BLUEPRINT.setting_plan as Record<string, unknown>);
  const chapterPlan = ensureObject(getValue(data, 'chapter_plan'), EMPTY_BLUEPRINT.chapter_plan as Record<string, unknown>);
  const styleControls = ensureObject(getValue(data, 'style_controls'), EMPTY_BLUEPRINT.style_controls as Record<string, unknown>);
  const runtimeControls = ensureObject(getValue(data, 'runtime_controls'), EMPTY_BLUEPRINT.runtime_controls as Record<string, unknown>);
  const continuityPlan = ensureObject(getValue(data, 'continuity_plan'), EMPTY_BLUEPRINT.continuity_plan as Record<string, unknown>);
  const revisionPosture = ensureObject(getValue(data, 'revision_posture'), EMPTY_BLUEPRINT.revision_posture as Record<string, unknown>);
  const exportPosture = ensureObject(getValue(data, 'export_posture'), EMPTY_BLUEPRINT.export_posture as Record<string, unknown>);
  const workingBundle = ensureObject(exportPosture.working_bundle, { scope: 'project', required_artifacts: [], audit_notes: [] });
  const releaseBundle = ensureObject(exportPosture.release_bundle, { scope: 'release', required_artifacts: [], audit_notes: [] });
  const tropeBundle = ensureObject(commercialPositioning.trope_bundle, { must: [], prefer: [], avoid: [] });
  const characters = ensureArray(getValue(data, 'characters')) as Array<Record<string, unknown>>;
  const relationships = ensureArray(getValue(data, 'relationships')) as Array<Record<string, unknown>>;
  const worldRules = ensureArray(getValue(data, 'world_rules')) as Array<Record<string, unknown>>;
  const qaExpectations = ensureArray(getValue(data, 'qa_expectations')) as string[];
  const childDocumentSummaries = ensureArray(getValue(data, 'child_document_summaries')) as Array<Record<string, unknown>>;

  const sourceModeLabel = profile?.source_mode_label ?? 'Advanced Source';

  const focusIssue = (field: string) => {
    const advancedOnly = advancedOnlyFields.some((path) => field === path || field.startsWith(`${path}.`));
    if (advancedOnly) {
      onRequestAdvancedMode?.();
      return;
    }
    const section = sections.find((candidate) => candidate.field_paths.some((path) => field === path || field.startsWith(`${path}.`)));
    if (section) setOpenSections((current) => ({ ...current, [section.id]: true }));
    const parts = toSegments(field);
    const candidates: string[] = [];
    for (let index = parts.length; index > 0; index -= 1) candidates.push(parts.slice(0, index).join('.'));
    const found = candidates
      .map((candidate) => document.querySelector<HTMLElement>(`[data-blueprint-path="${candidate}"]`) ?? document.getElementById(pathId(candidate)))
      .find(Boolean);
    if (found) {
      found.scrollIntoView({ behavior: 'smooth', block: 'center' });
      if ('focus' in found) found.focus();
      return;
    }
    if (section) {
      document.getElementById(sectionId(section.id))?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      return;
    }
    onRequestAdvancedMode?.();
  };

  const renderTextField = (labelPath: string, path: string, multiline = false) => (
    <div data-blueprint-path={path} id={pathId(path)} style={{ display: 'grid', gap: 6 }}>
      <label className="form-label" htmlFor={`${pathId(path)}-input`}>{labels[labelPath] ?? labels[path] ?? titleCaseFallback(path)}</label>
      {multiline ? (
        <textarea
          id={`${pathId(path)}-input`}
          className="textarea"
          rows={4}
          value={String(getValue(data, path) ?? '')}
          onChange={(event) => update(path, event.target.value)}
          disabled={readonly}
        />
      ) : (
        <input
          id={`${pathId(path)}-input`}
          className="input"
          value={String(getValue(data, path) ?? '')}
          onChange={(event) => update(path, event.target.value)}
          disabled={readonly}
        />
      )}
      {fieldErrors(validationErrors, path).map((error) => (
        <p key={`${path}-${error.field}-${error.type}`} className="form-error">{error.message}</p>
      ))}
    </div>
  );

  const renderNumberField = (labelPath: string, path: string) => (
    <div data-blueprint-path={path} id={pathId(path)} style={{ display: 'grid', gap: 6 }}>
      <label className="form-label" htmlFor={`${pathId(path)}-input`}>{labels[labelPath] ?? labels[path] ?? titleCaseFallback(path)}</label>
      <input
        id={`${pathId(path)}-input`}
        type="number"
        className="input"
        value={String(getValue(data, path) ?? 0)}
        onChange={(event) => update(path, Number(event.target.value))}
        disabled={readonly}
      />
      {fieldErrors(validationErrors, path).map((error) => (
        <p key={`${path}-${error.field}-${error.type}`} className="form-error">{error.message}</p>
      ))}
    </div>
  );

  const renderSelectField = (labelPath: string, path: string, options: EditorProfileFieldOption[], allowEmpty = false) => {
    const value = getValue(data, path);
    const stringValue = typeof value === 'string' ? value : value == null ? '' : String(value);
    return (
      <div data-blueprint-path={path} id={pathId(path)} style={{ display: 'grid', gap: 6 }}>
        <label className="form-label" htmlFor={`${pathId(path)}-input`}>{labels[labelPath] ?? labels[path] ?? titleCaseFallback(path)}</label>
        <select
          id={`${pathId(path)}-input`}
          className="select"
          value={stringValue}
          onChange={(event) => update(path, event.target.value || null)}
          disabled={readonly}
        >
          {allowEmpty ? <option value="">Not set yet</option> : null}
          {options.map((option) => (
            <option key={`${path}-${option.id}`} value={option.id}>{option.label}</option>
          ))}
        </select>
        {optionSummary(options, stringValue) ? <p className="text-xs text-muted">{optionSummary(options, stringValue)}</p> : null}
        {fieldErrors(validationErrors, path).map((error) => (
          <p key={`${path}-${error.field}-${error.type}`} className="form-error">{error.message}</p>
        ))}
      </div>
    );
  };

  const renderRangeField = (path: string) => {
    const numeric = Number(getValue(data, path) ?? 0);
    const value = Number.isFinite(numeric) ? numeric : 0;
    return (
      <div data-blueprint-path={path} id={pathId(path)} style={{ display: 'grid', gap: 6 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <label className="form-label" htmlFor={`${pathId(path)}-input`} style={{ marginBottom: 0 }}>{labels[path] ?? titleCaseFallback(path)}</label>
          <span className="text-xs text-muted">{value.toFixed(2)}</span>
        </div>
        <input
          id={`${pathId(path)}-input`}
          type="range"
          min={0}
          max={1}
          step={0.05}
          value={value}
          className="range"
          onChange={(event) => update(path, Number(event.target.value))}
          disabled={readonly}
        />
        {fieldErrors(validationErrors, path).map((error) => (
          <p key={`${path}-${error.field}-${error.type}`} className="form-error">{error.message}</p>
        ))}
      </div>
    );
  };

  const renderSection = (section: EditorProfileWriterSection, content: ReactNode) => {
    const issueCount = sectionIssueCount(validationErrors, section);
    return (
      <section key={section.id} id={sectionId(section.id)} style={sectionCardStyle}>
        <button
          type="button"
          className="btn btn-ghost"
          onClick={() => setOpenSections((current) => ({ ...current, [section.id]: !current[section.id] }))}
          style={{ width: '100%', justifyContent: 'space-between', padding: 0, marginBottom: openSections[section.id] ? 12 : 0 }}
        >
          <span style={{ display: 'grid', gap: 4, textAlign: 'left' }}>
            <span style={{ fontWeight: 700 }}>{section.label}</span>
            {section.description ? <span className="text-xs text-muted">{section.description}</span> : null}
          </span>
          <span style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            {issueCount > 0 ? <Badge label={`${issueCount} issue${issueCount === 1 ? '' : 's'}`} variant="warning" /> : null}
            <span aria-hidden="true">{openSections[section.id] ? '▾' : '▸'}</span>
          </span>
        </button>
        {openSections[section.id] ? content : null}
      </section>
    );
  };

  return (
    <div className="editor-body" style={{ display: 'grid', gap: 16 }}>
      <div style={{ ...sectionCardStyle, padding: '14px 16px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
          <div>
            <h3 style={{ margin: 0, fontSize: '1rem' }}>Blueprint guided editor</h3>
            <p className="text-xs text-muted" style={{ margin: '4px 0 0' }}>
              Edit the full Blueprint here, then run the readiness check and lock with confidence.
            </p>
          </div>
          {onRequestAdvancedMode ? <button type="button" className="btn btn-ghost btn-sm" onClick={onRequestAdvancedMode}>{sourceModeLabel}</button> : null}
        </div>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginTop: 12 }}>
          {sections.filter((section) => !section.secondary).map((section) => (
            <button
              key={section.id}
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => {
                setOpenSections((current) => ({ ...current, [section.id]: true }));
                document.getElementById(sectionId(section.id))?.scrollIntoView({ behavior: 'smooth', block: 'start' });
              }}
            >
              {section.label}
            </button>
          ))}
        </div>
      </div>

      <div style={{ ...sectionCardStyle, padding: '14px 16px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
          <div>
            <h3 style={{ margin: 0, fontSize: '1rem' }}>Readiness</h3>
            <p className="text-xs text-muted" style={{ margin: '4px 0 0' }}>
              Every issue below links to the actual Blueprint control that needs attention.
            </p>
          </div>
          {validationErrors.length === 0 ? <Badge label="Ready for check" variant="success" /> : <Badge label={`${validationErrors.length} readiness issue${validationErrors.length === 1 ? '' : 's'}`} variant="warning" />}
        </div>
        {validationErrors.length === 0 ? <p className="text-xs text-muted" style={{ marginTop: 12 }}>No readiness issues are currently loaded.</p> : (
          <div style={{ display: 'grid', gap: 8, marginTop: 12 }}>
            {validationErrors.map((error) => {
              const advancedOnly = advancedOnlyFields.some((path) => error.field === path || error.field.startsWith(`${path}.`));
              const section = sections.find((candidate) => candidate.field_paths.some((path) => error.field === path || error.field.startsWith(`${path}.`)));
              return (
                <button
                  key={`${error.field}-${error.type}-${error.message}`}
                  type="button"
                  className="btn btn-ghost"
                  onClick={() => focusIssue(error.field)}
                  style={{ justifyContent: 'space-between', alignItems: 'start', border: '1px solid var(--color-border, #d1d5db)', borderRadius: 12, padding: 12 }}
                >
                  <span style={{ display: 'grid', gap: 4, textAlign: 'left' }}>
                    <span style={{ fontWeight: 600 }}>{advancedOnly ? sourceModeLabel : labels[error.field] ?? titleCaseFallback(error.field)}</span>
                    <span className="text-xs text-muted">{error.message}</span>
                  </span>
                  <span className="text-xs text-muted">{advancedOnly ? 'Source' : section?.label ?? 'Jump'}</span>
                </button>
              );
            })}
          </div>
        )}
      </div>

      {renderSection(sections.find((section) => section.id === 'premise-positioning') ?? DEFAULT_SECTIONS[0], (
        <div style={{ display: 'grid', gap: 16 }}>
          {renderTextField('metadata.summary', 'metadata.summary', true)}
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            {renderTextField('commercial_positioning.genre', 'commercial_positioning.genre')}
            {renderTextField('commercial_positioning.subgenre', 'commercial_positioning.subgenre')}
            {renderTextField('commercial_positioning.audience_segment', 'commercial_positioning.audience_segment')}
            {renderTextField('commercial_positioning.series_strategy', 'commercial_positioning.series_strategy')}
          </div>
          {renderTextField('commercial_positioning.promise_statement', 'commercial_positioning.promise_statement', true)}
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            <StringListEditor path="commercial_positioning.trope_bundle.must" items={ensureArray(tropeBundle.must) as string[]} readonly={readonly} label={labels['commercial_positioning.trope_bundle.must']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('commercial_positioning.trope_bundle.must', value)} errors={validationErrors} />
            <StringListEditor path="commercial_positioning.trope_bundle.prefer" items={ensureArray(tropeBundle.prefer) as string[]} readonly={readonly} label={labels['commercial_positioning.trope_bundle.prefer']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('commercial_positioning.trope_bundle.prefer', value)} errors={validationErrors} />
            <StringListEditor path="commercial_positioning.trope_bundle.avoid" items={ensureArray(tropeBundle.avoid) as string[]} readonly={readonly} label={labels['commercial_positioning.trope_bundle.avoid']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('commercial_positioning.trope_bundle.avoid', value)} errors={validationErrors} />
          </div>
          <StringListEditor path="commercial_positioning.comps_shape" items={ensureArray(commercialPositioning.comps_shape) as string[]} readonly={readonly} label={labels['commercial_positioning.comps_shape']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('commercial_positioning.comps_shape', value)} errors={validationErrors} />
        </div>
      ))}

      {renderSection(sections.find((section) => section.id === 'story-structure') ?? DEFAULT_SECTIONS[1], (
        <div style={{ display: 'grid', gap: 16 }}>
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            {renderTextField('story_architecture.beat_model', 'story_architecture.beat_model')}
            {renderSelectField('story_architecture.framework_id', 'story_architecture.framework_id', storyFrameworkOptions, true)}
            {renderNumberField('story_architecture.twist_budget', 'story_architecture.twist_budget')}
          </div>
          {renderTextField('story_architecture.framework_notes', 'story_architecture.framework_notes', true)}
          <StringListEditor path="story_architecture.act_summaries" items={ensureArray(storyArchitecture.act_summaries) as string[]} readonly={readonly} label={labels['story_architecture.act_summaries']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('story_architecture.act_summaries', value)} errors={validationErrors} />
          {renderTextField('story_architecture.midpoint_turn', 'story_architecture.midpoint_turn', true)}
          {renderTextField('story_architecture.climax_design', 'story_architecture.climax_design', true)}
          {renderTextField('story_architecture.theme_statement', 'story_architecture.theme_statement', true)}
        </div>
      ))}

      {renderSection(sections.find((section) => section.id === 'cast') ?? DEFAULT_SECTIONS[2], (
        <div style={{ display: 'grid', gap: 16 }}>
          <div style={{ display: 'grid', gap: 12 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h4 style={{ margin: 0 }}>Characters</h4>
              {!readonly ? <button type="button" className="btn btn-secondary btn-sm" onClick={() => addListItem('characters', { character_id: '', name: '', role: '', wants: '', needs: '', wound: '', arc: '' })}>Add character</button> : null}
            </div>
            {characters.length === 0 ? <p className="text-xs text-muted">No cast entries yet.</p> : null}
            {characters.map((character, index) => (
              <div key={`character-${index}`} style={{ border: '1px solid var(--color-border, #d1d5db)', borderRadius: 12, padding: 12, display: 'grid', gap: 12 }} data-blueprint-path={`characters.${index}`} id={pathId(`characters.${index}`)}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <strong>{String(character.name ?? `[Unnamed character ${index + 1}]`)}</strong>
                  {!readonly ? <button type="button" className="btn btn-ghost btn-sm" onClick={() => removeListItem('characters', index)}>Remove</button> : null}
                </div>
                <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
                  {['character_id', 'name', 'role', 'wants', 'needs', 'wound', 'arc'].map((key) => (
                    <div key={`characters.${index}.${key}`} data-blueprint-path={`characters.${index}.${key}`}>
                      <label className="form-label">{key === 'character_id' ? 'Character Reference' : titleCaseFallback(key)}</label>
                      <input className="input" value={String(character[key] ?? '')} onChange={(event) => updateListItem('characters', index, key, event.target.value)} disabled={readonly} />
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
          <div style={{ display: 'grid', gap: 12 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h4 style={{ margin: 0 }}>Relationships</h4>
              {!readonly ? <button type="button" className="btn btn-secondary btn-sm" onClick={() => addListItem('relationships', { relationship_id: '', character_ids: [], label: '', dynamic: '', public_face: '', hidden_tension: '', constraints: [] })}>Add relationship</button> : null}
            </div>
            {relationships.length === 0 ? <p className="text-xs text-muted">No relationship entries yet.</p> : null}
            {relationships.map((relationship, index) => (
              <div key={`relationship-${index}`} style={{ border: '1px solid var(--color-border, #d1d5db)', borderRadius: 12, padding: 12, display: 'grid', gap: 12 }} data-blueprint-path={`relationships.${index}`} id={pathId(`relationships.${index}`)}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <strong>{String(relationship.label ?? `[Unnamed relationship ${index + 1}]`)}</strong>
                  {!readonly ? <button type="button" className="btn btn-ghost btn-sm" onClick={() => removeListItem('relationships', index)}>Remove</button> : null}
                </div>
                <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
                  {['relationship_id', 'label', 'dynamic', 'public_face', 'hidden_tension'].map((key) => (
                    <div key={`relationships.${index}.${key}`} data-blueprint-path={`relationships.${index}.${key}`}>
                      <label className="form-label">{key === 'relationship_id' ? 'Relationship Reference' : titleCaseFallback(key)}</label>
                      <input className="input" value={String(relationship[key] ?? '')} onChange={(event) => updateListItem('relationships', index, key, event.target.value)} disabled={readonly} />
                    </div>
                  ))}
                </div>
                <StringListEditor path={`relationships.${index}.character_ids`} items={ensureArray(relationship.character_ids) as string[]} readonly={readonly} label="Characters" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => updateListItem('relationships', index, 'character_ids', value)} errors={validationErrors} />
                <StringListEditor path={`relationships.${index}.constraints`} items={ensureArray(relationship.constraints) as string[]} readonly={readonly} label="Constraints" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => updateListItem('relationships', index, 'constraints', value)} errors={validationErrors} />
              </div>
            ))}
          </div>
        </div>
      ))}

      {renderSection(sections.find((section) => section.id === 'world-continuity') ?? DEFAULT_SECTIONS[3], (
        <div style={{ display: 'grid', gap: 16 }}>
          {renderTextField('setting_plan.setting_overview', 'setting_plan.setting_overview', true)}
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            <StringListEditor path="setting_plan.rules" items={ensureArray(settingPlan.rules) as string[]} readonly={readonly} label="Setting Rules" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('setting_plan.rules', value)} errors={validationErrors} />
            <StringListEditor path="setting_plan.locations" items={ensureArray(settingPlan.locations) as string[]} readonly={readonly} label="Key Locations" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('setting_plan.locations', value)} errors={validationErrors} />
          </div>
          <div style={{ display: 'grid', gap: 12 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h4 style={{ margin: 0 }}>World Rules</h4>
              {!readonly ? <button type="button" className="btn btn-secondary btn-sm" onClick={() => addListItem('world_rules', { rule_id: '', domain: '', rule: '', cost: '', exception: '', enforcement_notes: '' })}>Add rule</button> : null}
            </div>
            {worldRules.length === 0 ? <p className="text-xs text-muted">No world rules added yet.</p> : null}
            {worldRules.map((rule, index) => (
              <div key={`world-rule-${index}`} style={{ border: '1px solid var(--color-border, #d1d5db)', borderRadius: 12, padding: 12, display: 'grid', gap: 12 }} data-blueprint-path={`world_rules.${index}`} id={pathId(`world_rules.${index}`)}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <strong>{String(rule.rule || rule.domain || `[Unnamed rule ${index + 1}]`)}</strong>
                  {!readonly ? <button type="button" className="btn btn-ghost btn-sm" onClick={() => removeListItem('world_rules', index)}>Remove</button> : null}
                </div>
                <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
                  {['rule_id', 'domain', 'rule', 'cost', 'exception', 'enforcement_notes'].map((key) => (
                    <div key={`world_rules.${index}.${key}`} data-blueprint-path={`world_rules.${index}.${key}`}>
                      <label className="form-label">{key === 'rule_id' ? 'Rule Reference' : titleCaseFallback(key)}</label>
                      {key === 'rule' || key === 'cost' || key === 'exception' || key === 'enforcement_notes' ? (
                        <textarea className="textarea" rows={3} value={String(rule[key] ?? '')} onChange={(event) => updateListItem('world_rules', index, key, event.target.value)} disabled={readonly} />
                      ) : (
                        <input className="input" value={String(rule[key] ?? '')} onChange={(event) => updateListItem('world_rules', index, key, event.target.value)} disabled={readonly} />
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            <StringListEditor path="continuity_plan.canonical_facts" items={ensureArray(continuityPlan.canonical_facts) as string[]} readonly={readonly} label="Story Facts" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('continuity_plan.canonical_facts', value)} errors={validationErrors} />
            <StringListEditor path="continuity_plan.setup_payoff_pairs" items={ensureArray(continuityPlan.setup_payoff_pairs) as string[]} readonly={readonly} label="Setups & Payoffs" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('continuity_plan.setup_payoff_pairs', value)} errors={validationErrors} />
            <StringListEditor path="continuity_plan.unresolved_threads" items={ensureArray(continuityPlan.unresolved_threads) as string[]} readonly={readonly} label="Open Threads" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('continuity_plan.unresolved_threads', value)} errors={validationErrors} />
          </div>
        </div>
      ))}

      {renderSection(sections.find((section) => section.id === 'chapter-outline') ?? DEFAULT_SECTIONS[4], (
        <div style={{ display: 'grid', gap: 16 }}>
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            {renderNumberField('chapter_plan.chapter_count', 'chapter_plan.chapter_count')}
            {renderNumberField('chapter_plan.target_word_count', 'chapter_plan.target_word_count')}
            {renderTextField('chapter_plan.pov_plan', 'chapter_plan.pov_plan')}
            {renderTextField('chapter_plan.cliffhanger_cadence', 'chapter_plan.cliffhanger_cadence')}
          </div>
          <StringListEditor path="chapter_plan.chapter_targets" items={ensureArray(chapterPlan.chapter_targets) as string[]} readonly={readonly} label={labels['chapter_plan.chapter_targets']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('chapter_plan.chapter_targets', value)} errors={validationErrors} />
        </div>
      ))}

      {renderSection(sections.find((section) => section.id === 'story-controls') ?? DEFAULT_SECTIONS[5], (
        <div style={{ display: 'grid', gap: 16 }}>
          <div style={{ ...sectionCardStyle, padding: 12, background: 'var(--color-surface-subtle, #f9fafb)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
              <div>
                <strong>Style direction</strong>
                <p className="text-xs text-muted" style={{ margin: '4px 0 0' }}>
                  {optionLabel(styleDirectionOptions, String(styleControls.palette_id ?? '')) ?? 'Choose the story-wide style direction.'}
                </p>
              </div>
              {styleControls.palette_id ? <Badge label={optionLabel(styleDirectionOptions, String(styleControls.palette_id)) ?? String(styleControls.palette_id)} variant="info" /> : null}
            </div>
            {optionSummary(styleDirectionOptions, String(styleControls.palette_id ?? '')) ? <p className="text-xs text-muted" style={{ margin: '8px 0 0' }}>{optionSummary(styleDirectionOptions, String(styleControls.palette_id ?? ''))}</p> : null}
          </div>
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            {renderSelectField('style_controls.palette_id', 'style_controls.palette_id', styleDirectionOptions)}
            {renderSelectField('story_architecture.framework_id', 'story_architecture.framework_id', storyFrameworkOptions, true)}
            {renderSelectField('runtime_controls.genre_bundle_id', 'runtime_controls.genre_bundle_id', genreOptions, true)}
            {renderSelectField('runtime_controls.style_preset_id', 'runtime_controls.style_preset_id', stylePresetOptions, true)}
          </div>
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            {renderRangeField('style_controls.tone')}
            {renderRangeField('style_controls.diction')}
            {renderRangeField('style_controls.rhythm')}
            {renderRangeField('style_controls.narration_distance')}
            {renderRangeField('style_controls.content_intensity')}
          </div>
          <StringListEditor path="style_controls.banned_moves" items={ensureArray(styleControls.banned_moves) as string[]} readonly={readonly} label={labels['style_controls.banned_moves']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('style_controls.banned_moves', value)} errors={validationErrors} />
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            {renderSelectField('runtime_controls.selected_packs.voice_pack_id', 'runtime_controls.selected_packs.voice_pack_id', voicePackOptions, true)}
            {renderSelectField('runtime_controls.selected_packs.diction_pack_id', 'runtime_controls.selected_packs.diction_pack_id', dictionPackOptions, true)}
            {renderSelectField('runtime_controls.selected_packs.scene_lexicon_pack_id', 'runtime_controls.selected_packs.scene_lexicon_pack_id', sceneLexiconOptions, true)}
            {renderSelectField('runtime_controls.selected_packs.phrase_pattern_pack_id', 'runtime_controls.selected_packs.phrase_pattern_pack_id', phrasePatternOptions, true)}
            {renderSelectField('runtime_controls.selected_packs.editorial_rule_pack_id', 'runtime_controls.selected_packs.editorial_rule_pack_id', editorialRuleOptions, true)}
            {renderSelectField('runtime_controls.selected_packs.narrative_graph_id', 'runtime_controls.selected_packs.narrative_graph_id', narrativeGraphOptions, true)}
          </div>
          <StringListEditor path="runtime_controls.control_notes" items={ensureArray(runtimeControls.control_notes) as string[]} readonly={readonly} label={labels['runtime_controls.control_notes']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('runtime_controls.control_notes', value)} errors={validationErrors} />
          <StringListEditor path="qa_expectations" items={qaExpectations} readonly={readonly} label={labels.qa_expectations} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('qa_expectations', value)} errors={validationErrors} />
        </div>
      ))}

      {renderSection(sections.find((section) => section.id === 'revision-export') ?? DEFAULT_SECTIONS[6], (
        <div style={{ display: 'grid', gap: 16 }}>
          <div style={{ display: 'grid', gap: 12 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h4 style={{ margin: 0 }}>Revision priorities</h4>
              {!readonly ? <button type="button" className="btn btn-secondary btn-sm" onClick={() => addListItem('revision_posture.priorities', { priority: '', goal: '', guardrail: '' })}>Add priority</button> : null}
            </div>
            {ensureArray(revisionPosture.priorities).map((priority, index) => (
              <div key={`priority-${index}`} style={{ border: '1px solid var(--color-border, #d1d5db)', borderRadius: 12, padding: 12, display: 'grid', gap: 12 }} data-blueprint-path={`revision_posture.priorities.${index}`} id={pathId(`revision_posture.priorities.${index}`)}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <strong>{String((priority as Record<string, unknown>).priority ?? `Priority ${index + 1}`)}</strong>
                  {!readonly ? <button type="button" className="btn btn-ghost btn-sm" onClick={() => removeListItem('revision_posture.priorities', index)}>Remove</button> : null}
                </div>
                {['priority', 'goal', 'guardrail'].map((key) => (
                  <div key={`revision_posture.priorities.${index}.${key}`} data-blueprint-path={`revision_posture.priorities.${index}.${key}`}>
                    <label className="form-label">{titleCaseFallback(key)}</label>
                    <textarea className="textarea" rows={3} value={String((priority as Record<string, unknown>)[key] ?? '')} onChange={(event) => updateListItem('revision_posture.priorities', index, key, event.target.value)} disabled={readonly} />
                  </div>
                ))}
              </div>
            ))}
          </div>
          <StringListEditor path="revision_posture.non_regression_constraints" items={ensureArray(revisionPosture.non_regression_constraints) as string[]} readonly={readonly} label="Non-Regression Constraints" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('revision_posture.non_regression_constraints', value)} errors={validationErrors} />
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))' }}>
            <div style={{ border: '1px solid var(--color-border, #d1d5db)', borderRadius: 12, padding: 12, display: 'grid', gap: 12 }}>
              <h4 style={{ margin: 0 }}>Working bundle</h4>
              {renderTextField('working_bundle.scope', 'export_posture.working_bundle.scope')}
              <StringListEditor path="export_posture.working_bundle.required_artifacts" items={ensureArray(workingBundle.required_artifacts) as string[]} readonly={readonly} label="Required documents" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('export_posture.working_bundle.required_artifacts', value)} errors={validationErrors} />
               <StringListEditor path="export_posture.working_bundle.audit_notes" items={ensureArray(workingBundle.audit_notes) as string[]} readonly={readonly} label="Review notes" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('export_posture.working_bundle.audit_notes', value)} errors={validationErrors} />
            </div>
            <div style={{ border: '1px solid var(--color-border, #d1d5db)', borderRadius: 12, padding: 12, display: 'grid', gap: 12 }}>
              <h4 style={{ margin: 0 }}>Release bundle</h4>
              {renderTextField('release_bundle.scope', 'export_posture.release_bundle.scope')}
              <StringListEditor path="export_posture.release_bundle.required_artifacts" items={ensureArray(releaseBundle.required_artifacts) as string[]} readonly={readonly} label="Required documents" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('export_posture.release_bundle.required_artifacts', value)} errors={validationErrors} />
               <StringListEditor path="export_posture.release_bundle.audit_notes" items={ensureArray(releaseBundle.audit_notes) as string[]} readonly={readonly} label="Review notes" draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('export_posture.release_bundle.audit_notes', value)} errors={validationErrors} />
            </div>
          </div>
        </div>
      ))}

      {renderSection(sections.find((section) => section.id === 'blueprint-details') ?? DEFAULT_SECTIONS[7], (
        <div style={{ display: 'grid', gap: 16 }}>
          <div style={{ display: 'grid', gap: 12, gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
            {renderTextField('metadata.status', 'metadata.status')}
            {renderTextField('metadata.version', 'metadata.version')}
            <div data-blueprint-path="lock_status" id={pathId('lock_status')} style={{ display: 'grid', gap: 6 }}>
              <label className="form-label">Lock status</label>
              <div className="text-sm text-muted">{String(getValue(data, 'lock_status') ?? '[Lock status unavailable]')}</div>
            </div>
          </div>
          <StringListEditor path="metadata.tags" items={ensureArray(metadata.tags) as string[]} readonly={readonly} label={labels['metadata.tags']} draftValues={draftValues} setDraftValues={setDraftValues} onUpdate={(value) => update('metadata.tags', value)} errors={validationErrors} />
          <div style={{ border: '1px solid var(--color-border, #d1d5db)', borderRadius: 12, padding: 12 }} data-blueprint-path="child_document_summaries" id={pathId('child_document_summaries')}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
              <strong>Linked blueprint documents</strong>
              {childDocumentSummaries.length > 0 ? <Badge label={`${childDocumentSummaries.length} linked`} variant="neutral" /> : null}
            </div>
            {childDocumentSummaries.length === 0 ? <p className="text-xs text-muted" style={{ marginTop: 8 }}>No linked blueprint documents are recorded in this version.</p> : (
              <div style={{ display: 'grid', gap: 8, marginTop: 8 }}>
                {childDocumentSummaries.map((summary, index) => (
                  <div key={`child-summary-${index}`} style={{ borderTop: index === 0 ? 'none' : '1px solid var(--color-border-subtle, #e5e7eb)', paddingTop: index === 0 ? 0 : 8 }}>
                    <div style={{ fontWeight: 600 }}>{String(summary.document_type ?? 'Document')}</div>
                    <div className="text-xs text-muted">{String(summary.summary ?? summary.document_id ?? 'No summary available.')}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
          {advancedOnlyFields.length > 0 && onRequestAdvancedMode ? (
            <div style={{ border: '1px dashed var(--color-border, #d1d5db)', borderRadius: 12, padding: 12 }}>
              <strong>Advanced source only</strong>
              <p className="text-xs text-muted" style={{ margin: '6px 0 10px' }}>
                Governance wrappers and technical reconciliation metadata stay out of the primary Blueprint editor.
              </p>
              <button type="button" className="btn btn-ghost btn-sm" onClick={onRequestAdvancedMode}>Open {sourceModeLabel}</button>
            </div>
          ) : null}
        </div>
      ))}
    </div>
  );
}
