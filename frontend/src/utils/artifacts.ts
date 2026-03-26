import type { Artifact } from '../types/api';

export function isNovelSpecArtifact(artifact: Artifact | Record<string, unknown>): boolean {
  const metadata =
    'metadata' in artifact && artifact.metadata && typeof artifact.metadata === 'object'
      ? (artifact.metadata as { type?: unknown })
      : undefined;
  const hasStoryArchitecture =
    artifact.story_architecture !== undefined && artifact.story_architecture !== null;
  return metadata?.type === 'novel_spec' || hasStoryArchitecture;
}
