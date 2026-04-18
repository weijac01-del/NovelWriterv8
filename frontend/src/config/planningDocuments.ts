import type { ChapterPacket, PlanningGridResponse, PlanningRow } from '../types/api';
import { buildPlanningDocumentIdentity } from '../planning/authority';
import { richTextToPlainText } from '../utils/richText';

export type PlanningDocumentCompletionState = 'not_started' | 'in_progress' | 'complete';

function hasText(value: unknown): boolean {
  return typeof value === 'string' && value.trim().length > 0;
}

function hasPositiveNumber(value: unknown): boolean {
  return typeof value === 'number' && Number.isFinite(value) && value > 0;
}

function countMeaningfulLines(value: string): number {
  return value
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .length;
}

function wordCount(value: string): number {
  return value.trim().split(/\s+/).filter(Boolean).length;
}

function hasActionablePlanningText(value: string): boolean {
  return wordCount(value) >= 8 && countMeaningfulLines(value) >= 1;
}

function containsSequencingKeywords(value: string): boolean {
  return /(sequence|order|reveal|transition|pace|pacing|escalat|move|reshuffle|timing)/i.test(value);
}

function containsOperationalPlanningKeywords(value: string): boolean {
  return /(chapter|packet|scene|draft|brief|prep|continuity|outline|blocker|dependency|evidence)/i.test(value);
}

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
      subtitle: string;
      description: string;
      completionState: PlanningDocumentCompletionState;
      notes: string;
    }
  | {
      id: 'planning-notes';
      kind: 'planning_notes';
      title: 'Planning Notes';
      subtitle: string;
      description: string;
      completionState: PlanningDocumentCompletionState;
      notes: string;
    };

function completionFromSceneCard(row: PlanningRow): PlanningDocumentCompletionState {
  const sceneNotes = richTextToPlainText(row.notes);
  const hasCoreSceneShape = hasText(row.title)
    && hasText(row.pov)
    && hasText(row.structure_role)
    && hasPositiveNumber(row.target_words);
  if (!hasCoreSceneShape && !hasText(sceneNotes)) return 'not_started';
  if (hasCoreSceneShape && hasActionablePlanningText(sceneNotes)) return 'complete';
  return 'in_progress';
}

function completionFromChapterPacket(packet: ChapterPacket): PlanningDocumentCompletionState {
  const planningNotes = richTextToPlainText(packet.planning_snapshot?.planning_notes);
  const summary = richTextToPlainText(packet.planning_snapshot?.summary);
  const canDraftFromPacket = hasText(packet.title)
    && hasActionablePlanningText(planningNotes)
    && (hasActionablePlanningText(summary) || packet.queue_state !== 'planned');
  if (!hasText(packet.title) && !planningNotes && !summary) return 'not_started';
  if (canDraftFromPacket) return 'complete';
  return 'in_progress';
}

function completionFromSequenceNotes(value: string): PlanningDocumentCompletionState {
  const trimmed = value.trim();
  if (!trimmed) return 'not_started';
  if (hasActionablePlanningText(trimmed) && containsSequencingKeywords(trimmed)) return 'complete';
  return 'in_progress';
}

function completionFromPlanningNotes(value: string): PlanningDocumentCompletionState {
  const trimmed = value.trim();
  if (!trimmed) return 'not_started';
  if (hasActionablePlanningText(trimmed) && containsOperationalPlanningKeywords(trimmed)) return 'complete';
  return 'in_progress';
}

export function buildPlanningDocumentItems(
  planning: PlanningGridResponse | undefined,
  packets: ChapterPacket[],
): PlanningDocumentItem[] {
  const rows = planning?.rows ?? [];
  const sequenceNotes = typeof planning?.sequence_notes === 'string' ? planning.sequence_notes : '';
  const planningNotes = typeof planning?.planning_notes === 'string' ? planning.planning_notes : '';
  const hasStandaloneNotes = sequenceNotes.trim().length > 0 || planningNotes.trim().length > 0;

  if (!rows.length && !packets.length && !hasStandaloneNotes) {
    return [];
  }

  const sceneCards: PlanningDocumentItem[] = rows.map((row) => {
    const identity = buildPlanningDocumentIdentity({ kind: 'scene_card', targetId: row.id });
    return ({
    id: identity.uiSelectionId,
    kind: 'scene_card',
    title: row.title || `Chapter ${row.chapter_number}`,
    subtitle: `Scene Card · Chapter ${row.chapter_number}`,
    description: richTextToPlainText(row.notes) || 'Scene-level planning for this chapter.',
    completionState: completionFromSceneCard(row),
    row,
  });
  });

  const chapterPackets: PlanningDocumentItem[] = packets.map((packet) => {
    const identity = buildPlanningDocumentIdentity({ kind: 'chapter_packet', targetId: packet.packet_id });
    return ({
    id: identity.uiSelectionId,
    kind: 'chapter_packet',
    title: packet.title || `Chapter ${packet.chapter_number}`,
    subtitle: `Chapter Packet · Chapter ${packet.chapter_number}`,
    description:
      richTextToPlainText(packet.planning_snapshot?.planning_notes)
      || richTextToPlainText(packet.planning_snapshot?.summary)
      || 'Operational drafting brief for this chapter.',
    completionState: completionFromChapterPacket(packet),
    packet,
  });
  });

  return [
    ...chapterPackets,
    ...sceneCards,
    {
      id: 'sequence-notes',
      kind: 'sequence_notes',
      title: 'Sequence Notes',
      subtitle: 'Planning Document · Planning Studio',
      description: sequenceNotes.trim() || 'Track ordering, pacing, transitions, and reveal-order logic.',
      completionState: completionFromSequenceNotes(sequenceNotes),
      notes: sequenceNotes,
    },
    {
      id: 'planning-notes',
      kind: 'planning_notes',
      title: 'Planning Notes',
      subtitle: 'Planning Document · Planning Studio',
      description: planningNotes.trim() || 'Capture bounded drafting prep that belongs in Planning Studio, not Blueprint or prose.',
      completionState: completionFromPlanningNotes(planningNotes),
      notes: planningNotes,
    },
  ];
}
