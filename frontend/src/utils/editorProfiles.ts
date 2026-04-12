const SUPPORTED_EDITOR_PROFILE_TYPES = new Set([
  'novel_spec',
  'manuscript',
  'chapter_packet',
  'structure_model',
  'scene_plan',
  'character_map',
  'relationship_map',
  'world_rules',
  'planning_notes',
]);

const SUPPORTED_EDITOR_PROFILE_PREFIXES = ['SPEC-', 'MANU-'];

export function supportsEditorProfileRequest(
  artifactId?: string | null,
  artifactType?: string | null,
): boolean {
  if (artifactType && SUPPORTED_EDITOR_PROFILE_TYPES.has(artifactType)) return true;
  if (!artifactId) return false;
  return SUPPORTED_EDITOR_PROFILE_PREFIXES.some((prefix) => artifactId.startsWith(prefix));
}
