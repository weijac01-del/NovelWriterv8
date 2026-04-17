/**
 * GovernedContentProvider — React context that pre-loads governed runtime
 * surface bundles and exposes them to surface pages.
 *
 * This provider is the sole live entry point for governed phase-one content in
 * the frontend.  Surface pages consume it via ``useGovernedContent()`` and
 * never fetch bundles directly.
 *
 * If a bundle fails to load, the context reports the error so surfaces can
 * fail closed with a visible diagnostic rather than silently degrading.
 */

import React, { createContext, useContext, useEffect, useMemo, useState } from 'react';
import type { GovernedSurfaceBundle } from '../../types/api';

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

type GovernedSurfaceName =
  | 'blueprint'
  | 'guided_workflow'
  | 'planning_studio'
  | 'writing_studio'
  | 'reference_panels';

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export interface GovernedContentMap {
  blueprint: GovernedSurfaceBundle | null;
  guided_workflow: GovernedSurfaceBundle | null;
  planning_studio: GovernedSurfaceBundle | null;
  writing_studio: GovernedSurfaceBundle | null;
  reference_panels: GovernedSurfaceBundle | null;
}

export interface GovernedContentContextValue {
  bundles: GovernedContentMap;
  loading: boolean;
  errors: Partial<Record<GovernedSurfaceName, string>>;
}

const defaultValue: GovernedContentContextValue = {
  bundles: {
    blueprint: null,
    guided_workflow: null,
    planning_studio: null,
    writing_studio: null,
    reference_panels: null,
  },
  loading: true,
  errors: {},
};

const GovernedContentContext = createContext<GovernedContentContextValue>(defaultValue);

// ---------------------------------------------------------------------------
// Internal fetch — uses fetch() directly to avoid api/client import issues
// in tests that partially mock the api client module.
// ---------------------------------------------------------------------------

async function fetchSurfaceBundle(surface: string): Promise<GovernedSurfaceBundle> {
  const resp = await fetch(
    `/api/governed-content/surface-bundle/${encodeURIComponent(surface)}`,
    { headers: { 'Content-Type': 'application/json' } },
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
  const [bundles, setBundles] = useState<GovernedContentMap>(defaultValue.bundles);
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
      const nextBundles = { ...defaultValue.bundles };
      const nextErrors: Partial<Record<GovernedSurfaceName, string>> = {};

      for (const result of results) {
        if (result.status === 'fulfilled') {
          const { surface, bundle, error } = result.value;
          if (bundle) {
            nextBundles[surface] = bundle;
          }
          if (error) {
            nextErrors[surface] = error;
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

// ---------------------------------------------------------------------------
// Consumer hook
// ---------------------------------------------------------------------------

export function useGovernedContent(): GovernedContentContextValue {
  return useContext(GovernedContentContext);
}
