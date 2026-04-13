/**
 * Canonical Book Design field registry and helpers.
 *
 * These fields back the structured Blueprint spec-field layer across the
 * canonical Blueprint Sections. They are stored on the core spec artifact
 * (novel_spec) and edited through the full-screen Blueprint section modal.
 *
 * Extracted from BlueprintPage.tsx so both the modal and the page summary
 * view can import from a shared, stable registry.
 */

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export interface BookDesignFieldDef {
  readonly key: string;
  readonly label: string;
  readonly inputType: 'text' | 'textarea' | 'number';
  readonly group: string;
  readonly aliases?: readonly string[];
}

export interface ArtifactFieldLocation {
  containerKey: (typeof SPEC_PAYLOAD_CONTAINERS)[number] | null;
  key: string;
}

export interface ArtifactFieldMatch extends ArtifactFieldLocation {
  value: string;
}

// ---------------------------------------------------------------------------
// Registry
// ---------------------------------------------------------------------------

/**
 * Canonical Blueprint spec-field registry.
 * This is the authoritative list of spec-backed structured fields shown
 * in the Blueprint section editors.
 */
export const BOOK_DESIGN_FIELDS: readonly BookDesignFieldDef[] = [
  { key: 'title', label: 'Title', inputType: 'text', group: 'Premise & Positioning' },
  { key: 'genre', label: 'Genre', inputType: 'text', group: 'Premise & Positioning' },
  { key: 'subgenre', label: 'Subgenre', inputType: 'text', group: 'Premise & Positioning' },
  {
    key: 'audience',
    label: 'Audience',
    inputType: 'text',
    group: 'Premise & Positioning',
    aliases: ['target_audience'],
  },
  { key: 'premise', label: 'Premise', inputType: 'textarea', group: 'Premise & Positioning' },
  { key: 'logline', label: 'Logline', inputType: 'textarea', group: 'Premise & Positioning' },
  { key: 'hook', label: 'Hook', inputType: 'textarea', group: 'Premise & Positioning' },
  {
    key: 'thematic_promise',
    label: 'Thematic Promise',
    inputType: 'textarea',
    group: 'Premise & Positioning',
  },
  { key: 'concept', label: 'Concept', inputType: 'textarea', group: 'Premise & Positioning' },
  { key: 'synopsis', label: 'Synopsis', inputType: 'textarea', group: 'Premise & Positioning' },
  {
    key: 'structure_model',
    label: 'Structure Model / Framework',
    inputType: 'text',
    group: 'Story Structure',
    aliases: ['framework'],
  },
  {
    key: 'central_conflict',
    label: 'Central Conflict',
    inputType: 'textarea',
    group: 'Story Structure',
    aliases: ['conflict'],
  },
  {
    key: 'themes',
    label: 'Themes',
    inputType: 'text',
    group: 'Story Structure',
    aliases: ['theme'],
  },
  {
    key: 'protagonist',
    label: 'Protagonist',
    inputType: 'text',
    group: 'Cast',
    aliases: ['main_character'],
  },
  {
    key: 'setting',
    label: 'Setting',
    inputType: 'text',
    group: 'World & Continuity',
    aliases: ['primary_setting'],
  },
  {
    key: 'target_word_count',
    label: 'Target Word Count',
    inputType: 'number',
    group: 'Chapter Spine',
    aliases: ['word_count', 'word_count_target'],
  },
  {
    key: 'target_chapters',
    label: 'Target Chapter Count',
    inputType: 'number',
    group: 'Chapter Spine',
    aliases: ['chapter_count', 'target_chapter_count', 'num_chapters'],
  },
  { key: 'tone', label: 'Tone', inputType: 'text', group: 'Style & Editorial Intent' },
  {
    key: 'point_of_view',
    label: 'POV Posture',
    inputType: 'text',
    group: 'Style & Editorial Intent',
    aliases: ['pov'],
  },
  {
    key: 'narrative_style',
    label: 'Narrative / Voice Posture',
    inputType: 'text',
    group: 'Style & Editorial Intent',
    aliases: ['voice'],
  },
  {
    key: 'pacing_feel',
    label: 'Pacing Feel',
    inputType: 'text',
    group: 'Style & Editorial Intent',
  },
  {
    key: 'reader_experience_goal',
    label: 'Reader Experience Goal',
    inputType: 'textarea',
    group: 'Style & Editorial Intent',
  },
  {
    key: 'stylistic_non_negotiables',
    label: 'Stylistic Non-Negotiables',
    inputType: 'textarea',
    group: 'Style & Editorial Intent',
  },
] as const;

const DESIGN_GROUPS: ReadonlyArray<{ label: string }> = [
  { label: 'Premise & Positioning' },
  { label: 'Story Structure' },
  { label: 'Cast' },
  { label: 'World & Continuity' },
  { label: 'Chapter Spine' },
  { label: 'Style & Editorial Intent' },
] as const;

export const SPEC_PAYLOAD_CONTAINERS = ['novel_spec', 'spec', 'blueprint', 'design'] as const;

