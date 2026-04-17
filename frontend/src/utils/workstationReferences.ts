import { BLUEPRINT_SECTIONS } from '../config/blueprintSections';
import { buildPlanningDocumentItems, type PlanningDocumentItem } from '../config/planningDocuments';
import { BOOK_DESIGN_EDIT_GROUPS, getFieldFromArtifact } from '../components/blueprint/BookDesignFields';
import type { ChapterPacket, PlanningGridResponse } from '../types/api';
import { richTextToPlainText } from './richText';

export interface WritingStudioReferenceItem {
  id: string;
  collection: 'blueprint' | 'planning' | 'governed_cue';
  label: string;
  subtitle: string;
  preview: string;
  readOnly: true;
}

const BLUEPRINT_PLACEHOLDER = '';

function sanitizeValue(value: unknown): string {
  if (value == null) return '';
  if (typeof value === 'string') return richTextToPlainText(value);
  if (typeof value === 'number' || typeof value === 'boolean') return String(value);
  if (Array.isArray(value)) {
    return value
      .map((item) => sanitizeValue(item))
      .filter(Boolean)
      .join(', ');
  }
  return '';
}

function sectionPreview(
  specDetail: Record<string, unknown> | undefined,
  groups?: readonly string[],
): string {
  if (!specDetail) return BLUEPRINT_PLACEHOLDER;
  const lines = BOOK_DESIGN_EDIT_GROUPS
    .filter((group) => !groups || groups.includes(group.label))
    .flatMap((group) => group.fields)
    .map((field) => ({ label: field.label, value: getFieldFromArtifact(specDetail, field.key) }))
    .filter((field) => field.value)
    .slice(0, 5)
    .map((field) => `${field.label}: ${field.value}`);
  return lines.join('\n') || BLUEPRINT_PLACEHOLDER;
}

function childPreview(childDoc: Record<string, unknown> | undefined): string {
  if (!childDoc) return BLUEPRINT_PLACEHOLDER;
  const lines = Object.entries(childDoc)
    .filter(([key]) => !['metadata', 'governance', 'dependencies', 'parent_blueprint_id', 'document_type'].includes(key))
    .map(([key, value]) => {
      const sanitized = sanitizeValue(value);
      if (!sanitized) return null;
      return `${key.replace(/_/g, ' ').replace(/\b\w/g, (match) => match.toUpperCase())}: ${sanitized}`;
    })
    .filter((value): value is string => Boolean(value))
    .slice(0, 5);
  return lines.join('\n') || BLUEPRINT_PLACEHOLDER;
}

export function buildBlueprintSectionReferences(options: {
  specDetail?: Record<string, unknown>;
  childDocsByType: Map<string, Record<string, unknown>>;
  legacyFallbacks?: Map<string, { preview: string }>;
}): WritingStudioReferenceItem[] {
  return BLUEPRINT_SECTIONS.map((section) => {
    const childDoc = (
      section.persistence.type === 'child_document' || section.persistence.type === 'composite'
    )
      ? options.childDocsByType.get(section.persistence.childDocType)
      : undefined;
    const preview = section.persistence.type === 'child_document'
      ? childPreview(childDoc)
      : section.persistence.type === 'composite'
        ? [
            sectionPreview(options.specDetail, section.persistence.specGroups),
            childPreview(childDoc),
          ].filter(Boolean).join('\n\n')
        : sectionPreview(options.specDetail, section.persistence.groups);
    const fallbackPreview = options.legacyFallbacks?.get(section.key)?.preview ?? '';
    return {
      id: `blueprint:${section.key}`,
      collection: 'blueprint',
      label: section.label,
      subtitle: 'Blueprint Section',
      preview: preview || fallbackPreview,
      readOnly: true,
    } satisfies WritingStudioReferenceItem;
  }).filter((reference) => reference.preview.trim().length > 0);
}

function omitChapterNumber<T extends { chapterNumber: number }>(reference: T): Omit<T, 'chapterNumber'> {
  return Object.fromEntries(
    Object.entries(reference).filter(([key]) => key !== 'chapterNumber'),
  ) as Omit<T, 'chapterNumber'>;
}

