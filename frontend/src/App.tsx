/**
 * Primary frontend route registry.
 *
 * This file is the mount point for live route ownership and compatibility redirects.
 *
 * Rules:
 * - Preserve strict surface ownership.
 * - Compatibility/detail/editor routes may inspect, deep-link, or reroute.
 * - Do not add canonical editing authority to compatibility surfaces here.
 * - When changing route behavior, also verify project-context and reentry behavior.
 *
 * Read before editing:
 * - frontend/src/pages/README.md
 * - docs/CURRENT_STATE.md
 * - docs/architecture/06_UI_BEHAVIOR_AND_INFORMATION_ARCHITECTURE.md
 */

import { useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useSearchParams } from 'react-router-dom';
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query';
import { AppLayout } from './components/layout/AppLayout';
import { DashboardPage } from './pages/DashboardPage';
import { BlueprintPage } from './pages/BlueprintPage';
import { ExportPage } from './pages/ExportPage';
import { RunDetailPage } from './pages/RunDetailPage';
import { ArtifactDetailPage } from './pages/ArtifactDetailPage';
import { EditorPage } from './pages/EditorPage';
import { ComparePage } from './pages/ComparePage';
import { SettingsPage } from './pages/SettingsPage';
import { GoldenPathPage } from './pages/GoldenPathPage';
import { WorkstationPage } from './pages/WorkstationPage';
import { PlanningWorkspacePage } from './pages/PlanningWorkspacePage';
import { PlanningHubPage } from './pages/PlanningHubPage';
import { ProjectSelectionPage } from './pages/ProjectSelectionPage';
import { SearchPage } from './pages/SearchPage';
import { ProjectSetupPage } from './pages/ProjectSetupPage';
import { useAppStore, reentryPathForSurface } from './store/appStore';
import { getProjects } from './api/client';
import { buildProjectPath } from './utils/projectRoutes';
import { GovernedContentProvider } from './components/governed/GovernedContentProvider';
import { Toaster } from 'sonner';
import './styles/shell-polish.css';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: 1,
    },
  },
});

/**
 * Redirects to `to` while preserving supported context query params
 * (`project_id`) from the incoming URL. Old-surface-only filter params are
 * intentionally dropped since they have no meaning on the destination surface.
 *
 * `to` is always a hardcoded internal route string (e.g. "/dashboard") — it is
 * never derived from user input, so there is no open-redirect risk here.
 */
export function ContextPreservingRedirect({ to }: { to: string }) {
  const [searchParams] = useSearchParams();
  const projectId = searchParams.get('project_id');
  const dest = projectId ? `${to}?project_id=${encodeURIComponent(projectId)}` : to;
  return <Navigate to={dest} replace />;
}

/**
 * On cold start, if the user has a stored project and last surface, redirect
 * to that surface with the project context so they resume where they left off.
 */
function ReentryRedirect() {
  const lastProjectId = useAppStore((s) => s.lastProjectId);
  const currentProjectId = useAppStore((s) => s.currentProjectId);
  const lastSurface = useAppStore((s) => s.lastSurface);
  const clearCurrentProject = useAppStore((s) => s.clearCurrentProject);
  const setLastProjectId = useAppStore((s) => s.setLastProjectId);
  const projectId = currentProjectId ?? lastProjectId;

  const projectsQuery = useQuery({
    queryKey: ['projects', 'reentry'],
    queryFn: getProjects,
    staleTime: 30_000,
  });

  const projects = projectsQuery.data?.projects ?? [];
  const projectExists = !!projectId && projects.some((project) => project.project_id === projectId);

  useEffect(() => {
    if (!projectId || projectsQuery.isPending || projectExists) return;
    clearCurrentProject();
    setLastProjectId(null);
  }, [clearCurrentProject, projectExists, projectId, projectsQuery.isPending, setLastProjectId]);

  if (!projectId || !lastSurface) {
    return <Navigate to="/projects" replace />;
  }

  if (projectsQuery.isPending) {
    return null;
  }

  if (!projectExists) {
    return <Navigate to="/projects" replace />;
  }

  const path = reentryPathForSurface(lastSurface);
  return <Navigate to={buildProjectPath(path, projectId)} replace />;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <GovernedContentProvider>
        <BrowserRouter>
          <Toaster position="bottom-right" richColors closeButton />
          <Routes>
            <Route element={<AppLayout />}>
              <Route path="/" element={<ReentryRedirect />} />
              <Route path="/projects" element={<ProjectSelectionPage />} />
              <Route path="/new-project" element={<ProjectSetupPage />} />
              <Route path="/new-run" element={<GoldenPathPage />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/blueprint" element={<BlueprintPage />} />
              <Route path="/export" element={<ExportPage />} />
              {/* /runs, /artifacts, /analytics demoted — redirect to primary surfaces, preserving project context */}
              <Route path="/runs" element={<ContextPreservingRedirect to="/dashboard" />} />
              <Route path="/runs/:checkpointId" element={<RunDetailPage />} />
              <Route path="/artifacts" element={<ContextPreservingRedirect to="/workstation" />} />
              <Route path="/search" element={<SearchPage />} />
              <Route path="/workstation" element={<WorkstationPage />} />
              <Route path="/planning" element={<PlanningHubPage />} />
              <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
              <Route path="/editor/:artifactId" element={<EditorPage />} />
              <Route path="/compare/:artifactId/:otherRevision" element={<ComparePage />} />
              <Route path="/analytics" element={<ContextPreservingRedirect to="/dashboard" />} />
              <Route path="/runs/:runId/planning" element={<PlanningWorkspacePage />} />
              <Route path="/settings" element={<SettingsPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </GovernedContentProvider>
    </QueryClientProvider>
  );
}
