import { useEffect, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { getProject } from '../api/client';
import { useAppStore } from '../store/appStore';
import { useModeStore } from '../store/modeStore';
import { getProjectIdFromSearch } from '../utils/projectRoutes';
import type { ProjectRecord } from '../types/api';

export type ProjectResolutionState = 'missing' | 'resolving' | 'resolved' | 'invalid';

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
  const storedProjectTitle = useAppStore((state) => state.currentProjectTitle);
  const storedProjectRecord = useAppStore((state) => state.currentProjectRecord);
  const setCurrentProject = useAppStore((state) => state.setCurrentProject);
  const clearCurrentProject = useAppStore((state) => state.clearCurrentProject);
  const setMode = useModeStore((state) => state.setMode);
  const resetMode = useModeStore((state) => state.resetMode);

  const requestedProjectId = routeProjectId ?? storedProjectId;
  const storedRecordMatches = storedProjectRecord?.project_id === requestedProjectId;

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

  useEffect(() => {
    if (!requestedProjectId || !projectQuery.isError) return;
    clearCurrentProject();
    resetMode();
  }, [clearCurrentProject, resetMode, projectQuery.isError, requestedProjectId]);

  const currentProjectRecord = projectQuery.data
    ?? (storedRecordMatches ? storedProjectRecord : null);
  const currentProjectId = currentProjectRecord?.project_id ?? null;
  const currentProjectTitle = currentProjectRecord?.title
    ?? (storedRecordMatches ? storedProjectTitle : null);

  let resolution: ProjectResolutionState = 'missing';
  if (requestedProjectId) {
    if (projectQuery.isError) {
      resolution = 'invalid';
    } else if (currentProjectRecord) {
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
