type LegacySectionState = 'in_progress' | 'complete';

export interface LegacyBlueprintSectionFallback {
  preview: string;
  state: LegacySectionState;
  /** Always true — marks this as a legacy-derived provisional preview, not loaded child-document truth. */
  isLegacy: true;
}

function asRecord(value: unknown): Record<string, unknown> | null {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
    ? value as Record<string, unknown>
    : null;
}

function asArray<T = unknown>(value: unknown): T[] {
  return Array.isArray(value) ? value as T[] : [];
}

function asString(value: unknown): string {
  return typeof value === 'string' ? value.trim() : '';
}

function sectionLines(lines: Array<string | null | undefined>): string {
  return lines.filter((line): line is string => Boolean(line && line.trim().length > 0)).join('\n');
}

function metadataSummary(artifact: Record<string, unknown> | undefined): string {
  return asString(asRecord(artifact?.metadata)?.summary);
}

function blueprintSummary(
  specDetail: Record<string, unknown> | undefined,
): LegacyBlueprintSectionFallback | null {
  const governance = asRecord(specDetail?.governance);
  const notes = asArray<string>(governance?.notes).filter((note) => asString(note).length > 0);
  const preview = sectionLines([
    metadataSummary(specDetail),
    notes[0] ?? null,
  ]);
  return preview
    ? { preview, state: 'in_progress', isLegacy: true }
    : null;
}

function storyStructureSummary(
  structureModel: Record<string, unknown> | undefined,
): LegacyBlueprintSectionFallback | null {
  const beatScaffold = asArray<Record<string, unknown>>(structureModel?.beat_scaffold);
  const preview = sectionLines([
    metadataSummary(structureModel),
    asString(structureModel?.framework_notes),
    ...beatScaffold.slice(0, 3).map((beat) => {
      const label = asString(beat.label);
      const chapterTitle = asString(beat.chapter_title);
      return label && chapterTitle ? `${label}: ${chapterTitle}` : label || chapterTitle;
    }),
  ]);
  if (!preview) return null;
  return {
    preview,
    state: beatScaffold.length >= 3 && asString(structureModel?.framework_notes) ? 'complete' : 'in_progress',
    isLegacy: true,
  };
}

function castSummary(
  characterMap: Record<string, unknown> | undefined,
  relationshipMap: Record<string, unknown> | undefined,
): LegacyBlueprintSectionFallback | null {
  const characters = asArray<Record<string, unknown>>(characterMap?.entries);
  const relationships = asArray<Record<string, unknown>>(relationshipMap?.entries);
  const preview = sectionLines([
    metadataSummary(characterMap),
    ...characters.slice(0, 3).map((entry) => {
      const name = asString(entry.name);
      const role = asString(entry.role);
      return name && role ? `${name}: ${role}` : name || role;
    }),
    relationships[0]
      ? [asString(relationships[0].label), asString(relationships[0].dynamic)].filter(Boolean).join(' — ')
      : null,
  ]);
  if (!preview) return null;
  return {
    preview,
    state: characters.length >= 2 && relationships.length > 0 ? 'complete' : 'in_progress',
    isLegacy: true,
  };
}

function worldSummary(
  worldRules: Record<string, unknown> | undefined,
): LegacyBlueprintSectionFallback | null {
  const entries = asArray<Record<string, unknown>>(worldRules?.entries);
  const preview = sectionLines([
    metadataSummary(worldRules),
    ...entries.slice(0, 2).map((entry) => {
      const domain = asString(entry.domain);
      const rule = asString(entry.rule);
      return domain && rule ? `${domain}: ${rule}` : domain || rule;
    }),
  ]);
  if (!preview) return null;
  return {
    preview,
    state: entries.length > 0 ? 'complete' : 'in_progress',
    isLegacy: true,
  };
}

