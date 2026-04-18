import type { LaunchInput } from '../components/golden-path/LaunchStep';
import type { GoldenPathRunDetail, RunDetail } from '../types/api';

// Maps pre-governed structure-model aliases and historical UI labels to the
// canonical governed IDs now expected by LaunchStep and the backend. Keep this
// list only for backward compatibility with persisted setup/query values.
const GOVERNED_STRUCTURE_MODEL_IDS = new Set([
  'chapter_24',
  'custom',
  'hero_journey',
  'save_the_cat',
  'seven_basic_plots',
  'snowflake_progression',
]);

const LEGACY_STRUCTURE_MODEL_ALIASES: Record<string, string> = {
  '3 act': 'custom',
  'three act structure': 'custom',
  '4 act': 'chapter_24',
  'four act structure': 'chapter_24',
  'chapter 24': 'chapter_24',
  '24 chapter 25 beat commercial spine': 'chapter_24',
  '24 chapter / 25 beat commercial spine': 'chapter_24',
  custom: 'custom',
  'custom / freeform': 'custom',
  other: 'custom',
  'freytags pyramid': 'custom',
  'seven point story structure': 'custom',
  'heros journey': 'hero_journey',
  'hero journey': 'hero_journey',
  'save the cat': 'save_the_cat',
  snowflake: 'snowflake_progression',
  'snowflake method': 'snowflake_progression',
  'snowflake progression': 'snowflake_progression',
  'snowflake 3 disaster spine': 'snowflake_progression',
  'seven basic plots': 'seven_basic_plots',
};

/**
 * Canonicalize persisted structure-model values so legacy labels, hyphenated
 * aliases, and governed IDs can be matched through one lookup path by
 * lowercasing, stripping punctuation noise, and collapsing separator spacing.
 */
function canonicalizeStructureModelValue(value: string): string {
  return value
    .trim()
    .toLowerCase()
    .replace(/[_-]+/g, ' ')
    .replace(/[’']/g, '')
    .replace(/[^a-z0-9/ ]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export function normalizeStructureModelId(
  value: string | null | undefined,
  options?: ReadonlyArray<{ id: string; label: string }>,
): string {
  if (typeof value !== 'string') return '';
  const trimmed = value.trim();
  if (!trimmed) return '';
  const directGovernedId = trimmed.toLowerCase();
  if (GOVERNED_STRUCTURE_MODEL_IDS.has(directGovernedId)) return directGovernedId;

  const normalized = canonicalizeStructureModelValue(trimmed);
  const optionLookup = new Map<string, string>();
  options?.forEach((option) => {
    optionLookup.set(canonicalizeStructureModelValue(option.id), option.id);
    optionLookup.set(canonicalizeStructureModelValue(option.label), option.id);
  });
  const optionMatch = optionLookup.get(normalized);
  if (optionMatch) return optionMatch;

  return LEGACY_STRUCTURE_MODEL_ALIASES[normalized] ?? '';
}

export function buildSeedIdea(input: LaunchInput): string {
  // Use the human-readable label for the seed idea (AI context prompt).
  // The governed ID travels separately as structure_model_id in the API call.
  const structureHint = input.structureModelLabel.trim()
    ? `Structure: ${input.structureModelLabel.trim()}`
    : '';
  const seedParts = [
    input.seed.trim(),
    input.themes.trim(),
    structureHint,
    input.genre.trim(),
    input.projectName.trim(),
  ].filter(Boolean);
  return seedParts.join('. ') || input.projectName.trim();
}

export function sessionToRunDetail(session: GoldenPathRunDetail | null): RunDetail | undefined {
  if (!session) return undefined;

  function mapRunStatus(status: string): string {
    switch (status) {
      case 'completed':
        return 'completed';
      case 'failed':
        return 'failed';
      case 'running':
        return 'running';
      default:
        return 'unknown';
    }
  }

  function mapStageStatus(status: string): string {
    return status === 'success' ? 'completed' : status;
  }

  return {
    checkpoint: {
      project_id: session.project_id,
      project_title: session.project_title ?? null,
      status: mapRunStatus(session.status),
      spec_locked: session.spec_locked ?? false,
      revision_applied: session.revision_applied ?? false,
      planning_summary: session.planning_summary ?? null,
      qa_passed: session.qa_passed ?? null,
    },
    timeline: session.stages.map((stage) => ({
      step: stage.stage,
      status: mapStageStatus(stage.status),
      duration_ms: stage.duration_ms ?? null,
    })),
    graph: {
      nodes: session.stages.map((stage) => ({
        id: stage.stage,
        label: stage.stage,
        status: mapStageStatus(stage.status),
        // GoldenPathStage uses token_usage/cost; GraphNode uses tokens/cost.
        tokens: stage.token_usage ?? null,
        cost: stage.cost ?? null,
      })),
      edges: session.stages.slice(1).map((stage, index) => ({
        source: session.stages[index].stage,
        target: stage.stage,
      })),
    },
    issues: session.error
      ? [{ id: `${session.run_id}-error`, severity: 'error', description: session.error }]
      : [],
    continuity: [],
    artifacts: session.artifact_ids,
  };
}
