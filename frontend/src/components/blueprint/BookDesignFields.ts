/**
 * Canonical Book Design field registry and helpers.
 *
 * These fields back the "Premise & Positioning" Blueprint section — they are
 * stored on the core spec artifact (novel_spec) and edited through the
 * full-screen Blueprint section modal.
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

interface ArtifactFieldLocation {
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
 * Canonical Book Design field registry.
 * This is the authoritative list of fields shown in the Premise & Positioning
 * Blueprint Section editor.
 */
export const BOOK_DESIGN_FIELDS: readonly BookDesignFieldDef[] = [
  // Identity
  { key: 'title',             label: 'Title',             inputType: 'text',     group: 'Identity' },
  { key: 'genre',             label: 'Genre',             inputType: 'text',     group: 'Identity' },
  { key: 'subgenre',          label: 'Subgenre',          inputType: 'text',     group: 'Identity' },
  { key: 'audience',          label: 'Audience',          inputType: 'text',     group: 'Identity',      aliases: ['target_audience'] },
  // Concept
  { key: 'premise',           label: 'Premise',           inputType: 'textarea', group: 'Concept' },
  { key: 'logline',           label: 'Logline',           inputType: 'textarea', group: 'Concept' },
  { key: 'concept',           label: 'Concept',           inputType: 'textarea', group: 'Concept' },
  { key: 'synopsis',          label: 'Synopsis',          inputType: 'textarea', group: 'Concept' },
  // Structure
  { key: 'structure_model',   label: 'Structure Model',   inputType: 'text',     group: 'Structure' },
  { key: 'target_word_count', label: 'Target Word Count', inputType: 'number',   group: 'Structure',     aliases: ['word_count', 'word_count_target'] },
  { key: 'target_chapters',   label: 'Target Chapters',   inputType: 'number',   group: 'Structure',     aliases: ['chapter_count', 'target_chapter_count', 'num_chapters'] },
  // Style & Voice
  { key: 'tone',              label: 'Tone',              inputType: 'text',     group: 'Style & Voice' },
  { key: 'point_of_view',     label: 'Point of View',     inputType: 'text',     group: 'Style & Voice', aliases: ['pov'] },
  { key: 'narrative_style',   label: 'Narrative Style',   inputType: 'text',     group: 'Style & Voice' },
  // Core Elements
  { key: 'protagonist',       label: 'Protagonist',       inputType: 'text',     group: 'Core Elements' },
  { key: 'setting',           label: 'Setting',           inputType: 'text',     group: 'Core Elements' },
  { key: 'central_conflict',  label: 'Central Conflict',  inputType: 'textarea', group: 'Core Elements', aliases: ['conflict'] },
  { key: 'themes',            label: 'Themes',            inputType: 'text',     group: 'Core Elements', aliases: ['theme'] },
] as const;

const DESIGN_GROUPS: ReadonlyArray<{ label: string }> = [
  { label: 'Identity' },
  { label: 'Concept' },
  { label: 'Structure' },
  { label: 'Style & Voice' },
  { label: 'Core Elements' },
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
