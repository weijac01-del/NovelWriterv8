import { createContext } from 'react';
import type { GovernedSurfaceBundle } from '../../types/api';

export type GovernedSurfaceName =
  | 'blueprint'
  | 'guided_workflow'
  | 'planning_studio'
  | 'writing_studio'
  | 'reference_panels';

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

export const defaultGovernedContentValue: GovernedContentContextValue = {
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

export const GovernedContentContext = createContext<GovernedContentContextValue>(defaultGovernedContentValue);
