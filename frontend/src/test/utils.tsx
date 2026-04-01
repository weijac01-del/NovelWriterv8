import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { render } from '@testing-library/react';
import type { ReactNode } from 'react';
import { useAppStore } from '../store/appStore';
import type { ProjectRecord } from '../types/api';

export const DEFAULT_TEST_PROJECT: ProjectRecord = {
  project_id: 'TEST-001',
  title: 'Test Project',
  status: 'active',
  workflow_mode: 'hybrid',
  run_id: null,
  spec_id: null,
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-01T00:00:00Z',
  is_demo: false,
};

interface RenderOptions {
  project?: ProjectRecord | null;
  preserveProjectContext?: boolean;
}

function clearProjectContext() {
  useAppStore.setState({
    currentProjectId: null,
    currentProjectTitle: null,
    currentProjectRecord: null,
    lastProjectId: null,
  });
}

function seedProjectContext(queryClient: QueryClient, projectOption?: ProjectRecord | null) {
  if (projectOption === undefined) {
    clearProjectContext();
    return;
  }
  if (projectOption === null) {
    clearProjectContext();
    return;
  }
  const project = projectOption;
  useAppStore.setState({
    currentProjectId: project.project_id,
    currentProjectTitle: project.title,
    currentProjectRecord: project,
    lastProjectId: project.project_id,
  });
  queryClient.setQueryData(['project-record', project.project_id], project);
}

export function renderWithProviders(
  ui: ReactNode,
  initialEntries: string[] = ['/'],
  options: RenderOptions = {},
) {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });
  if (options.preserveProjectContext && options.project !== undefined) {
    throw new Error(
      'renderWithProviders: `preserveProjectContext` and `project` options are mutually exclusive. ' +
        'Either provide a project to seed context, or set `preserveProjectContext` to true, but not both.',
    );
  }
  if (!options.preserveProjectContext) {
    seedProjectContext(queryClient, options.project);
  }

  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={initialEntries}>{ui}</MemoryRouter>
    </QueryClientProvider>,
  );
}

export function renderWithRoute(
  element: ReactNode,
  path: string,
  initialPath: string,
  options: RenderOptions = {},
) {
  return renderWithProviders(
    <Routes>
      <Route path={path} element={element} />
    </Routes>,
    [initialPath],
    options,
  );
}
