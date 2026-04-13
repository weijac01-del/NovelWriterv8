import {
  BOOK_DESIGN_EDIT_GROUPS,
  getFieldFromArtifact,
} from '../components/blueprint/BookDesignFields';
import type { BlueprintSectionDef } from '../config/blueprintSections';

export type BlueprintSectionState = 'not_started' | 'in_progress' | 'complete';

function hasText(value: unknown): boolean {
  return typeof value === 'string' && value.trim().length > 0;
}

function hasPositiveNumber(value: unknown): boolean {
  if (typeof value === 'number') return Number.isFinite(value) && value > 0;
  if (typeof value === 'string') {
    const parsed = Number(value);
    return Number.isFinite(parsed) && parsed > 0;
  }
  return false;
}

function hasListItems(value: unknown, minCount = 1): boolean {
  return Array.isArray(value)
    && value.filter((item) => {
      if (typeof item === 'string') return item.trim().length > 0;
      return Boolean(item);
    }).length >= minCount;
}

function hasAnyValues(values: unknown[]): boolean {
  return values.some((value) => {
    if (Array.isArray(value)) return value.length > 0;
    if (typeof value === 'number') return Number.isFinite(value) && value > 0;
    if (typeof value === 'string') return value.trim().length > 0;
    if (value && typeof value === 'object') return Object.keys(value as Record<string, unknown>).length > 0;
    return false;
  });
}

function specSectionValues(
  specDetail: Record<string, unknown> | undefined,
  groups?: readonly string[],
): Record<string, string> {
  if (!specDetail) return {};

  return Object.fromEntries(
    BOOK_DESIGN_EDIT_GROUPS
      .filter((group) => !groups || groups.includes(group.label))
      .flatMap((group) => group.fields)
      .map((field) => [field.key, getFieldFromArtifact(specDetail, field.key)]),
  );
}

function hasAnySectionContent(
  specValues: Record<string, string>,
  childDoc: Record<string, unknown> | undefined,
): boolean {
  if (hasAnyValues(Object.values(specValues))) return true;
  if (!childDoc) return false;
  return Object.entries(childDoc).some(([key, value]) => {
    if (['metadata', 'governance', 'dependencies', 'parent_blueprint_id', 'document_type'].includes(key)) {
      return false;
    }
    if (Array.isArray(value)) return value.length > 0;
    if (typeof value === 'string') return value.trim().length > 0;
    if (typeof value === 'number') return Number.isFinite(value) && value > 0;
    if (value && typeof value === 'object') return Object.keys(value as Record<string, unknown>).length > 0;
    return false;
  });
}

function isPremisePositioningComplete(
  specValues: Record<string, string>,
  childDoc: Record<string, unknown> | undefined,
): boolean {
  const positioningAnchor = hasAnyValues([
    specValues.genre,
    specValues.subgenre,
    specValues.audience,
    childDoc?.genre,
    childDoc?.subgenre,
    childDoc?.audience_segment,
    childDoc?.series_strategy,
  ]);
  const premiseAnchor = hasText(specValues.premise)
    && hasText(specValues.logline)
    && hasText(specValues.hook);
  const deeperPromise = hasAnyValues([
    specValues.thematic_promise,
    specValues.concept,
    specValues.synopsis,
    childDoc?.promise_statement,
    childDoc?.comps_shape,
    childDoc?.trope_bundle,
  ]);

  return premiseAnchor && positioningAnchor && deeperPromise;
}

function isStoryStructureComplete(
  specValues: Record<string, string>,
  childDoc: Record<string, unknown> | undefined,
): boolean {
  const structuralFrame = hasAnyValues([
    specValues.structure_model,
    childDoc?.beat_model,
    childDoc?.framework_id,
    childDoc?.framework_notes,
  ]);
  const actProgression = hasListItems(childDoc?.act_summaries, 2);
  const turningPoints = hasText(childDoc?.midpoint_turn) && hasText(childDoc?.climax_design);
  const narrativeArgument = hasAnyValues([
    specValues.central_conflict,
    specValues.themes,
    childDoc?.theme_statement,
  ]);

  return structuralFrame && actProgression && turningPoints && narrativeArgument;
}

