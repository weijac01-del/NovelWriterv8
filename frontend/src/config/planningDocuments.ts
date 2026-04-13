import type { ChapterPacket, PlanningGridResponse, PlanningRow } from '../types/api';

export type PlanningDocumentCompletionState = 'not_started' | 'in_progress' | 'complete';
const COMPLETE_NOTES_LENGTH = 80;
const COMPLETE_SCENE_CARD_FIELDS = 4;
const COMPLETE_SCENE_CARD_NOTES_LENGTH = 40;

export type PlanningDocumentItem =
  | {
      id: string;
      kind: 'scene_card';
      title: string;
      subtitle: string;
      description: string;
      completionState: PlanningDocumentCompletionState;
      row: PlanningRow;
    }
  | {
      id: string;
      kind: 'chapter_packet';
      title: string;
      subtitle: string;
      description: string;
      completionState: PlanningDocumentCompletionState;
      packet: ChapterPacket;
    }
  | {
      id: 'sequence-notes';
      kind: 'sequence_notes';
      title: 'Sequence Notes';
      subtitle: 'Planning Document';
      description: string;
      completionState: PlanningDocumentCompletionState;
      notes: string;
    }
  | {
      id: 'planning-notes';
      kind: 'planning_notes';
      title: 'Planning Notes';
      subtitle: 'Planning Document';
      description: string;
      completionState: PlanningDocumentCompletionState;
      notes: string;
    };

function completionFromText(value: string): PlanningDocumentCompletionState {
  const trimmed = value.trim();
  if (!trimmed) return 'not_started';
  if (trimmed.length < COMPLETE_NOTES_LENGTH) return 'in_progress';
  return 'complete';
}

function completionFromSceneCard(row: PlanningRow): PlanningDocumentCompletionState {
  const populatedFieldCount = [
    row.title,
    row.pov,
    row.structure_role,
    String(row.target_words || ''),
    row.notes,
  ].filter((value) => String(value ?? '').trim().length > 0).length;
  if (populatedFieldCount === 0) return 'not_started';
  if (
    populatedFieldCount >= COMPLETE_SCENE_CARD_FIELDS
    && row.notes.trim().length >= COMPLETE_SCENE_CARD_NOTES_LENGTH
  ) return 'complete';
  return 'in_progress';
}

function completionFromChapterPacket(packet: ChapterPacket): PlanningDocumentCompletionState {
  const planningNotes = String(packet.planning_snapshot?.planning_notes ?? '').trim();
  const summary = String(packet.planning_snapshot?.summary ?? '').trim();
  if (!packet.title.trim() && !planningNotes && !summary) return 'not_started';
  if (
    packet.title.trim()
    && (planningNotes.length >= COMPLETE_NOTES_LENGTH || summary.length >= COMPLETE_NOTES_LENGTH)
  ) return 'complete';
  return 'in_progress';
}

export function buildPlanningDocumentItems(
  planning: PlanningGridResponse | undefined,
  packets: ChapterPacket[],
): PlanningDocumentItem[] {
  const rows = planning?.rows ?? [];
  const sceneCards: PlanningDocumentItem[] = rows.map((row) => ({
    id: `scene-card:${row.id}`,
    kind: 'scene_card',
    title: row.title || `Chapter ${row.chapter_number}`,
    subtitle: `Scene Card · Chapter ${row.chapter_number}`,
    description: row.notes || 'Scene-level planning for this chapter.',
    completionState: completionFromSceneCard(row),
    row,
  }));

  const chapterPackets: PlanningDocumentItem[] = packets.map((packet) => ({
    id: `chapter-packet:${packet.packet_id}`,
    kind: 'chapter_packet',
    title: packet.title || `Chapter ${packet.chapter_number}`,
    subtitle: `Chapter Packet · Chapter ${packet.chapter_number}`,
    description:
      String(packet.planning_snapshot?.planning_notes ?? '').trim()
      || String(packet.planning_snapshot?.summary ?? '').trim()
      || 'Operational drafting brief for this chapter.',
    completionState: completionFromChapterPacket(packet),
    packet,
  }));

  const sequenceNotes = String(planning?.sequence_notes ?? '');
  const planningNotes = String(planning?.planning_notes ?? '');

  return [
    ...chapterPackets,
    ...sceneCards,
    {
      id: 'sequence-notes',
      kind: 'sequence_notes',
      title: 'Sequence Notes',
      subtitle: 'Planning Document',
      description: sequenceNotes.trim() || 'Track ordering, pacing, transitions, and reveal-order logic.',
      completionState: completionFromText(sequenceNotes),
      notes: sequenceNotes,
    },
    {
      id: 'planning-notes',
      kind: 'planning_notes',
      title: 'Planning Notes',
      subtitle: 'Planning Document',
      description: planningNotes.trim() || 'Capture bounded drafting prep that belongs in Planning Studio, not Blueprint or prose.',
      completionState: completionFromText(planningNotes),
      notes: planningNotes,
    },
  ];
}
