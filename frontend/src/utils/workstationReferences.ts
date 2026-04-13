import { BLUEPRINT_SECTIONS } from '../config/blueprintSections';
import { BOOK_DESIGN_EDIT_GROUPS, getFieldFromArtifact } from '../components/blueprint/BookDesignFields';
import type { ChapterPacket, PlanningRow } from '../types/api';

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
  rows: PlanningRow[];
  packets: ChapterPacket[];
}): WritingStudioReferenceItem[] {
  const rowRefs: WritingStudioReferenceItem[] = options.rows.map((row) => ({
    id: `planning-row:${row.id}`,
    collection: 'planning',
    label: row.title || `Chapter ${row.chapter_number}`,
    subtitle: `Scene Card · Chapter ${row.chapter_number}`,
    preview: [
      row.pov ? `POV: ${row.pov}` : '',
      row.structure_role ? `Structure Role: ${row.structure_role}` : '',
      row.notes ? `Planning Notes: ${row.notes}` : '',
    ].filter(Boolean).join('\n'),
    readOnly: true,
  }));

  const packetRefs: WritingStudioReferenceItem[] = options.packets.map((packet) => ({
    id: `chapter-packet:${packet.packet_id}`,
    collection: 'planning',
    label: packet.title || `Chapter ${packet.chapter_number}`,
    subtitle: `Chapter Packet · Chapter ${packet.chapter_number}`,
    preview: [
      sanitizeValue(packet.planning_snapshot?.summary),
      sanitizeValue(packet.planning_snapshot?.planning_notes),
    ].filter(Boolean).join('\n\n') || 'Chapter packet reference available in read-only mode.',
    readOnly: true,
  }));

  return [...rowRefs, ...packetRefs];
}