function isCastComplete(
  specValues: Record<string, string>,
  childDoc: Record<string, unknown> | undefined,
): boolean {
  const characters = Array.isArray(childDoc?.characters)
    ? (childDoc?.characters as Array<Record<string, unknown>>)
    : [];
  const developedCharacters = characters.filter((character) => (
    hasText(character.name)
    && hasText(character.role)
    && hasAnyValues([character.wants, character.needs, character.arc, character.wound])
  ));
  const protagonistAnchor = hasText(specValues.protagonist)
    || characters.some((character) => (
      hasText(character.name)
      && String(character.role ?? '').toLowerCase().includes('protagon')
    ));
  const relationshipCoverage = Array.isArray(childDoc?.relationships)
    ? childDoc.relationships.length > 0
    : developedCharacters.length >= 2;

  return protagonistAnchor && developedCharacters.length >= 2 && relationshipCoverage;
}

function isWorldContinuityComplete(
  specValues: Record<string, string>,
  childDoc: Record<string, unknown> | undefined,
): boolean {
  const settingAnchor = hasAnyValues([specValues.setting, childDoc?.setting_overview]);
  const locationCoverage = hasListItems(childDoc?.locations, 1);
  const continuityRules = hasListItems(childDoc?.rules, 1) || hasListItems(childDoc?.world_rules, 1);

  return settingAnchor && locationCoverage && continuityRules;
}

function isChapterSpineComplete(
  specValues: Record<string, string>,
  childDoc: Record<string, unknown> | undefined,
): boolean {
  const chapterCount = hasPositiveNumber(specValues.target_chapters) || hasPositiveNumber(childDoc?.chapter_count);
  const wordCount = hasPositiveNumber(specValues.target_word_count) || hasPositiveNumber(childDoc?.target_word_count);
  const chapterTargets = hasListItems(childDoc?.chapter_targets, 3);
  const executionLogic = hasAnyValues([childDoc?.pov_plan, childDoc?.cliffhanger_cadence]);

  return chapterCount && wordCount && chapterTargets && executionLogic;
}

function isStyleIntentComplete(specValues: Record<string, string>): boolean {
  return hasText(specValues.tone)
    && hasText(specValues.point_of_view)
    && hasText(specValues.narrative_style)
    && hasAnyValues([
      specValues.pacing_feel,
      specValues.reader_experience_goal,
      specValues.stylistic_non_negotiables,
    ]);
}

function isRevisionGuardrailsComplete(childDoc: Record<string, unknown> | undefined): boolean {
  const priorities = Array.isArray(childDoc?.priorities)
    ? (childDoc?.priorities as Array<Record<string, unknown>>)
    : [];
  const usablePriorities = priorities.filter((priority) => (
    hasText(priority.priority) && hasAnyValues([priority.goal, priority.guardrail])
  ));

  return usablePriorities.length > 0 && hasListItems(childDoc?.non_regression_constraints, 1);
}

export function getBlueprintSectionState(
  section: BlueprintSectionDef,
  specArtifact: { artifact_id: string } | null,
  specDetail: Record<string, unknown> | undefined,
  childDoc: Record<string, unknown> | undefined,
): BlueprintSectionState {
  if (!specArtifact && !childDoc) return 'not_started';

  const groups = section.persistence.type === 'spec_fields'
    ? section.persistence.groups
    : section.persistence.type === 'composite'
      ? section.persistence.specGroups
      : undefined;
  const specValues = specSectionValues(specDetail, groups);

  const complete = (() => {
    switch (section.key) {
      case 'premise_positioning':
        return isPremisePositioningComplete(specValues, childDoc);
      case 'story_structure':
        return isStoryStructureComplete(specValues, childDoc);
      case 'cast':
        return isCastComplete(specValues, childDoc);
      case 'world_setting':
        return isWorldContinuityComplete(specValues, childDoc);
      case 'chapter_spine':
        return isChapterSpineComplete(specValues, childDoc);
      case 'style_editorial_intent':
        return isStyleIntentComplete(specValues);
      case 'revision_guardrails':
        return isRevisionGuardrailsComplete(childDoc);
      default:
        return false;
    }
  })();

  if (complete) return 'complete';
  if (hasAnySectionContent(specValues, childDoc)) return 'in_progress';
  return 'not_started';
}

