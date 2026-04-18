import type { ChapterPacket, PlanningRow } from '../types/api';
import { prepareRichTextForStorage } from '../utils/richText';

export type PlanningDocumentKind = 'scene_card' | 'chapter_packet' | 'sequence_notes' | 'planning_notes';

type RecordBackedPlanningDocumentKind = Extract<PlanningDocumentKind, 'scene_card' | 'chapter_packet'>;
type NotesPlanningDocumentKind = Extract<PlanningDocumentKind, 'sequence_notes' | 'planning_notes'>;

export type PlanningDocumentIdentity = {
  kind: PlanningDocumentKind;
  targetId: string;
  uiSelectionId: string;
};

type PlanningWritableFieldMap = {
  scene_card: 'title' | 'pov' | 'structure_role' | 'target_words' | 'notes';
  chapter_packet: 'title' | 'planning_notes';
  sequence_notes: 'notes';
  planning_notes: 'notes';
};

export const planningDocumentAuthority: {
  [K in PlanningDocumentKind]: {
    recordBacked: boolean;
    liveWritableFields: readonly PlanningWritableFieldMap[K][];
  };
} = {
  scene_card: {
    recordBacked: true,
    liveWritableFields: ['title', 'pov', 'structure_role', 'target_words', 'notes'],
  },
  chapter_packet: {
    recordBacked: true,
    liveWritableFields: ['title', 'planning_notes'],
  },
  sequence_notes: {
    recordBacked: false,
    liveWritableFields: ['notes'],
  },
  planning_notes: {
    recordBacked: false,
    liveWritableFields: ['notes'],
  },
};

function requireNonEmptyTargetId(kind: RecordBackedPlanningDocumentKind, targetId: string | null | undefined): string {
  if (typeof targetId === 'string' && targetId.trim().length > 0) return targetId;
  throw new Error(`Planning authority violation: ${kind} requires a non-empty targetId.`);
}

function defaultNotesIdentity(kind: NotesPlanningDocumentKind): PlanningDocumentIdentity {
  if (kind === 'sequence_notes') {
    return { kind, targetId: 'sequence-notes', uiSelectionId: 'sequence-notes' };
  }
  return { kind, targetId: 'planning-notes', uiSelectionId: 'planning-notes' };
}

export function buildPlanningDocumentIdentity(input: {
  kind: PlanningDocumentKind;
  targetId?: string | null;
}): PlanningDocumentIdentity {
  if (input.kind === 'chapter_packet') {
    const targetId = requireNonEmptyTargetId(input.kind, input.targetId);
    return { kind: input.kind, targetId, uiSelectionId: `chapter-packet:${targetId}` };
  }

  if (input.kind === 'scene_card') {
    const targetId = requireNonEmptyTargetId(input.kind, input.targetId);
    return { kind: input.kind, targetId, uiSelectionId: `scene-card:${targetId}` };
  }

  return defaultNotesIdentity(input.kind);
}

function coerceString(value: unknown): string {
  return typeof value === 'string' ? value : '';
}

function selectWritablePatchFields<K extends PlanningDocumentKind>(
  kind: K,
  draft: Record<string, unknown>,
): Record<PlanningWritableFieldMap[K], unknown> {
  const fields = planningDocumentAuthority[kind].liveWritableFields;
  return fields.reduce((acc, fieldName) => {
    acc[fieldName] = draft[fieldName];
    return acc;
  }, {} as Record<PlanningWritableFieldMap[K], unknown>);
}

export function buildSceneCardWritablePatch(row: PlanningRow, draft: Record<string, unknown>) {
  buildPlanningDocumentIdentity({ kind: 'scene_card', targetId: row.id });
  const patch = selectWritablePatchFields('scene_card', draft);
  const targetWords = Number(patch.target_words ?? 0);
  return {
    title: coerceString(patch.title),
    pov: coerceString(patch.pov),
    structure_role: coerceString(patch.structure_role),
    target_words: Number.isFinite(targetWords) ? targetWords : 0,
    notes: prepareRichTextForStorage(coerceString(patch.notes)),
  };
}

export function buildChapterPacketWritablePatch(packet: ChapterPacket, draft: Record<string, unknown>) {
  buildPlanningDocumentIdentity({ kind: 'chapter_packet', targetId: packet.packet_id });
  const patch = selectWritablePatchFields('chapter_packet', draft);
  return {
    title: coerceString(patch.title),
    planning_notes: prepareRichTextForStorage(coerceString(patch.planning_notes)) || null,
  };
}

export function buildPlanningNotesWritablePatch(
  kind: Extract<PlanningDocumentKind, 'sequence_notes' | 'planning_notes'>,
  draft: Record<string, unknown>,
) {
  buildPlanningDocumentIdentity({ kind });
  const patch = selectWritablePatchFields(kind, draft);
  return { notes: coerceString(patch.notes) || null };
}
