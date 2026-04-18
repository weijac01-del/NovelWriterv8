import type { ChapterPacketPlanningSnapshot } from '../types/api';
import { prepareRichTextForStorage } from '../utils/richText';

export type PlanningDocumentKind =
  | 'chapter_packet'
  | 'scene_card'
  | 'sequence_notes'
  | 'planning_notes';

export type PlanningDocumentTemplateAssetId =
  | 'chapter_packet'
  | 'scene_card'
  | 'sequence_refinement'
  | 'planning_note';

export type PlanningDocumentSavePath =
  | 'PATCH /api/workstation/chapter-packets/:packetRef/planning?project_id=:projectId'
  | 'PATCH /api/workstation/planning-grid/:rowId?project_id=:projectId'
  | 'PATCH /api/workstation/planning-documents/sequence_notes?project_id=:projectId'
  | 'PATCH /api/workstation/planning-documents/planning_notes?project_id=:projectId';

export interface PlanningDocumentIdentity<K extends PlanningDocumentKind = PlanningDocumentKind> {
  kind: K;
  targetId: string;
  uiSelectionId: string;
  isSingleton: boolean;
  owningSavePath: PlanningDocumentSavePath;
}

export interface PlanningDocumentAuthority<K extends PlanningDocumentKind = PlanningDocumentKind> {
  kind: K;
  templateAssetId: PlanningDocumentTemplateAssetId;
  owningSavePath: PlanningDocumentSavePath;
  semanticPosture: string;
  liveWritableSurfaceSummary: string;
  liveWritableFields: readonly string[];
  systemOwnedFields: readonly string[];
  contextOwnedFields: readonly string[];
  governedTemplateOnlyFieldGroups: readonly string[];
}

/**
 * Per-kind writable field const arrays — single source of truth for what is
 * live-writable in Planning Studio per document kind.  Both the authority
 * metadata AND the draft types are derived from these constants, so there is
 * exactly one place to update when the writable surface changes.
 */
export const CHAPTER_PACKET_WRITABLE_FIELDS = ['title', 'planning_notes'] as const;
export const SCENE_CARD_WRITABLE_FIELDS = ['title', 'pov', 'structure_role', 'target_words', 'notes'] as const;
export const NOTES_WRITABLE_FIELDS = ['notes'] as const;

/** Key union types derived from the per-kind const arrays. */
export type ChapterPacketWritableKey = typeof CHAPTER_PACKET_WRITABLE_FIELDS[number];
export type SceneCardWritableKey = typeof SCENE_CARD_WRITABLE_FIELDS[number];
export type NotesWritableKey = typeof NOTES_WRITABLE_FIELDS[number];

/** Draft types derived from the key types — not independently redefined. */
export type SceneCardPlanningDraft = Record<SceneCardWritableKey, string>;
export type ChapterPacketPlanningDraft = Record<ChapterPacketWritableKey, string>;
export type PlanningNotesDraft = Record<NotesWritableKey, string>;

