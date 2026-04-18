import type { ChildDocumentType, ProjectRecord } from '../types/api';
import { CHILD_DOCUMENT_DESCRIPTIONS, CHILD_DOCUMENT_LABELS } from '../types/api';

type ChildDocumentDraft = Record<string, unknown>;

const CHILD_DOC_ID_PREFIX: Record<ChildDocumentType, string> = {
  market_positioning: 'MKT',
  story_structure: 'STRUC',
  character_document: 'CHARDOC',
  world_setting: 'WORLD',
  chapter_outline_document: 'CHOUT',
  revision_plan: 'REVPL',
};

function todayStamp(): string {
  return new Date().toISOString().slice(0, 10);
}

function compactToken(): string {
  return Math.random().toString(36).slice(2, 8).toUpperCase();
}

function stableId(prefix: string): string {
  return `${prefix}-${compactToken()}`;
}

function asString(value: unknown, fallback = ''): string {
  return typeof value === 'string' ? value : fallback;
}

function asNumber(value: unknown, fallback = 0): number {
  return typeof value === 'number' && Number.isFinite(value) ? value : fallback;
}

function asStringArray(value: unknown): string[] {
  return Array.isArray(value)
    ? value.filter((item): item is string => typeof item === 'string')
    : [];
}

function setupValue(projectRecord: ProjectRecord | null | undefined, key: string): string {
  return projectRecord?.setup_context?.[key] ?? '';
}

function defaultDraft(docType: ChildDocumentType, projectRecord?: ProjectRecord | null): ChildDocumentDraft {
  switch (docType) {
    case 'market_positioning':
      return {
        genre: setupValue(projectRecord, 'genre'),
        subgenre: '',
        audience_segment: '',
        promise_statement: setupValue(projectRecord, 'premise'),
        trope_bundle: { must: [], prefer: [], avoid: [] },
        comps_shape: [],
        series_strategy: '',
      };
    case 'story_structure':
      return {
        beat_model: setupValue(projectRecord, 'structure_model'),
        framework_id: null,
        framework_notes: null,
        act_summaries: [],
        midpoint_turn: '',
        climax_design: '',
        theme_statement: '',
        twist_budget: 0,
      };
    case 'character_document':
      return { characters: [], relationships: [] };
    case 'world_setting':
      return { setting_overview: '', locations: [], world_rules: [], rules: [] };
    case 'chapter_outline_document':
      return {
        chapter_count: asNumber(Number(setupValue(projectRecord, 'target_chapters'))),
        target_word_count: asNumber(Number(setupValue(projectRecord, 'target_word_count'))),
        chapter_targets: [],
        pov_plan: '',
        cliffhanger_cadence: '',
      };
    case 'revision_plan':
      return { priorities: [], non_regression_constraints: [] };
  }
}

export function toChildDocumentEditorDraft(
  docType: ChildDocumentType,
  document?: Record<string, unknown> | null,
  projectRecord?: ProjectRecord | null,
): ChildDocumentDraft {
  const base = defaultDraft(docType, projectRecord);
  if (!document) return base;
  // Strip envelope fields so the editor draft contains only type-specific content fields.
  // Envelope fields (metadata, parent_blueprint_id, governance, dependencies) are managed
  // by buildChildDocumentPayload and must not bleed into the edit draft.
    const contentFields = { ...document };
    delete contentFields.metadata;
    delete contentFields.parent_blueprint_id;
    delete contentFields.governance;
    delete contentFields.dependencies;
    return { ...base, ...contentFields };
}

function normalizeStableId(value: unknown, prefix: string): string {
  const raw = typeof value === 'string' ? value.trim().toUpperCase().replace(/_/g, '-') : '';
  return raw && /^[A-Z0-9]+(?:-[A-Z0-9]+)*$/.test(raw) ? raw : stableId(prefix);
}

function normalizeCharacterDraft(draft: ChildDocumentDraft) {
  const characters = Array.isArray(draft.characters) ? draft.characters : [];
  const normalizedCharacters = characters.map((item) => {
    const record = (item && typeof item === 'object' ? item : {}) as Record<string, unknown>;
    return {
      character_id: normalizeStableId(record.character_id, 'CHAR'),
      name: asString(record.name),
      role: asString(record.role),
      wants: asString(record.wants),
      needs: asString(record.needs),
      wound: asString(record.wound),
      arc: asString(record.arc),
    };
  });
  const relationships = Array.isArray(draft.relationships) ? draft.relationships : [];
  const normalizedRelationships = relationships.map((item) => {
    const record = (item && typeof item === 'object' ? item : {}) as Record<string, unknown>;
    return {
      relationship_id: normalizeStableId(record.relationship_id, 'REL'),
      character_ids: asStringArray(record.character_ids).map((value) => normalizeStableId(value, 'CHAR')),
      label: asString(record.label),
      dynamic: asString(record.dynamic),
      public_face: asString(record.public_face),
      hidden_tension: asString(record.hidden_tension),
      constraints: asStringArray(record.constraints),
    };
  });
  return { characters: normalizedCharacters, relationships: normalizedRelationships };
}

