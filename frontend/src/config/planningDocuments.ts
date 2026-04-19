import {
  buildPlanningDocumentIdentity,
  getPlanningDocumentAuthority,
  normalizeChapterPacketPlanningSnapshot,
  type PlanningDocumentAuthority,
  type PlanningDocumentIdentity,
  type PlanningDocumentKind,
} from '../planning/authority';
import type { ChapterPacket, ChapterPacketPlanningSnapshot, PlanningGridResponse, PlanningRow } from '../types/api';
import { richTextToPlainText } from '../utils/richText';

export type PlanningDocumentCompletionState = 'not_started' | 'in_progress' | 'complete';

function hasText(value: unknown): boolean {
  return typeof value === 'string' && value.trim().length > 0;
}

function hasPositiveNumber(value: unknown): boolean {
  return typeof value === 'number' && Number.isFinite(value) && value > 0;
}

function hasMeaningfulText(value: string, minWords = 1): boolean {
  const trimmed = value.trim();
  if (!trimmed) return false;
  return trimmed.split(/\s+/).filter(Boolean).length >= minWords;
}

type PlanningDocumentItemBase<K extends PlanningDocumentKind> = {
  id: string;
  kind: K;
  title: string;
  subtitle: string;
  description: string;
  completionState: PlanningDocumentCompletionState;
  identity: PlanningDocumentIdentity<K>;
  authority: PlanningDocumentAuthority<K>;
};

export type PlanningDocumentItem =
  | {
      kind: 'scene_card';
      row: PlanningRow;
    } & PlanningDocumentItemBase<'scene_card'>
  | {
      kind: 'chapter_packet';
      packet: ChapterPacket;
      planningSnapshot: ChapterPacketPlanningSnapshot;
    } & PlanningDocumentItemBase<'chapter_packet'>
  | {
      kind: 'sequence_notes';
      notes: string;
    } & PlanningDocumentItemBase<'sequence_notes'>
  | {
      kind: 'planning_notes';
      notes: string;
    } & PlanningDocumentItemBase<'planning_notes'>;

function completionFromSceneCard(row: PlanningRow): PlanningDocumentCompletionState {
  const sceneNotes = richTextToPlainText(row.notes);
  const notesWordCount = sceneNotes.trim().split(/\s+/).filter(Boolean).length;
  const writableValuesPresent = [
    hasText(row.title),
    hasText(row.pov),
    hasText(row.structure_role),
    hasPositiveNumber(row.target_words),
    hasMeaningfulText(sceneNotes, 20) && notesWordCount <= 350,
  ];
  const presentCount = writableValuesPresent.filter(Boolean).length;
  if (presentCount === 0) return 'not_started';
  if (presentCount === writableValuesPresent.length) return 'complete';
  return 'in_progress';
}

function completionFromChapterPacket(
  packet: ChapterPacket,
  planningSnapshot: ChapterPacketPlanningSnapshot,
): PlanningDocumentCompletionState {
  const planningNotes = richTextToPlainText(planningSnapshot.planning_notes);
  const summary = richTextToPlainText(planningSnapshot.summary);
  const continuity = richTextToPlainText(planningSnapshot.continuity_focus);
  const riskWatch = richTextToPlainText(planningSnapshot.risk_watch);
  const planningWordCount = planningNotes.trim().split(/\s+/).filter(Boolean).length;
  const hasWritableTitle = hasText(packet.title);
  const hasWritablePlanningNotes = hasMeaningfulText(planningNotes, 40) && planningWordCount <= 550;
  const hasOperationalSnapshot = hasMeaningfulText(summary, 20)
    && hasMeaningfulText(continuity, 8)
    && hasMeaningfulText(riskWatch, 6);
  if (!hasWritableTitle && !hasWritablePlanningNotes && !hasOperationalSnapshot) return 'not_started';
  if (hasWritableTitle && hasWritablePlanningNotes && hasOperationalSnapshot) return 'complete';
  return 'in_progress';
}

function completionFromSequenceNotes(value: string): PlanningDocumentCompletionState {
  const trimmed = value.trim();
  if (!trimmed) return 'not_started';
  const wordCount = trimmed.split(/\s+/).filter(Boolean).length;
  if (wordCount < 30) return 'in_progress';
  if (wordCount > 450) return 'in_progress';
  return 'complete';
}

function completionFromPlanningNotes(value: string): PlanningDocumentCompletionState {
  const trimmed = value.trim();
  if (!trimmed) return 'not_started';
  const wordCount = trimmed.split(/\s+/).filter(Boolean).length;
  if (wordCount < 20) return 'in_progress';
  if (wordCount > 300) return 'in_progress';
  return 'complete';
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

  const sceneCards: PlanningDocumentItem[] = rows.map((row) => ({
    id: buildPlanningDocumentIdentity('scene_card', row.id).uiSelectionId,
    kind: 'scene_card',
    title: row.title || `Chapter ${row.chapter_number}`,
    subtitle: `Scene Card · Chapter ${row.chapter_number}`,
    description: richTextToPlainText(row.notes) || 'Scene-level planning for this chapter.',
    completionState: completionFromSceneCard(row),
    identity: buildPlanningDocumentIdentity('scene_card', row.id),
    authority: getPlanningDocumentAuthority('scene_card'),
    row,
  }));

  const chapterPackets: PlanningDocumentItem[] = packets.map((packet) => {
    const planningSnapshot = normalizeChapterPacketPlanningSnapshot(packet.planning_snapshot);
    const identity = buildPlanningDocumentIdentity('chapter_packet', packet.packet_id);
    return {
      id: identity.uiSelectionId,
      kind: 'chapter_packet',
      title: packet.title || `Chapter ${packet.chapter_number}`,
      subtitle: `Chapter Packet · Chapter ${packet.chapter_number}`,
      description:
        richTextToPlainText(planningSnapshot.planning_notes)
        || richTextToPlainText(planningSnapshot.summary)
        || 'Operational drafting brief for this chapter.',
      completionState: completionFromChapterPacket(packet, planningSnapshot),
      identity,
      authority: getPlanningDocumentAuthority('chapter_packet'),
      packet,
      planningSnapshot,
    };
  });

  const sequenceIdentity = buildPlanningDocumentIdentity('sequence_notes');
  const planningIdentity = buildPlanningDocumentIdentity('planning_notes');

  return [
    ...chapterPackets,
    ...sceneCards,
    {
      id: sequenceIdentity.uiSelectionId,
      kind: 'sequence_notes',
      title: 'Sequence Notes',
      subtitle: 'Planning Document · Planning Studio',
      description: sequenceNotes.trim() || 'Bounded singleton for chapter/scene ordering, transitions, and reveal-order logic.',
      completionState: completionFromSequenceNotes(sequenceNotes),
      identity: sequenceIdentity,
      authority: getPlanningDocumentAuthority('sequence_notes'),
      notes: sequenceNotes,
    },
    {
      id: planningIdentity.uiSelectionId,
      kind: 'planning_notes',
      title: 'Planning Notes',
      subtitle: 'Planning Document · Planning Studio',
      description: planningNotes.trim() || 'Bounded singleton for planning-side drafting utility; not Blueprint authoring or prose storage.',
      completionState: completionFromPlanningNotes(planningNotes),
      identity: planningIdentity,
      authority: getPlanningDocumentAuthority('planning_notes'),
      notes: planningNotes,
    },
  ];
}
