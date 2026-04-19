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
import type { BlueprintSectionIconKey } from '../lib/icons/uiIcons';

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
  | { type: 'spec_fields'; groups?: readonly string[] }
  | {
      type: 'child_document';
      childDocType: ChildDocumentType;
      /** Legacy artifact type key used for mode-policy filtering. */
      legacyArtifactType: string;
    }
  | {
      type: 'composite';
      specGroups: readonly string[];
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
  /** Icon key shown on the section card. */
  readonly icon: BlueprintSectionIconKey;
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
      'Title, premise, logline, hook, audience, positioning, comp framing, and thematic promise.',
    icon: 'premise_positioning',
    persistence: {
      type: 'composite',
      specGroups: ['Premise & Positioning'],
      childDocType: 'market_positioning',
      legacyArtifactType: 'theme_statement',
    },
  },
  {
    key: 'story_structure',
    label: 'Story Structure',
    description:
      'Structural framework, turning points, stakes progression, and resolution posture.',
    icon: 'story_structure',
    persistence: {
      type: 'composite',
      specGroups: ['Story Structure'],
      childDocType: 'story_structure',
      legacyArtifactType: 'beat_sheet',
    },
  },
  {
    key: 'cast',
    label: 'Cast',
    description:
      'Protagonist, opposition, supporting cast, role, conflict, arc, and relationship dynamics.',
    icon: 'cast',
    persistence: {
      type: 'composite',
      specGroups: ['Cast'],
      childDocType: 'character_document',
      legacyArtifactType: 'character_summary',
    },
  },
  {
    key: 'world_setting',
    label: 'World & Continuity',
    description: 'Setting baseline, world rules, timeline anchors, continuity facts, and contradiction risks.',
    icon: 'world_setting',
    persistence: {
      type: 'composite',
      specGroups: ['World & Continuity'],
      childDocType: 'world_setting',
      legacyArtifactType: 'world_notes',
    },
  },
  {
    key: 'chapter_spine',
    label: 'Chapter Spine',
    description:
      'Intended chapter sequence, chapter purpose, narrative progression, and major chapter movement.',
    icon: 'chapter_spine',
    persistence: {
      type: 'composite',
      specGroups: ['Chapter Spine'],
      childDocType: 'chapter_outline_document',
      legacyArtifactType: 'chapter_outline',
    },
  },
  {
    key: 'style_editorial_intent',
    label: 'Style & Editorial Intent',
    description:
      'Tone, voice, POV posture, pacing feel, reader experience, and stylistic non-negotiables.',
    icon: 'style_editorial_intent',
    persistence: { type: 'spec_fields', groups: ['Style & Editorial Intent'] },
  },
  {
    key: 'revision_guardrails',
    label: 'Revision Guardrails',
    description:
      'What must be preserved, likely weak points, revision risks, and top revision priorities.',
    icon: 'revision_guardrails',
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
  BlueprintSectionDef & {
    persistence: Extract<BlueprintSectionPersistence, { type: 'child_document' | 'composite' }>;
  }
> {
  return BLUEPRINT_SECTIONS.filter(
    (
      s,
    ): s is BlueprintSectionDef & {
      persistence: Extract<BlueprintSectionPersistence, { type: 'child_document' | 'composite' }>;
    } => s.persistence.type === 'child_document' || s.persistence.type === 'composite',
  );
}
