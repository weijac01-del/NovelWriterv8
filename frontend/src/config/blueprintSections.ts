/**
 * Canonical Blueprint section registry.
 *
 * Blueprint is the project's governing design surface.
 * These sections are the user-facing modules of the Blueprint — they are NOT
 * ordinary documents, Writing Studio documents, or downstream artifacts.
 *
 * Internal persistence (child documents, spec artifact) is an implementation
 * detail that is hidden from the user.
 */

import type { ChildDocumentType } from '../types/api';

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

/**
 * How a Blueprint section persists its data internally.
 *
 * 'spec_fields'    → reads/writes fields on the core spec artifact (novel_spec)
 * 'child_document' → backed by one of the canonical Phase 5 child-document types
 */
export type BlueprintSectionPersistence =
  | { type: 'spec_fields' }
  | {
      type: 'child_document';
      childDocType: ChildDocumentType;
      /** Legacy artifact type key used for mode-policy filtering. */
      legacyArtifactType: string;
    };

export interface BlueprintSectionDef {
  /** Unique section key — used for test IDs, open-state tracking, etc. */
  readonly key: string;
  /** User-facing section label. */
  readonly label: string;
  /** One-sentence description shown on the section card. */
  readonly description: string;
  /** Emoji icon shown on the section card. */
  readonly icon: string;
  /** How this section's data is stored internally. */
  readonly persistence: BlueprintSectionPersistence;
}

// ---------------------------------------------------------------------------
// Registry
// ---------------------------------------------------------------------------

/**
 * Ordered list of Blueprint sections shown on the Blueprint page.
 *
 * Scene Cards has been intentionally excluded: it has no canonical child-doc
 * type in the current product model and is workflow-generated only, so
 * including it would introduce a muddy exception to the section model.
 */
export const BLUEPRINT_SECTIONS: readonly BlueprintSectionDef[] = [
  {
    key: 'premise_positioning',
    label: 'Premise & Positioning',
    description:
      'Core concept, logline, premise, genre, subgenre, audience, tone, and narrative style.',
    icon: '📖',
    persistence: { type: 'spec_fields' },
  },
  {
    key: 'story_structure',
    label: 'Story Structure',
    description:
      'Beat model, act framework, turning points, midpoint, climax design, theme, and twists.',
    icon: '🧭',
    persistence: {
      type: 'child_document',
      childDocType: 'story_structure',
      legacyArtifactType: 'beat_sheet',
    },
  },
  {
    key: 'cast',
    label: 'Cast',
    description:
      'Character profiles, roles, wants, needs, wounds, arcs, and relationships.',
    icon: '👥',
    persistence: {
      type: 'child_document',
      childDocType: 'character_document',
      legacyArtifactType: 'character_summary',
    },
  },
  {
    key: 'world_setting',
    label: 'World & Setting',
    description: 'Setting overview, key locations, and governing world rules.',
    icon: '🌍',
    persistence: {
      type: 'child_document',
      childDocType: 'world_setting',
      legacyArtifactType: 'world_notes',
    },
  },
  {
    key: 'chapter_outline',
    label: 'Chapter Outline',
    description:
      'Chapter count, word targets, POV plan, per-chapter targets, and cliffhanger cadence.',
    icon: '🗂️',
    persistence: {
      type: 'child_document',
      childDocType: 'chapter_outline_document',
      legacyArtifactType: 'chapter_outline',
    },
  },
  {
    key: 'market_positioning',
    label: 'Market Positioning',
    description:
      'Genre, audience segment, trope bundle, comp titles, and series strategy.',
    icon: '🎯',
    persistence: {
      type: 'child_document',
      childDocType: 'market_positioning',
      legacyArtifactType: 'theme_statement',
    },
  },
  {
    key: 'revision_plan',
    label: 'Revision Plan',
    description:
      'Revision priorities, goals, guardrails, and non-regression constraints.',
    icon: '🛠️',
    persistence: {
      type: 'child_document',
      childDocType: 'revision_plan',
      legacyArtifactType: 'revision_plan',
    },
  },
] as const;

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

/** Look up a section definition by key. */
export function getBlueprintSection(key: string): BlueprintSectionDef | undefined {
  return BLUEPRINT_SECTIONS.find((s) => s.key === key);
}

/** Return all sections that are backed by a child document. */
export function getChildDocSections(): Array<
  BlueprintSectionDef & { persistence: Extract<BlueprintSectionPersistence, { type: 'child_document' }> }
> {
  return BLUEPRINT_SECTIONS.filter(
    (s): s is BlueprintSectionDef & { persistence: Extract<BlueprintSectionPersistence, { type: 'child_document' }> } =>
      s.persistence.type === 'child_document',
  );
}