const PLANNING_DOCUMENT_AUTHORITIES: {
  [K in PlanningDocumentKind]: PlanningDocumentAuthority<K>;
} = {
  chapter_packet: {
    kind: 'chapter_packet',
    templateAssetId: 'chapter_packet',
    owningSavePath: 'PATCH /api/workstation/chapter-packets/:packetRef/planning?project_id=:projectId',
    semanticPosture: 'Primary operational drafting brief per chapter.',
    liveWritableSurfaceSummary: 'Planning Studio edits only packet title and planning notes; other packet fields remain system/context-owned.',
    liveWritableFields: CHAPTER_PACKET_WRITABLE_FIELDS,
    systemOwnedFields: [
      'artifact_id',
      'packet_id',
      'chapter_id',
      'chapter_number',
      'queue_state',
      'approval_status',
      'spec_id',
      'spec_revision_id',
      'governed_by_spec_revision_id',
      'planning_row_id',
      'structure_artifact_id',
      'scene_plan_artifact_id',
      'manuscript_html',
      'manuscript_revision_ids',
      'continuity_proposals',
      'qa_gate_results',
      'revision_tasks',
      'revision_lane_summary',
      'blocking_reasons',
      'regeneration_budget',
      'regeneration_used',
      'state_history',
      'checkpoint_id',
      'release_ready',
      'release_blockers',
      'release_clearance',
    ],
    contextOwnedFields: [
      'summary',
      'continuity_focus',
      'risk_watch',
      'mode_metadata',
      'governance',
      'dependencies',
      'compiled_governing_snapshot',
      'runtime_controls_snapshot',
      'trace_metadata',
      'chapter_brief',
      'chapter_draft',
      'governing_matrix',
    ],
    governedTemplateOnlyFieldGroups: [
      'Chapter Identity',
      'Chapter Movement',
      'Scene Plan',
      'Pressure and Drafting Handoff',
    ],
  },
  scene_card: {
    kind: 'scene_card',
    templateAssetId: 'scene_card',
    owningSavePath: 'PATCH /api/workstation/planning-grid/:rowId?project_id=:projectId',
    semanticPosture: 'Bounded scene-level intent, role, POV, and drafting notes.',
    liveWritableSurfaceSummary: 'Scene cards are the richest structured planning target currently writable in Planning Studio.',
    liveWritableFields: SCENE_CARD_WRITABLE_FIELDS,
    systemOwnedFields: ['id', 'order', 'spec_id', 'chapter_number', 'status'],
    contextOwnedFields: [],
    governedTemplateOnlyFieldGroups: [
      'Scene Identity',
      'Scene Pressure',
      'Scene Turn',
      'Continuity and Handoff',
    ],
  },
  sequence_notes: {
    kind: 'sequence_notes',
    templateAssetId: 'sequence_refinement',
    owningSavePath: 'PATCH /api/workstation/planning-documents/sequence_notes?project_id=:projectId',
    semanticPosture: 'Singleton sequence-level stitching notes for order, handoff, transition, and reveal timing.',
    liveWritableSurfaceSummary: 'Single notes body only; governed templates are guidance and do not imply structured field persistence.',
    liveWritableFields: NOTES_WRITABLE_FIELDS,
    systemOwnedFields: ['project_id', 'spec_id', 'document_kind'],
    contextOwnedFields: [],
    governedTemplateOnlyFieldGroups: [
      'Sequence Scope',
      'Order Logic',
      'Causality and Actions',
    ],
  },
  planning_notes: {
    kind: 'planning_notes',
    templateAssetId: 'planning_note',
    owningSavePath: 'PATCH /api/workstation/planning-documents/planning_notes?project_id=:projectId',
    semanticPosture: 'Singleton bounded planning-utility notes supporting drafting execution.',
    liveWritableSurfaceSummary: 'Single notes body only; not a generic project log and not a structured template-backed write contract.',
    liveWritableFields: NOTES_WRITABLE_FIELDS,
    systemOwnedFields: ['project_id', 'spec_id', 'document_kind'],
    contextOwnedFields: [],
    governedTemplateOnlyFieldGroups: ['Note Context', 'Note Content'],
  },
};

export function getPlanningDocumentAuthority<K extends PlanningDocumentKind>(
  kind: K,
): PlanningDocumentAuthority<K> {
  return PLANNING_DOCUMENT_AUTHORITIES[kind];
}

export function buildPlanningDocumentIdentity(
  kind: 'chapter_packet',
  targetId: string,
): PlanningDocumentIdentity<'chapter_packet'>;
export function buildPlanningDocumentIdentity(
  kind: 'scene_card',
  targetId: string,
): PlanningDocumentIdentity<'scene_card'>;
export function buildPlanningDocumentIdentity(
  kind: 'sequence_notes',
): PlanningDocumentIdentity<'sequence_notes'>;
export function buildPlanningDocumentIdentity(
  kind: 'planning_notes',
): PlanningDocumentIdentity<'planning_notes'>;
export function buildPlanningDocumentIdentity(
  kind: PlanningDocumentKind,
  targetId?: string,
): PlanningDocumentIdentity {
  const authority = getPlanningDocumentAuthority(kind);
  if (kind === 'chapter_packet') {
    if (!targetId || !targetId.trim()) {
      throw new Error(
        `buildPlanningDocumentIdentity: record-backed kind '${kind}' requires a non-empty targetId`,
      );
    }
    return {
      kind,
      targetId,
      uiSelectionId: `chapter-packet:${targetId}`,
      isSingleton: false,
      owningSavePath: authority.owningSavePath,
    };
  }
  if (kind === 'scene_card') {
    if (!targetId || !targetId.trim()) {
      throw new Error(
        `buildPlanningDocumentIdentity: record-backed kind '${kind}' requires a non-empty targetId`,
      );
    }
    return {
      kind,
      targetId,
      uiSelectionId: `scene-card:${targetId}`,
      isSingleton: false,
      owningSavePath: authority.owningSavePath,
    };
  }
  return {
    kind,
    targetId: kind,
    uiSelectionId: kind.replace('_', '-'),
    isSingleton: true,
    owningSavePath: authority.owningSavePath,
  };
}

