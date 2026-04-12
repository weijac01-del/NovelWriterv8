import type { ArtifactSummary, WorkstationBinderNode } from '../types/api';

const PLANNING_CHILD_REFERENCE_TYPES = new Set([
  'market_positioning',
  'story_structure',
  'character_document',
  'world_setting',
  'chapter_outline_document',
  'revision_plan',
]);

const PLANNING_LEGACY_REFERENCE_EQUIVALENTS: Record<string, string> = {
  beat_sheet: 'story_structure',
  character_summary: 'character_document',
  chapter_outline: 'chapter_outline_document',
  world_notes: 'world_setting',
  theme_statement: 'market_positioning',
  revision: 'revision_plan',
};

const STANDALONE_PLANNING_REFERENCE_TYPES = new Set([
  'scene_cards',
  'scene_plan',
  'planning_board',
  'interim_planning_board',
]);

const BLUEPRINT_REFERENCE_TYPES = new Set(['novel_spec']);
const CHAPTER_REFERENCE_TYPES = new Set(['chapter_draft', 'chapter_packet']);

function hasLegacyPlanningEquivalent(type: string): boolean {
  return Object.prototype.hasOwnProperty.call(PLANNING_LEGACY_REFERENCE_EQUIVALENTS, type);
}

function normalizeFallbackArtifactType(node: WorkstationBinderNode): string {
  const metadataType = typeof node.metadata?.type === 'string' ? node.metadata.type : '';
  if (metadataType) return metadataType;
  if (node.kind === 'spec') return 'novel_spec';
  if (node.kind === 'chapter') return 'chapter_draft';
  if (node.kind === 'scene') return 'scene_plan';
  return node.kind ?? '';
}

export function isPlanningReferenceType(type: string): boolean {
  return PLANNING_CHILD_REFERENCE_TYPES.has(type)
    || hasLegacyPlanningEquivalent(type)
    || STANDALONE_PLANNING_REFERENCE_TYPES.has(type);
}

export function isBlueprintReferenceType(type: string): boolean {
  return BLUEPRINT_REFERENCE_TYPES.has(type);
}

export function isChapterReferenceType(type: string): boolean {
  return CHAPTER_REFERENCE_TYPES.has(type);
}

function planningReferenceConceptKey(type: string): string | null {
  if (PLANNING_CHILD_REFERENCE_TYPES.has(type)) return type;
  if (hasLegacyPlanningEquivalent(type)) {
    return PLANNING_LEGACY_REFERENCE_EQUIVALENTS[type];
  }
  if (STANDALONE_PLANNING_REFERENCE_TYPES.has(type)) return type;
  return null;
}

function planningReferencePreference(type: string): number {
  if (PLANNING_CHILD_REFERENCE_TYPES.has(type)) return 3;
  if (STANDALONE_PLANNING_REFERENCE_TYPES.has(type)) return 2;
  if (hasLegacyPlanningEquivalent(type)) return 1;
  return 0;
}

export function dedupePlanningReferenceArtifacts(artifacts: ArtifactSummary[]): ArtifactSummary[] {
  const preferredByConcept = new Map<string, ArtifactSummary>();
  artifacts.forEach((artifact) => {
    const conceptKey = planningReferenceConceptKey(artifact.type);
    if (!conceptKey) return;
    const existing = preferredByConcept.get(conceptKey);
    if (!existing) {
      preferredByConcept.set(conceptKey, artifact);
      return;
    }
    const nextScore = planningReferencePreference(artifact.type);
    const existingScore = planningReferencePreference(existing.type);
    if (nextScore > existingScore) {
      preferredByConcept.set(conceptKey, artifact);
    }
  });

  return artifacts.filter((artifact) => {
    const conceptKey = planningReferenceConceptKey(artifact.type);
    if (!conceptKey) return false;
    return preferredByConcept.get(conceptKey)?.artifact_id === artifact.artifact_id;
  });
}

/**
 * Builds reference-document candidates for Writing Studio side panes.
 *
 * - Prefers API artifacts when available (authoritative types)
 * - Falls back to binder nodes when API artifacts are not loaded
 * - De-duplicates by artifact ID to prevent duplicate-row UI and duplicate React keys
 */
export function buildReferenceArtifacts(
  docLibArtifacts: ArtifactSummary[] | undefined,
  graphNodes: WorkstationBinderNode[] | undefined,
): ArtifactSummary[] {
  if (docLibArtifacts && docLibArtifacts.length > 0) return docLibArtifacts;
  const fallbackNodes = (graphNodes ?? []).filter((node) => typeof node.artifact_id === 'string' && node.artifact_id.length > 0);
  const byArtifactId = new Map<string, ArtifactSummary>();
  fallbackNodes.forEach((node) => {
    const artifactId = node.artifact_id as string;
    if (byArtifactId.has(artifactId)) return;
    byArtifactId.set(artifactId, {
      artifact_id: artifactId,
      type: normalizeFallbackArtifactType(node),
      lock_status: node.lock_status,
      revision_count: undefined,
      checkpoint_id: '',
      updated_at: undefined,
      project_id: undefined,
      producer_step: 'workstation-binder',
    });
  });
  return [...byArtifactId.values()];
}

export function filterReferenceArtifacts(
  artifacts: ArtifactSummary[],
  filter: 'all' | 'chapters' | 'planning' | 'blueprint',
): ArtifactSummary[] {
  if (filter === 'chapters') return artifacts.filter((artifact) => isChapterReferenceType(artifact.type));
  if (filter === 'planning') {
    return dedupePlanningReferenceArtifacts(
      artifacts.filter((artifact) => isPlanningReferenceType(artifact.type)),
    );
  }
  if (filter === 'blueprint') return artifacts.filter((artifact) => isBlueprintReferenceType(artifact.type));
  return artifacts;
}