export function buildPlanningDocumentReferences(options: {
  planning?: PlanningGridResponse;
  packets: ChapterPacket[];
  activeChapterNumber?: number | null;
}): WritingStudioReferenceItem[] {
  const planningItems = buildPlanningDocumentItems(options.planning, options.packets);

  const sceneCardByChapter = new Map<number, { pov: string | null; structure_role: string | null; notes: string | null }>();
  for (const item of planningItems) {
    if (item.kind === 'scene_card') {
      sceneCardByChapter.set(item.row.chapter_number, {
        pov: item.row.pov,
        structure_role: item.row.structure_role,
        notes: richTextToPlainText(item.row.notes),
      });
    }
  }

  const chapterPackets = planningItems.filter((item): item is Extract<PlanningDocumentItem, { kind: 'chapter_packet' }> => item.kind === 'chapter_packet');
  const sceneCards = planningItems.filter((item): item is Extract<PlanningDocumentItem, { kind: 'scene_card' }> => item.kind === 'scene_card');
  const notesDocuments = planningItems.filter((item): item is Extract<PlanningDocumentItem, { kind: 'sequence_notes' | 'planning_notes' }> => item.kind === 'sequence_notes' || item.kind === 'planning_notes');

  const chapterPacketReferences = chapterPackets.map((document) => {
    const sceneCard = sceneCardByChapter.get(document.packet.chapter_number);
    const sceneCardHighlights = sceneCard
      ? [
          sceneCard.pov ? `POV: ${sceneCard.pov}` : '',
          sceneCard.structure_role ? `Scene role: ${sceneCard.structure_role}` : '',
          sceneCard.notes ? `Scene focus: ${sceneCard.notes}` : '',
        ].filter(Boolean).join('\n')
      : '';

    return {
      id: document.id,
      collection: 'planning',
      label: document.title,
      subtitle: sceneCard
        ? `${document.subtitle} · includes scene context`
        : document.subtitle,
      preview: [
        sanitizeValue(document.packet.planning_snapshot?.summary),
        sanitizeValue(document.packet.planning_snapshot?.planning_notes),
        sceneCardHighlights ? `Scene Card:\n${sceneCardHighlights}` : '',
      ].filter(Boolean).join('\n\n') || 'Chapter Packet reference available in read-only mode.',
      readOnly: true,
      chapterNumber: document.packet.chapter_number,
    } as const;
  });

  const noteReferences = notesDocuments
    .filter((document) => richTextToPlainText(document.notes).length > 0)
    .map((document) => ({
      id: document.id,
      collection: 'planning',
      label: document.title,
      subtitle: document.subtitle,
      preview: richTextToPlainText(document.notes),
      readOnly: true,
    } satisfies WritingStudioReferenceItem));

  const activeChapterNumber = options.activeChapterNumber ?? null;
  const prioritizedChapterPackets = activeChapterNumber == null
    ? chapterPacketReferences.sort((a, b) => a.chapterNumber - b.chapterNumber)
    : [
        ...chapterPacketReferences.filter((reference) => reference.chapterNumber === activeChapterNumber),
        ...chapterPacketReferences.filter((reference) => reference.chapterNumber !== activeChapterNumber),
      ];

  const references: WritingStudioReferenceItem[] = [
    ...prioritizedChapterPackets.map(omitChapterNumber),
    ...noteReferences,
  ];

  const activeSceneCard = activeChapterNumber == null
    ? null
    : sceneCards.find((card) => card.row.chapter_number === activeChapterNumber);
  if (activeSceneCard) {
    references.splice(1, 0, {
      id: `reference-scene-card:${activeSceneCard.row.id}`,
      collection: 'planning',
      label: activeSceneCard.title || `Chapter ${activeSceneCard.row.chapter_number}`,
      subtitle: `Scene Card · Chapter ${activeSceneCard.row.chapter_number}`,
      preview: [
        sanitizeValue(activeSceneCard.row.pov) ? `POV: ${sanitizeValue(activeSceneCard.row.pov)}` : '',
        sanitizeValue(activeSceneCard.row.structure_role) ? `Scene role: ${sanitizeValue(activeSceneCard.row.structure_role)}` : '',
        sanitizeValue(activeSceneCard.row.notes),
      ].filter(Boolean).join('\n'),
      readOnly: true,
    });
  }

  return references.filter((reference, index, all) => all.findIndex((item) => item.id === reference.id) === index);
}