export function normalizeChapterPacketPlanningSnapshot(
  snapshot: unknown,
): ChapterPacketPlanningSnapshot {
  if (!snapshot || typeof snapshot !== 'object') return {};
  const source = snapshot as Record<string, unknown>;
  const normalized: ChapterPacketPlanningSnapshot = {};
  if (typeof source.planning_notes === 'string') normalized.planning_notes = source.planning_notes;
  if (typeof source.summary === 'string') normalized.summary = source.summary;
  if (typeof source.continuity_focus === 'string') {
    normalized.continuity_focus = source.continuity_focus;
  }
  if (typeof source.risk_watch === 'string') normalized.risk_watch = source.risk_watch;
  return normalized;
}

/**
 * Per-kind field transforms applied during payload construction.
 * Only fields needing serialization (rich text, numeric coercion) are listed.
 * Fields absent from these maps are passed through as-is.
 * These maps are co-located with their writable-field constants so they form
 * one authoritative unit: writable fields + their transforms = the full save contract.
 */
const CHAPTER_PACKET_FIELD_TRANSFORMS: Partial<Record<ChapterPacketWritableKey, (v: string) => string | null>> = {
  planning_notes: (v) => prepareRichTextForStorage(v),
};

const SCENE_CARD_FIELD_TRANSFORMS: Partial<Record<SceneCardWritableKey, (v: string) => string | null | number>> = {
  target_words: (v) => Number(v || 0),
  notes: (v) => prepareRichTextForStorage(v),
};

const NOTES_FIELD_TRANSFORMS: Partial<Record<NotesWritableKey, (v: string) => string | null>> = {
  // notes is a plain string — no rich-text serialization or coercion is applied.
  // Add an entry here if notes ever requires transform (e.g. sanitization or size coercion).
};

/** Canonical payload type for Chapter Packet saves in Planning Studio. Uses snake_case throughout. */
export type ChapterPacketPlanningPayload = {
  [K in ChapterPacketWritableKey]: K extends 'planning_notes' ? string | null : string;
};

/** Canonical payload type for Scene Card saves in Planning Studio. Uses snake_case throughout. */
export type SceneCardPlanningPayload = {
  [K in SceneCardWritableKey]: K extends 'notes' ? string | null : K extends 'target_words' ? number : string;
};

/** Canonical payload type for notes document saves in Planning Studio. Uses snake_case throughout. */
export type PlanningNotesPayload = {
  [K in NotesWritableKey]: string | null;
};

/**
 * Builds a bounded Chapter Packet planning payload.
 * CHAPTER_PACKET_WRITABLE_FIELDS is the single authority for which keys are included.
 * Transforms are applied per-field using CHAPTER_PACKET_FIELD_TRANSFORMS.
 * Output uses snake_case; the client layer takes this payload directly.
 */
export function buildChapterPacketPlanningPayload(
  draft: ChapterPacketPlanningDraft,
): ChapterPacketPlanningPayload {
  const output: Record<string, unknown> = {};
  for (const key of CHAPTER_PACKET_WRITABLE_FIELDS) {
    const transform = CHAPTER_PACKET_FIELD_TRANSFORMS[key];
    output[key] = transform ? transform(draft[key]) : draft[key];
  }
  return output as ChapterPacketPlanningPayload;
}

/**
 * Builds a bounded Scene Card planning payload.
 * SCENE_CARD_WRITABLE_FIELDS is the single authority for which keys are included.
 * Transforms are applied per-field using SCENE_CARD_FIELD_TRANSFORMS.
 */
export function buildSceneCardPlanningPayload(
  draft: SceneCardPlanningDraft,
): SceneCardPlanningPayload {
  const output: Record<string, unknown> = {};
  for (const key of SCENE_CARD_WRITABLE_FIELDS) {
    const transform = SCENE_CARD_FIELD_TRANSFORMS[key];
    output[key] = transform ? transform(draft[key]) : draft[key];
  }
  return output as SceneCardPlanningPayload;
}

/**
 * Builds a bounded notes document planning payload.
 * NOTES_WRITABLE_FIELDS is the single authority for which keys are included.
 * Transforms are applied per-field using NOTES_FIELD_TRANSFORMS.
 * Output uses snake_case; the client layer takes this payload directly.
 */
export function buildPlanningNotesPayload(
  draft: PlanningNotesDraft,
): PlanningNotesPayload {
  const output: Record<string, unknown> = {};
  for (const key of NOTES_WRITABLE_FIELDS) {
    const transform = NOTES_FIELD_TRANSFORMS[key];
    output[key] = transform ? transform(draft[key]) : draft[key];
  }
  return output as PlanningNotesPayload;
}
