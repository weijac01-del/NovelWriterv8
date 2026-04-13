import type { ChildDocumentType } from '../types/api';

export type WriterSurface = 'blueprint' | 'planning_studio' | 'writing_studio';
export type WriterDocumentClass =
  | 'blueprint_section'
  | 'planning_document'
  | 'chapter_text'
  | 'other';

export const WRITER_SURFACE_LABELS: Record<WriterSurface, string> = {
  blueprint: 'Blueprint',
  planning_studio: 'Planning Studio',
  writing_studio: 'Writing Studio',
};

export const REFERENCE_COLLECTION_LABELS = {
  blueprint: 'Blueprint Sections',
  planning: 'Planning Documents',
} as const;

export const BLUEPRINT_CHILD_DOCUMENT_TYPES: readonly ChildDocumentType[] = [
  'market_positioning',
  'story_structure',
  'character_document',
  'world_setting',
  'chapter_outline_document',
  'revision_plan',
] as const;

const BLUEPRINT_SECTION_SOURCE_TYPES = new Set<string>([
  'novel_spec',
  ...BLUEPRINT_CHILD_DOCUMENT_TYPES,
]);

const PLANNING_DOCUMENT_TYPES = new Set<string>([
  'chapter_packet',
  'planning_board',
  'interim_planning_board',
  'scene_plan',
  'scene_cards',
  'planning_notes',
  'chapter_plan',
]);

const CHAPTER_PROSE_TYPES = new Set<string>(['chapter_draft']);

const EDITABLE_CLASSES_BY_SURFACE: Record<WriterSurface, ReadonlySet<WriterDocumentClass>> = {
  blueprint: new Set<WriterDocumentClass>(['blueprint_section']),
  planning_studio: new Set<WriterDocumentClass>(['planning_document']),
  writing_studio: new Set<WriterDocumentClass>(['chapter_text']),
};

export function normalizeDocumentType(type: string | null | undefined): string {
  return typeof type === 'string' ? type.trim() : '';
}

export function isBlueprintSectionSource(type: string | null | undefined): boolean {
  return BLUEPRINT_SECTION_SOURCE_TYPES.has(normalizeDocumentType(type));
}

export function isPlanningDocumentType(type: string | null | undefined): boolean {
  return PLANNING_DOCUMENT_TYPES.has(normalizeDocumentType(type));
}

export function isChapterProseType(type: string | null | undefined): boolean {
  return CHAPTER_PROSE_TYPES.has(normalizeDocumentType(type));
}

export function classifyWriterDocumentType(
  type: string | null | undefined,
): WriterDocumentClass {
  if (isBlueprintSectionSource(type)) return 'blueprint_section';
  if (isPlanningDocumentType(type)) return 'planning_document';
  if (isChapterProseType(type)) return 'chapter_text';
  return 'other';
}

export function canEditDocumentInSurface(
  surface: WriterSurface,
  type: string | null | undefined,
): boolean {
  return EDITABLE_CLASSES_BY_SURFACE[surface].has(classifyWriterDocumentType(type));
}

export function isReadOnlyReferenceInWritingStudio(
  type: string | null | undefined,
): boolean {
  const documentClass = classifyWriterDocumentType(type);
  return documentClass === 'blueprint_section' || documentClass === 'planning_document';
}
