import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AppLayout } from './components/layout/AppLayout';
import { DashboardPage } from './pages/DashboardPage';
import { BlueprintPage } from './pages/BlueprintPage';
import { ExportPage } from './pages/ExportPage';
import { RunsPage } from './pages/RunsPage';
import { RunDetailPage } from './pages/RunDetailPage';
import { ArtifactBrowserPage } from './pages/ArtifactBrowserPage';
import { ArtifactDetailPage } from './pages/ArtifactDetailPage';
import { EditorPage } from './pages/EditorPage';
import { ComparePage } from './pages/ComparePage';
import { SettingsPage } from './pages/SettingsPage';
import { GoldenPathPage } from './pages/GoldenPathPage';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { WorkstationPage } from './pages/WorkstationPage';
import { PlanningWorkspacePage } from './pages/PlanningWorkspacePage';
import { PlanningHubPage } from './pages/PlanningHubPage';
import { ProjectSelectionPage } from './pages/ProjectSelectionPage';
import { SearchPage } from './pages/SearchPage';
import { ProjectSetupPage } from './pages/ProjectSetupPage';
import { useAppStore, reentryPathForSurface } from './store/appStore';
import { buildProjectPath } from './utils/projectRoutes';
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
 * On cold start, if the user has a stored project and last surface, redirect
 * to that surface with the project context so they resume where they left off.
 */
function ReentryRedirect() {
  const lastProjectId = useAppStore((s) => s.lastProjectId);
  const currentProjectId = useAppStore((s) => s.currentProjectId);
  const lastSurface = useAppStore((s) => s.lastSurface);
  const projectId = currentProjectId ?? lastProjectId;

  if (projectId && lastSurface) {
    const path = reentryPathForSurface(lastSurface);
    return <Navigate to={buildProjectPath(path, projectId)} replace />;
  }

  return <Navigate to="/projects" replace />;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Toaster position="top-right" richColors closeButton />
        <Routes>
          <Route element={<AppLayout />}>
            <Route path="/" element={<ReentryRedirect />} />
            <Route path="/projects" element={<ProjectSelectionPage />} />
            <Route path="/new-project" element={<ProjectSetupPage />} />
            <Route path="/new-run" element={<GoldenPathPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/blueprint" element={<BlueprintPage />} />
            <Route path="/export" element={<ExportPage />} />
            <Route path="/runs" element={<RunsPage />} />
            <Route path="/runs/:checkpointId" element={<RunDetailPage />} />
            <Route path="/artifacts" element={<ArtifactBrowserPage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/workstation" element={<WorkstationPage />} />
            <Route path="/planning" element={<PlanningHubPage />} />
            <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
            <Route path="/editor/:artifactId" element={<EditorPage />} />
            <Route path="/compare/:artifactId/:otherRevision" element={<ComparePage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/runs/:runId/planning" element={<PlanningWorkspacePage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
