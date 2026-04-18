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

function normalizeForSignals(value: string): string {
  return value
    .replace(/\r\n/g, '\n')
    .replace(/(•|-)\s+/g, '')
    .trim();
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

function countSignalHits(value: string, signals: readonly string[]): number {
  const normalized = normalizeForSignals(value).toLowerCase();
  return signals.reduce((count, signal) => (normalized.includes(signal) ? count + 1 : count), 0);
}

function hasActionablePlanningText(value: string, minWords = 12): boolean {
  return wordCount(value) >= minWords && countMeaningfulLines(value) >= 1;
}

const SEQUENCING_SIGNALS = [
  'before',
  'after',
  'then',
  'reveal',
  'handoff',
  'transition',
  'pacing',
  'escalat',
  'sequence',
] as const;

const SCENE_ALIGNMENT_SIGNALS = ['scene', 'beat', 'turn', 'goal', 'pov', 'conflict', 'reveal', 'escalat', 'evidence'] as const;
const CHAPTER_OPERATIONAL_SIGNALS = ['chapter', 'packet', 'draft', 'continuity', 'blocker', 'dependency', 'scene', 'pov', 'reveal'] as const;
const PLANNING_UTILITY_SIGNALS = ['chapter', 'scene', 'packet', 'draft', 'risk', 'dependency', 'continuity'] as const;

function hasSequencingReadiness(value: string): boolean {
  return hasActionablePlanningText(value, 14)
    && countSignalHits(value, SEQUENCING_SIGNALS) >= 2;
}

function hasPlanningUtilityReadiness(value: string): boolean {
  return hasActionablePlanningText(value, 14)
    && countSignalHits(value, PLANNING_UTILITY_SIGNALS) >= 2;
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
  const hasCoreSceneShape = hasText(row.title)
    && hasText(row.pov)
    && hasText(row.structure_role)
    && hasPositiveNumber(row.target_words);
  const hasOperationalSceneIntent = hasActionablePlanningText(sceneNotes, 12)
    && (countSignalHits(sceneNotes, SCENE_ALIGNMENT_SIGNALS) >= 1 || wordCount(sceneNotes) >= 16);
  if (!hasCoreSceneShape && !hasText(sceneNotes)) return 'not_started';
  if (hasCoreSceneShape && hasOperationalSceneIntent) return 'complete';
  return 'in_progress';
}

function completionFromChapterPacket(
  packet: ChapterPacket,
  planningSnapshot: ChapterPacketPlanningSnapshot,
): PlanningDocumentCompletionState {
  const planningNotes = richTextToPlainText(planningSnapshot.planning_notes);
  const summary = richTextToPlainText(planningSnapshot.summary);
  const continuityFocus = richTextToPlainText(planningSnapshot.continuity_focus);
  const riskWatch = richTextToPlainText(planningSnapshot.risk_watch);
  const hasOperationalNotes = hasActionablePlanningText(planningNotes, 12)
    && countSignalHits(planningNotes, CHAPTER_OPERATIONAL_SIGNALS) >= 2;
  const hasOperationalContext = [
    hasActionablePlanningText(summary, 8),
    hasActionablePlanningText(continuityFocus, 8),
    hasActionablePlanningText(riskWatch, 8),
  ].filter(Boolean).length >= 1;
  const queueStateIndicatesDraftMovement = packet.queue_state === 'ready_to_draft'
    || packet.queue_state === 'drafting'
    || packet.queue_state === 'continuity_review'
    || packet.queue_state === 'approved';
  const canDraftFromPacket = hasText(packet.title)
    && hasOperationalNotes
    && hasOperationalContext
    && queueStateIndicatesDraftMovement;
  if (!hasText(packet.title) && !planningNotes && !summary) return 'not_started';
  if (canDraftFromPacket) return 'complete';
  return 'in_progress';
}

function completionFromSequenceNotes(value: string): PlanningDocumentCompletionState {
  const trimmed = value.trim();
  if (!trimmed) return 'not_started';
  if (hasSequencingReadiness(trimmed)) return 'complete';
  return 'in_progress';
}

function completionFromPlanningNotes(value: string): PlanningDocumentCompletionState {
  const trimmed = value.trim();
  if (!trimmed) return 'not_started';
  if (hasPlanningUtilityReadiness(trimmed)) return 'complete';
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
