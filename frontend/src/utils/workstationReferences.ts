import { BLUEPRINT_SECTIONS } from '../config/blueprintSections';
import { buildPlanningDocumentItems } from '../config/planningDocuments';
import { BOOK_DESIGN_EDIT_GROUPS, getFieldFromArtifact } from '../components/blueprint/BookDesignFields';
import type { ChapterPacket, PlanningGridResponse } from '../types/api';

export interface WritingStudioReferenceItem {
  id: string;
  collection: 'blueprint' | 'planning';
  label: string;
  subtitle: string;
  preview: string;
  readOnly: true;
}

function sanitizeValue(value: unknown): string {
  if (value == null) return '';
  if (typeof value === 'string') return value.trim();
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
  if (!specDetail) return 'Section content will appear here once Blueprint is filled in.';
  const lines = BOOK_DESIGN_EDIT_GROUPS
    .filter((group) => !groups || groups.includes(group.label))
    .flatMap((group) => group.fields)
    .map((field) => ({ label: field.label, value: getFieldFromArtifact(specDetail, field.key) }))
    .filter((field) => field.value)
    .slice(0, 5)
    .map((field) => `${field.label}: ${field.value}`);
  return lines.join('\n') || 'Section content will appear here once Blueprint is filled in.';
}

function childPreview(childDoc: Record<string, unknown> | undefined): string {
  if (!childDoc) return 'Section content will appear here once Blueprint is filled in.';
  const lines = Object.entries(childDoc)
    .filter(([key]) => !['metadata', 'governance', 'dependencies', 'parent_blueprint_id', 'document_type'].includes(key))
    .map(([key, value]) => {
      const sanitized = sanitizeValue(value);
      if (!sanitized) return null;
      return `${key.replace(/_/g, ' ').replace(/\b\w/g, (match) => match.toUpperCase())}: ${sanitized}`;
    })
    .filter((value): value is string => Boolean(value))
    .slice(0, 5);
  return lines.join('\n') || 'Section content will appear here once Blueprint is filled in.';
}

export function buildBlueprintSectionReferences(options: {
  specDetail?: Record<string, unknown>;
  childDocsByType: Map<string, Record<string, unknown>>;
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
    return {
      id: `blueprint:${section.key}`,
      collection: 'blueprint',
      label: section.label,
      subtitle: 'Blueprint Section',
      preview,
      readOnly: true,
    };
  });
}

export function buildPlanningDocumentReferences(options: {
  planning?: PlanningGridResponse;
  packets: ChapterPacket[];
}): WritingStudioReferenceItem[] {
  const planningItems = buildPlanningDocumentItems(options.planning, options.packets);

  const sceneCardByChapter = new Map<number, { pov: string | null; structure_role: string | null; notes: string | null }>();
  for (const item of planningItems) {
    if (item.kind === 'scene_card') {
      sceneCardByChapter.set(item.row.chapter_number, {
        pov: item.row.pov,
        structure_role: item.row.structure_role,
        notes: item.row.notes,
      });
    }
  }

  const references = planningItems
    .filter((item) => item.kind !== 'scene_card')
    .map((document) => {
      if (document.kind === 'chapter_packet') {
        const sceneCard = sceneCardByChapter.get(document.packet.chapter_number);
        const sceneCardHighlights = sceneCard
          ? [
              sceneCard.pov ? `POV: ${sceneCard.pov}` : '',
              sceneCard.structure_role ? `Structural Role: ${sceneCard.structure_role}` : '',
              sceneCard.notes ? `Scene Purpose & Watchpoints: ${sceneCard.notes}` : '',
            ].filter(Boolean).join('\n')
          : '';

        return {
          id: document.id,
          collection: 'planning',
          label: document.title,
          subtitle: sceneCard
            ? `${document.subtitle} · includes scene card context`
            : document.subtitle,
          preview: [
            sanitizeValue(document.packet.planning_snapshot?.summary),
            sanitizeValue(document.packet.planning_snapshot?.planning_notes),
            sceneCardHighlights ? `Scene Card Context\n${sceneCardHighlights}` : '',
          ].filter(Boolean).join('\n\n') || 'Chapter Packet reference available in read-only mode.',
          readOnly: true,
        } satisfies WritingStudioReferenceItem;
      }

      return {
        id: document.id,
        collection: 'planning',
        label: document.title,
        subtitle: document.subtitle,
        preview: document.notes.trim() || `${document.title} will appear here once Planning Studio captures it.`,
        readOnly: true,
      } satisfies WritingStudioReferenceItem;
    });

  return references.filter((reference, index, all) => all.findIndex((item) => item.id === reference.id) === index);
}
