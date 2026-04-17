/**
 * React hook for consuming governed runtime surface bundles.
 *
 * This is the authoritative frontend entry point for phase-one governed
 * content.  Each surface fetches its bundle once and caches the result.
 * If the bundle is missing or the fetch fails the hook returns an explicit
 * error state so surfaces can fail closed rather than silently degrading.
 */

import { useEffect, useRef, useState } from 'react';
import type { GovernedSurfaceBundle, GovernedBundleItem } from '../types/api';
import { getGovernedSurfaceBundle, type GovernedSurfaceName } from '../api/client';

export interface GovernedContentState {
  /** The full surface bundle, or null if loading/failed. */
  bundle: GovernedSurfaceBundle | null;
  /** True while the initial fetch is in progress. */
  loading: boolean;
  /** Error message if the fetch failed. */
  error: string | null;
}

/** Shared in-memory cache so repeated hook mounts skip network. */
const bundleCache = new Map<string, GovernedSurfaceBundle>();

export function useGovernedSurfaceBundle(surface: GovernedSurfaceName): GovernedContentState {
  const [state, setState] = useState<GovernedContentState>(() => {
    const cached = bundleCache.get(surface);
    return cached
      ? { bundle: cached, loading: false, error: null }
      : { bundle: null, loading: true, error: null };
  });
  const surfaceRef = useRef(surface);
  surfaceRef.current = surface;

  useEffect(() => {
    if (bundleCache.has(surface)) {
      setState({ bundle: bundleCache.get(surface)!, loading: false, error: null });
      return;
    }
    let cancelled = false;
    setState((prev) => ({ ...prev, loading: true, error: null }));

    getGovernedSurfaceBundle(surface)
      .then((bundle) => {
        if (cancelled) return;
        bundleCache.set(surface, bundle);
        setState({ bundle, loading: false, error: null });
      })
      .catch((err: unknown) => {
        if (cancelled) return;
        const message =
          err instanceof Error ? err.message : `Failed to load governed ${surface} bundle`;
        setState({ bundle: null, loading: false, error: message });
      });
    return () => {
      cancelled = true;
    };
  }, [surface]);

  return state;
}

// ---------------------------------------------------------------------------
// Bundle item selectors
// ---------------------------------------------------------------------------

/** Filter bundle items by family. */
export function selectByFamily(
  bundle: GovernedSurfaceBundle | null,
  family: string,
): GovernedBundleItem[] {
  if (!bundle) return [];
  return bundle.items.filter((item) => item.family === family);
}

/** Filter bundle items by family and subfamily. */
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

/** Find a single bundle item by asset_id. */
export function selectByAssetId(
  bundle: GovernedSurfaceBundle | null,
  assetId: string,
): GovernedBundleItem | undefined {
  if (!bundle) return undefined;
  return bundle.items.find((item) => item.asset_id === assetId);
}

/**
 * Clear the in-memory bundle cache.  Useful for tests or forced refresh.
 */
export const clearGovernedContentCache = (): void => {
  bundleCache.clear();
};

/**
 * Extract compact reference cues from writing studio bundle items.
 * Returns reminder strings from heuristic items for prose-first display.
 */
export function extractWritingCues(
  bundle: GovernedSurfaceBundle | null,
): Array<{ assetId: string; label: string; reminders: string[] }> {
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

/**
 * Extract scaffold data for blueprint section items.
 */
export function extractBlueprintScaffolds(
  bundle: GovernedSurfaceBundle | null,
): Array<{
  assetId: string;
  label: string;
  purpose: string;
  fieldGroupLabels: string[];
}> {
  if (!bundle) return [];
  return bundle.items
    .filter(
      (item) =>
        item.family === 'templates' &&
        item.subfamily === 'blueprint_sections' &&
        item.kind === 'section_scaffold',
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

/**
 * Extract structure model summaries for a given surface.
 */
export function extractStructureModels(
  bundle: GovernedSurfaceBundle | null,
): Array<{
  assetId: string;
  label: string;
  summary: string;
  stageLabels: string[];
}> {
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

/**
 * Extract planning templates from the planning studio bundle.
 */
export function extractPlanningTemplates(
  bundle: GovernedSurfaceBundle | null,
): Array<{
  assetId: string;
  label: string;
  summary: string;
  fieldGroupLabels: string[];
  readOnlySurfaces: string[];
}> {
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

/**
 * Extract editorial pack metadata from reference panels bundle.
 * Returns label-level metadata only; no raw pack bodies.
 */
export function extractEditorialPackMetadata(
  bundle: GovernedSurfaceBundle | null,
): Array<{
  assetId: string;
  label: string;
  summary: string;
  packStatus: string;
  entryCount: number;
}> {
  if (!bundle) return [];
  return bundle.items
    .filter(
      (item) =>
        item.family === 'editorial_packs' && item.kind === 'pack_metadata',
    )
    .map((item) => ({
      assetId: item.asset_id,
      label: item.label,
      summary: item.summary,
      packStatus:
        typeof item.data?.pack_status === 'string'
          ? item.data.pack_status
          : 'unknown',
      entryCount:
        typeof item.data?.entry_count === 'number'
          ? item.data.entry_count
          : 0,
    }));
}
