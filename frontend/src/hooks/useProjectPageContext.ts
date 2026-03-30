import { useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useSearchParams } from 'react-router-dom';
import { getProject } from '../api/client';
import { useAppStore } from '../store/appStore';

export function useProjectPageContext() {
  const [searchParams] = useSearchParams();
  const storeProjectId = useAppStore((s) => s.currentProjectId);
  const storeProjectTitle = useAppStore((s) => s.currentProjectTitle);
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);

  const projectId = searchParams.get('project_id') ?? storeProjectId;

  const projectQuery = useQuery({
    queryKey: ['project-context', projectId],
    queryFn: () => getProject(projectId!),
    enabled: !!projectId,
  });

  const projectTitle = projectQuery.data?.title ?? (projectId === storeProjectId ? storeProjectTitle : null);

  useEffect(() => {
    if (!projectId) {
      return;
    }

    if (projectId !== storeProjectId || (projectTitle && projectTitle !== storeProjectTitle)) {
      setCurrentProject(projectId, projectTitle ?? projectId);
    }
  }, [projectId, projectTitle, setCurrentProject, storeProjectId, storeProjectTitle]);

  return {
    projectId,
    projectTitle: projectTitle ?? projectId ?? null,
    projectQuery,
  };
}
