/**
 * Selectors and helpers for consuming governed runtime surface bundles.
 *
 * Surface pages get bundles from GovernedContentProvider via useGovernedContent().
 * These selector functions extract typed, purpose-specific data from raw bundles.
 *
 * Selectors return empty arrays (never throw) when the bundle is null so surfaces
 * can call them unconditionally and detect degraded mode via length === 0.
 */

import type { GovernedSurfaceBundle, GovernedBundleItem } from '../types/api';

// ---------------------------------------------------------------------------
// Generic selectors
// ---------------------------------------------------------------------------

export function selectByFamily(
  bundle: GovernedSurfaceBundle | null,
  family: string,
): GovernedBundleItem[] {
  if (!bundle) return [];
  return bundle.items.filter((item) => item.family === family);
}

export function selectBySubfamily(
  bundle: GovernedSurfaceBundle | null,
  family: string,
  subfamily: string,
): GovernedBundleItem[] {
  if (!bundle) return [];
  return bundle.items.filter(
    (item) => item.family === family && item.subfamily === subfamily,
  );
}

export function selectByAssetId(
  bundle: GovernedSurfaceBundle | null,
  assetId: string,
): GovernedBundleItem | undefined {
  if (!bundle) return undefined;
  return bundle.items.find((item) => item.asset_id === assetId);
}

// ---------------------------------------------------------------------------
// Blueprint surface selectors
// ---------------------------------------------------------------------------

export interface BlueprintScaffold {
  assetId: string;
  label: string;
  purpose: string;
  fieldGroupLabels: string[];
}

/**
 * Extract scaffold data for blueprint section items.
 * Returns governed field-group labels for each blueprint section so
 * Blueprint can show authoritative section focus points.
 */
export function extractBlueprintScaffolds(
  bundle: GovernedSurfaceBundle | null,
): BlueprintScaffold[] {
  if (!bundle) return [];
  return bundle.items
    .filter(
      (item) =>
        item.family === 'templates' &&
        item.subfamily === 'blueprint_sections',
    )
    .map((item) => ({
      assetId: item.asset_id,
      label: item.label,
      purpose: typeof item.data?.purpose === 'string' ? item.data.purpose : '',
      fieldGroupLabels: Array.isArray(item.data?.field_group_labels)
        ? (item.data.field_group_labels as string[])
        : [],
    }));
}

// ---------------------------------------------------------------------------
// Guided Workflow surface selectors
// ---------------------------------------------------------------------------

export interface StructureModelOption {
  assetId: string;
  label: string;
  summary: string;
  stageLabels: string[];
}

/**
 * Extract structure model options from a surface bundle.
 * Works for both guided_workflow and blueprint bundles.
 */
export function extractStructureModels(
  bundle: GovernedSurfaceBundle | null,
): StructureModelOption[] {
  if (!bundle) return [];
  return bundle.items
    .filter((item) => item.family === 'structure_models')
    .map((item) => ({
      assetId: item.asset_id,
      label: item.label,
      summary: item.summary,
      stageLabels: Array.isArray(item.data?.stage_labels)
        ? (item.data.stage_labels as string[])
        : [],
    }));
}

// ---------------------------------------------------------------------------
// Planning Studio surface selectors
// ---------------------------------------------------------------------------

export interface PlanningTemplate {
  assetId: string;
  label: string;
  summary: string;
  fieldGroupLabels: string[];
  readOnlySurfaces: string[];
}

/**
 * Extract planning templates from the planning studio bundle.
 * These templates provide governed structural guidance for each planning
 * document type (Chapter Packet, Scene Card, etc.).
 *
 * Important: this selector returns guidance metadata only. The live writable
 * contract for Planning Studio saves remains in planning authority metadata
 * and API payload builders, not in governed template bundle fields.
 */
export function extractPlanningTemplates(
  bundle: GovernedSurfaceBundle | null,
): PlanningTemplate[] {
  if (!bundle) return [];
  return bundle.items
    .filter(
      (item) =>
        item.family === 'templates' &&
        item.subfamily === 'planning_templates' &&
        item.kind === 'planning_template',
    )
    .map((item) => ({
      assetId: item.asset_id,
      label: item.label,
      summary: item.summary,
      fieldGroupLabels: Array.isArray(item.data?.field_group_labels)
        ? (item.data.field_group_labels as string[])
        : [],
      readOnlySurfaces: Array.isArray(item.data?.read_only_surfaces)
        ? (item.data.read_only_surfaces as string[])
        : [],
    }));
}

// ---------------------------------------------------------------------------
// Writing Studio surface selectors
// ---------------------------------------------------------------------------

export interface WritingCue {
  assetId: string;
  label: string;
  reminders: string[];
}

/**
 * Extract compact writing heuristic cues from the writing studio bundle.
 * Returns reminder strings for prose-first display in the Writing Studio
 * reference pane.
 */
export function extractWritingCues(
  bundle: GovernedSurfaceBundle | null,
): WritingCue[] {
  if (!bundle) return [];
  return bundle.items
    .filter((item) => item.family === 'heuristics' && item.kind === 'compact_reference')
    .map((item) => ({
      assetId: item.asset_id,
      label: item.label,
      reminders: Array.isArray(item.data?.reminders)
        ? (item.data.reminders as string[])
        : [],
    }));
}