export const BOOK_DESIGN_FIELD_MAP = new Map(BOOK_DESIGN_FIELDS.map((f) => [f.key, f] as const));

export const NUMERIC_DESIGN_FIELDS = new Set(
  BOOK_DESIGN_FIELDS.filter((f) => f.inputType === 'number').map((f) => f.key),
);

/** Edit groups built once from the canonical registry. */
export const BOOK_DESIGN_EDIT_GROUPS: ReadonlyArray<{
  readonly label: string;
  readonly fields: readonly BookDesignFieldDef[];
}> = (() => {
  const groupMap = new Map<string, BookDesignFieldDef[]>();
  for (const fieldDef of BOOK_DESIGN_FIELDS) {
    if (!groupMap.has(fieldDef.group)) groupMap.set(fieldDef.group, []);
    groupMap.get(fieldDef.group)!.push(fieldDef);
  }
  return DESIGN_GROUPS
    .map((g) => {
      const fields = groupMap.get(g.label);
      return fields && fields.length > 0 ? { label: g.label, fields } : null;
    })
    .filter((g): g is { label: string; fields: BookDesignFieldDef[] } => g != null);
})();

const BOOK_DESIGN_FIELD_LOCATIONS = new Map(
  BOOK_DESIGN_FIELDS.map((field) => {
    const aliases = field.aliases ?? [];
    const locations: ArtifactFieldLocation[] = [
      { containerKey: null, key: field.key },
      ...SPEC_PAYLOAD_CONTAINERS.map((containerKey) => ({ containerKey, key: field.key })),
      ...aliases.map((key) => ({ containerKey: null, key })),
      ...SPEC_PAYLOAD_CONTAINERS.flatMap((containerKey) => aliases.map((key) => ({ containerKey, key }))),
    ];
    return [field.key, locations] as const;
  }),
);

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function isRecord(value: unknown): value is Record<string, unknown> {
  return !!value && typeof value === 'object' && !Array.isArray(value);
}

export function formatFieldValue(value: unknown): string | null {
  if (value == null || value === '') return null;
  if (typeof value === 'string') return value;
  if (typeof value === 'number') return value.toLocaleString();
  if (typeof value === 'boolean') return value ? 'Yes' : 'No';
  if (Array.isArray(value)) {
    if (value.length === 0) return null;
    return value.map((v) => (typeof v === 'string' ? v : JSON.stringify(v))).join(', ');
  }
  if (typeof value === 'object') return null;
  return String(value);
}

export function getFieldLocations(fieldDef: BookDesignFieldDef): ArtifactFieldLocation[] {
  return BOOK_DESIGN_FIELD_LOCATIONS.get(fieldDef.key)!;
}

function getLocationRecord(
  artifact: Record<string, unknown>,
  location: ArtifactFieldLocation,
): Record<string, unknown> | null {
  if (!location.containerKey) return artifact;
  const nested = artifact[location.containerKey];
  return isRecord(nested) ? nested : null;
}

export function findFieldMatch(
  artifact: Record<string, unknown>,
  fieldDef: BookDesignFieldDef,
): ArtifactFieldMatch | null {
  for (const location of getFieldLocations(fieldDef)) {
    const record = getLocationRecord(artifact, location);
    if (!record) continue;
    const value = formatFieldValue(record[location.key]);
    if (!value) continue;
    return { ...location, value };
  }
  return null;
}

export function cloneArtifactForSave(artifact: Record<string, unknown>): Record<string, unknown> {
  const payload = { ...artifact };
  for (const containerKey of SPEC_PAYLOAD_CONTAINERS) {
    if (isRecord(payload[containerKey])) {
      payload[containerKey] = { ...(payload[containerKey] as Record<string, unknown>) };
    }
  }
  return payload;
}

export function setFieldAtLocation(
  artifact: Record<string, unknown>,
  location: ArtifactFieldLocation,
  value: unknown,
) {
  const record = getLocationRecord(artifact, location);
  if (!record) return;
  record[location.key] = value;
}

export function deleteFieldAtLocation(
  artifact: Record<string, unknown>,
  location: ArtifactFieldLocation,
) {
  const record = getLocationRecord(artifact, location);
  if (!record) return;
  delete record[location.key];
}

export function locationsMatch(a: ArtifactFieldLocation, b: ArtifactFieldLocation): boolean {
  return a.containerKey === b.containerKey && a.key === b.key;
}

/**
 * Reads a single field value from a spec artifact payload.
 * Checks the top level first, then each nested spec container.
 */
export function getFieldFromArtifact(artifact: Record<string, unknown>, key: string): string {
  const fieldDef = BOOK_DESIGN_FIELD_MAP.get(key);
  if (!fieldDef) {
    const top = formatFieldValue(artifact[key]);
    if (top) return top;
    for (const containerKey of SPEC_PAYLOAD_CONTAINERS) {
      const nested = artifact[containerKey];
      if (isRecord(nested)) {
        const nestedVal = formatFieldValue((nested as Record<string, unknown>)[key]);
        if (nestedVal) return nestedVal;
      }
    }
    return '';
  }
  return findFieldMatch(artifact, fieldDef)?.value ?? '';
}