function chapterSpineSummary(
  scenePlan: Record<string, unknown> | undefined,
): LegacyBlueprintSectionFallback | null {
  const rows = asArray<Record<string, unknown>>(scenePlan?.rows);
  const preview = sectionLines([
    metadataSummary(scenePlan),
    ...rows.slice(0, 3).map((row) => {
      const chapterNumber = row.chapter_number;
      const title = asString(row.title);
      const role = asString(row.structure_role);
      const chapterLabel = typeof chapterNumber === 'number' ? `Chapter ${chapterNumber}` : 'Chapter';
      return [chapterLabel, title, role].filter(Boolean).join(' — ');
    }),
  ]);
  if (!preview) return null;
  return {
    preview,
    state: rows.length >= 3 ? 'complete' : 'in_progress',
    isLegacy: true,
  };
}

function planningNoteByLabel(
  planningNotes: Record<string, unknown> | undefined,
  label: string,
): string {
  const notes = asArray<Record<string, unknown>>(planningNotes?.notes);
  const match = notes.find((note) => asString(note.label).toLowerCase() === label.toLowerCase());
  return asString(match?.text);
}

function styleSummary(
  specDetail: Record<string, unknown> | undefined,
  planningNotes: Record<string, unknown> | undefined,
): LegacyBlueprintSectionFallback | null {
  const modeNote = asString(asRecord(specDetail?.mode_metadata)?.mode_note);
  const runtimePosture = planningNoteByLabel(planningNotes, 'Runtime posture');
  const preview = sectionLines([
    runtimePosture,
    modeNote,
  ]);
  return preview
    ? { preview, state: 'in_progress', isLegacy: true }
    : null;
}

function revisionSummary(
  planningNotes: Record<string, unknown> | undefined,
  revisionLog: Record<string, unknown> | undefined,
): LegacyBlueprintSectionFallback | null {
  const passes = asArray<Record<string, unknown>>(revisionLog?.passes);
  const preview = sectionLines([
    planningNoteByLabel(planningNotes, 'Revision guardrail'),
    metadataSummary(revisionLog),
    ...passes.slice(0, 2).map((entry) => asString(entry.summary)),
  ]);
  if (!preview) return null;
  return {
    preview,
    state: passes.length > 0 ? 'complete' : 'in_progress',
    isLegacy: true,
  };
}

export function buildLegacyBlueprintSectionFallbacks(options: {
  specDetail?: Record<string, unknown>;
  legacyArtifactsByType?: Map<string, Record<string, unknown>>;
}): Map<string, LegacyBlueprintSectionFallback> {
  const legacyArtifactsByType = options.legacyArtifactsByType ?? new Map<string, Record<string, unknown>>();
  const fallbacks = new Map<string, LegacyBlueprintSectionFallback>();

  const blueprint = blueprintSummary(options.specDetail);
  if (blueprint) fallbacks.set('premise_positioning', blueprint);

  const storyStructure = storyStructureSummary(legacyArtifactsByType.get('structure_model'));
  if (storyStructure) fallbacks.set('story_structure', storyStructure);

  const cast = castSummary(
    legacyArtifactsByType.get('character_map'),
    legacyArtifactsByType.get('relationship_map'),
  );
  if (cast) fallbacks.set('cast', cast);

  const world = worldSummary(legacyArtifactsByType.get('world_rules'));
  if (world) fallbacks.set('world_setting', world);

  const chapterSpine = chapterSpineSummary(legacyArtifactsByType.get('scene_plan'));
  if (chapterSpine) fallbacks.set('chapter_spine', chapterSpine);

  const style = styleSummary(options.specDetail, legacyArtifactsByType.get('planning_notes'));
  if (style) fallbacks.set('style_editorial_intent', style);

  const revision = revisionSummary(
    legacyArtifactsByType.get('planning_notes'),
    legacyArtifactsByType.get('revision_log'),
  );
  if (revision) fallbacks.set('revision_guardrails', revision);

  return fallbacks;
}
