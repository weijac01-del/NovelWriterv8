import type { ArtifactSummary, WorkstationBinderNode } from '../types/api';

function normalizeFallbackArtifactType(node: WorkstationBinderNode): string {
  const metadataType = typeof node.metadata?.type === 'string' ? node.metadata.type : '';
  if (metadataType) return metadataType;
  if (node.kind === 'spec') return 'novel_spec';
  if (node.kind === 'chapter') return 'chapter_draft';
  if (node.kind === 'scene') return 'scene_plan';
  return node.kind ?? '';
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
