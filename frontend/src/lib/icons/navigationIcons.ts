import type { LucideIcon } from 'lucide-react';
import {
  BookOpen,
  Plus,
  Search,
  Settings,
  LayoutDashboard,
  Route,
  FolderOpen,
  PenSquare,
  ClipboardList,
  LineChart,
  Command,
  ChevronLeft,
  ChevronRight,
  Library,
  BadgeCheck,
  AlertTriangle,
  FileText,
  PackageCheck,
  Home,
} from 'lucide-react';

export type NavigationIconKey =
  | 'projectSelection'
  | 'newProject'
  | 'search'
  | 'settings'
  | 'projectOverview'
  | 'workflowHistory'
  | 'documents'
  | 'writingStudio'
  | 'planningBoard'
  | 'progressQuality'
  | 'home'
  | 'blueprint'
  | 'export'
  | 'command'
  | 'chevronLeft'
  | 'chevronRight'
  | 'projectBadge'
  | 'statusOk'
  | 'statusWarning';

export const NAVIGATION_ICONS: Record<NavigationIconKey, LucideIcon> = {
  projectSelection: Library,
  newProject: Plus,
  search: Search,
  settings: Settings,
  projectOverview: LayoutDashboard,
  workflowHistory: Route,
  documents: FolderOpen,
  writingStudio: PenSquare,
  planningBoard: ClipboardList,
  progressQuality: LineChart,
  home: Home,
  blueprint: FileText,
  export: PackageCheck,
  command: Command,
  chevronLeft: ChevronLeft,
  chevronRight: ChevronRight,
  projectBadge: BookOpen,
  statusOk: BadgeCheck,
  statusWarning: AlertTriangle,
};
