import type { LucideIcon } from 'lucide-react';
import {
  AlertTriangle,
  Globe2,
  Inbox,
  Info,
  Layers3,
  ListOrdered,
  PenSquare,
  PenTool,
  Route,
  Search,
  Shield,
  Target,
  Users
} from 'lucide-react';

export type BlueprintSectionIconKey =
  | 'premise_positioning'
  | 'story_structure'
  | 'cast'
  | 'world_setting'
  | 'chapter_spine'
  | 'style_editorial_intent'
  | 'revision_guardrails';

export const BLUEPRINT_SECTION_ICONS: Record<BlueprintSectionIconKey, LucideIcon> = {
  premise_positioning: Target,
  story_structure: Route,
  cast: Users,
  world_setting: Globe2,
  chapter_spine: ListOrdered,
  style_editorial_intent: PenTool,
  revision_guardrails: Shield,
};

export type EmptyStateVariantIconKey = 'empty' | 'error' | 'partial' | 'blocked';

export const EMPTY_STATE_VARIANT_ICONS: Record<EmptyStateVariantIconKey, LucideIcon> = {
  empty: Inbox,
  error: AlertTriangle,
  partial: Search,
  blocked: AlertTriangle,
};

export type SetupModeIconKey = 'hybrid' | 'quick_draft';

export const SETUP_MODE_ICONS: Record<SetupModeIconKey, LucideIcon> = {
  hybrid: Layers3,
  quick_draft: PenSquare,
};

export type StatusIconKey = 'warning' | 'error' | 'info';

export const STATUS_ICONS: Record<StatusIconKey, LucideIcon> = {
  warning: AlertTriangle,
  error: AlertTriangle,
  info: Info,
};
