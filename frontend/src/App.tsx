import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AppLayout } from './components/layout/AppLayout';
import { DashboardPage } from './pages/DashboardPage';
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
import { PlanningHubPage } from './pages/PlanningHubPage';
import { PlanningWorkspacePage } from './pages/PlanningWorkspacePage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: 1,
    },
  },
});

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/new-run" element={<GoldenPathPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/runs" element={<RunsPage />} />
            <Route path="/runs/:checkpointId" element={<RunDetailPage />} />
            <Route path="/artifacts" element={<ArtifactBrowserPage />} />
            <Route path="/workstation" element={<WorkstationPage />} />
            <Route path="/planning" element={<Navigate to="/workstation?tab=planning" replace />} />
            <Route path="/artifacts/:artifactId" element={<ArtifactDetailPage />} />
            <Route path="/editor/:artifactId" element={<EditorPage />} />
            <Route path="/compare/:artifactId/:otherRevision" element={<ComparePage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/planning" element={<PlanningHubPage />} />
            <Route path="/runs/:runId/planning" element={<PlanningWorkspacePage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
