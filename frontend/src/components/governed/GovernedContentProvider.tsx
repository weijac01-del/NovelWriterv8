/**
 * GovernedContentProvider — React context that pre-loads all five governed
 * runtime surface bundles and makes them available to surface pages.
 *
 * This is the sole live entry point for governed phase-one content in the
 * frontend. Surface pages consume it via `useGovernedContent()` and never
 * fetch bundles directly.
 *
 * If a bundle fails to load, the context records the error so surfaces can
 * fail closed with a visible diagnostic rather than silently degrading to
 * hardcoded behavior as business-as-usual.
 */

import React, { useEffect, useMemo, useState } from 'react';
import type { GovernedSurfaceBundle } from '../../types/api';
import {
  defaultGovernedContentValue,
  GovernedContentContext,
  type GovernedContentMap,
  type GovernedSurfaceName,
} from './GovernedContentContext';

// ---------------------------------------------------------------------------
// Internal fetch — uses fetch() directly to avoid api/client module import
// issues in tests that partially mock the api client module.
// ---------------------------------------------------------------------------

async function fetchSurfaceBundle(surface: GovernedSurfaceName): Promise<GovernedSurfaceBundle> {
  const resp = await fetch(
    `/api/governed-content/surface-bundle/${encodeURIComponent(surface)}`,
    { headers: { Accept: 'application/json' } },
  );
  if (!resp.ok) {
    throw new Error(`${resp.status} ${resp.statusText}`);
  }
  return resp.json() as Promise<GovernedSurfaceBundle>;
}

// ---------------------------------------------------------------------------
// Provider
// ---------------------------------------------------------------------------

const SURFACES: GovernedSurfaceName[] = [
  'blueprint',
  'guided_workflow',
  'planning_studio',
  'writing_studio',
  'reference_panels',
];

export function GovernedContentProvider({ children }: { children: React.ReactNode }) {
  const [bundles, setBundles] = useState<GovernedContentMap>(defaultGovernedContentValue.bundles);
  const [loading, setLoading] = useState(true);
  const [errors, setErrors] = useState<Partial<Record<GovernedSurfaceName, string>>>({});

  useEffect(() => {
    let cancelled = false;

    Promise.allSettled(
      SURFACES.map((surface) =>
        fetchSurfaceBundle(surface).then(
          (bundle) => ({ surface, bundle, error: null }),
          (err: unknown) => ({
            surface,
            bundle: null,
            error: err instanceof Error ? err.message : `Failed to load ${surface} bundle`,
          }),
        ),
      ),
    ).then((results) => {
      if (cancelled) return;
      const nextBundles: GovernedContentMap = { ...defaultGovernedContentValue.bundles };
      const nextErrors: Partial<Record<GovernedSurfaceName, string>> = {};

      for (const result of results) {
        if (result.status === 'fulfilled') {
          const { surface, bundle, error } = result.value;
          if (bundle) {
            nextBundles[surface] = bundle;
          }
          if (error) {
            nextErrors[surface] = error;
            console.warn(
              `[GovernedContentProvider] Bundle load failed for surface "${surface}": ${error}. ` +
                'Surfaces using this bundle will operate in degraded mode.',
            );
          }
        }
      }

      setBundles(nextBundles);
      setErrors(nextErrors);
      setLoading(false);
    });

    return () => {
      cancelled = true;
    };
  }, []);

  const value = useMemo(
    () => ({ bundles, loading, errors }),
    [bundles, loading, errors],
  );

  return (
    <GovernedContentContext.Provider value={value}>
      {children}
    </GovernedContentContext.Provider>
  );
}