function normalizeWorldRules(draft: ChildDocumentDraft) {
  const worldRules = Array.isArray(draft.world_rules) ? draft.world_rules : [];
  return worldRules.map((item) => {
    const record = (item && typeof item === 'object' ? item : {}) as Record<string, unknown>;
    return {
      rule_id: normalizeStableId(record.rule_id, 'WRLD'),
      domain: asString(record.domain),
      rule: asString(record.rule),
      cost: asString(record.cost),
      exception: asString(record.exception),
      enforcement_notes: asString(record.enforcement_notes),
    };
  });
}

function normalizeRevisionPriorities(draft: ChildDocumentDraft) {
  const priorities = Array.isArray(draft.priorities) ? draft.priorities : [];
  return priorities.map((item) => {
    const record = (item && typeof item === 'object' ? item : {}) as Record<string, unknown>;
    return {
      priority: asString(record.priority),
      goal: asString(record.goal),
      guardrail: asString(record.guardrail),
    };
  });
}

function documentContent(
  docType: ChildDocumentType,
  draft: ChildDocumentDraft,
  projectRecord?: ProjectRecord | null,
): ChildDocumentDraft {
  const merged = { ...defaultDraft(docType, projectRecord), ...draft };
  switch (docType) {
    case 'market_positioning':
      return {
        genre: asString(merged.genre),
        subgenre: asString(merged.subgenre),
        audience_segment: asString(merged.audience_segment),
        promise_statement: asString(merged.promise_statement),
        trope_bundle: {
          must: asStringArray((merged.trope_bundle as Record<string, unknown> | undefined)?.must),
          prefer: asStringArray((merged.trope_bundle as Record<string, unknown> | undefined)?.prefer),
          avoid: asStringArray((merged.trope_bundle as Record<string, unknown> | undefined)?.avoid),
        },
        comps_shape: asStringArray(merged.comps_shape),
        series_strategy: asString(merged.series_strategy),
      };
    case 'story_structure':
      return {
        beat_model: asString(merged.beat_model),
        framework_id: typeof merged.framework_id === 'string' && merged.framework_id ? merged.framework_id : null,
        framework_notes: typeof merged.framework_notes === 'string' && merged.framework_notes ? merged.framework_notes : null,
        act_summaries: asStringArray(merged.act_summaries),
        midpoint_turn: asString(merged.midpoint_turn),
        climax_design: asString(merged.climax_design),
        theme_statement: asString(merged.theme_statement),
        twist_budget: asNumber(merged.twist_budget),
      };
    case 'character_document':
      return normalizeCharacterDraft(merged);
    case 'world_setting':
      return {
        setting_overview: asString(merged.setting_overview),
        rules: asStringArray(merged.rules),
        locations: asStringArray(merged.locations),
        world_rules: normalizeWorldRules(merged),
      };
    case 'chapter_outline_document':
      return {
        chapter_count: asNumber(merged.chapter_count),
        target_word_count: asNumber(merged.target_word_count),
        chapter_targets: asStringArray(merged.chapter_targets),
        pov_plan: asString(merged.pov_plan),
        cliffhanger_cadence: asString(merged.cliffhanger_cadence),
      };
    case 'revision_plan':
      return {
        priorities: normalizeRevisionPriorities(merged),
        non_regression_constraints: asStringArray(merged.non_regression_constraints),
      };
  }
}

export function buildChildDocumentPayload(options: {
  docType: ChildDocumentType;
  draft: ChildDocumentDraft;
  parentBlueprintId: string;
  projectRecord?: ProjectRecord | null;
  existingDocument?: Record<string, unknown> | null;
}): Record<string, unknown> {
  const { docType, draft, parentBlueprintId, projectRecord, existingDocument } = options;
  const existingMetadata = existingDocument?.metadata;
  const metadataRecord = existingMetadata && typeof existingMetadata === 'object'
    ? existingMetadata as Record<string, unknown>
    : null;
  const stamp = todayStamp();
  const summary = `${CHILD_DOCUMENT_LABELS[docType]} for ${projectRecord?.title ?? 'current project'}.`;

  return {
    metadata: {
      id: normalizeStableId(metadataRecord?.id, CHILD_DOC_ID_PREFIX[docType]),
      type: docType,
      status: 'active',
      version: asString(metadataRecord?.version, 'v1.0'),
      created: asString(metadataRecord?.created, stamp),
      updated: stamp,
      depends_on: [parentBlueprintId],
      tags: [docType.replace(/_/g, '-')],
      provenance: {
        source: 'generated',
        rights: 'owned',
      },
      summary: asString(metadataRecord?.summary, summary),
    },
    parent_blueprint_id: parentBlueprintId,
    governance: {
      // Only set honest lifecycle/review state that the frontend can assert.
      // Governance posture fields (governing_state, freshness_state,
      // readiness_state, reconcile_state, export_state) are backend authority
      // and must not be pre-earned on the client.
      lifecycle_state: 'active',
      review_state: 'unreviewed',
    },
    dependencies: [
      {
        document_id: parentBlueprintId,
        document_type: 'novel_spec',
        relation: 'derives_from',
        impact_level: 'material',
        summary: CHILD_DOCUMENT_DESCRIPTIONS[docType],
      },
    ],
    ...documentContent(docType, draft, projectRecord),
  };
}
