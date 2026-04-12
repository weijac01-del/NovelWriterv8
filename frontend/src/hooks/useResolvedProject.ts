import { useEffect, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { getProject } from '../api/client';
import { classifyApiError } from '../utils/apiErrors';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { getProjectIdFromSearch } from '../utils/projectRoutes';
import type { ProjectRecord } from '../types/api';

export type ProjectResolutionState = 'missing' | 'resolving' | 'resolved' | 'invalid' | 'error';

interface ResolvedProjectContext {
  currentProjectId: string | null;
  currentProjectTitle: string | null;
  currentProjectRecord: ProjectRecord | null;
  requestedProjectId: string | null;
  routeProjectId: string | null;
  resolution: ProjectResolutionState;
  isResolving: boolean;
  hasProject: boolean;
  setCurrentProject: (project: ProjectRecord | string | null, projectTitle?: string | null) => void;
  clearCurrentProject: () => void;
}

export function useResolvedProject(): ResolvedProjectContext {
  const location = useLocation();
  const routeProjectId = useMemo(
    () => getProjectIdFromSearch(location.search),
    [location.search],
  );
  const storedProjectId = useAppStore((state) => state.currentProjectId);
  const setCurrentProject = useAppStore((state) => state.setCurrentProject);
  const clearCurrentProject = useAppStore((state) => state.clearCurrentProject);
  const setMode = useModeStore((state) => state.setMode);
  const resetMode = useModeStore((state) => state.resetMode);

  const requestedProjectId = routeProjectId ?? storedProjectId;

  const projectQuery = useQuery({
    queryKey: ['project-record', requestedProjectId],
    queryFn: () => getProject(requestedProjectId!),
    enabled: !!requestedProjectId,
    staleTime: 60_000,
    retry: false,
  });

  useEffect(() => {
    if (projectQuery.data) {
      setCurrentProject(projectQuery.data);
      // Hydrate mode store from the resolved project record
      setMode(projectQuery.data.workflow_mode);
    }
  }, [projectQuery.data, setCurrentProject, setMode]);

  const isMissingProject = classifyApiError(projectQuery.error) === 'missing_project';

  useEffect(() => {
    if (!requestedProjectId || !projectQuery.isError || !isMissingProject) return;
    // The requested project is confirmed missing / deleted — do not preserve its
    // ID in lastProjectId, as that would allow reentry routing to attempt to
    // resume a project that no longer exists.
    clearCurrentProject({ preserveLastProjectId: false });
    resetMode();
  }, [clearCurrentProject, resetMode, projectQuery.isError, requestedProjectId, isMissingProject]);

  const currentProjectRecord = projectQuery.data ?? null;
  const currentProjectId = currentProjectRecord?.project_id
    ?? (projectQuery.isPending ? requestedProjectId : null);
  const currentProjectTitle = currentProjectRecord?.title ?? null;

  let resolution: ProjectResolutionState = 'missing';
  if (requestedProjectId) {
    if (projectQuery.isError && isMissingProject) {
      resolution = 'invalid';
    } else if (projectQuery.isError) {
      resolution = 'error';
    } else if (projectQuery.data) {
      resolution = 'resolved';
    } else {
      resolution = 'resolving';
    }
  }

  return {
    currentProjectId,
    currentProjectTitle,
    currentProjectRecord,
    requestedProjectId,
    routeProjectId,
    resolution,
    isResolving: resolution === 'resolving',
    hasProject: resolution === 'resolved',
    setCurrentProject,
    clearCurrentProject,
  };
}
