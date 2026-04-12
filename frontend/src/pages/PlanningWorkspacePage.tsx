import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { DndContext, PointerSensor, KeyboardSensor, closestCenter, useSensor, useSensors, type DragEndEvent } from '@dnd-kit/core';
import { SortableContext, sortableKeyboardCoordinates, verticalListSortingStrategy } from '@dnd-kit/sortable';
import { getPlanningBoard, reorderPlanningBoard } from '../api/client';
import { reorderChapterIds } from '../utils/planning';
import { useAppStore } from '../store/appStore';
import { buildProjectPath } from '../utils/projectRoutes';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import ModeIndicator from '../components/shared/ModeIndicator';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';
import { PlanningBoardTabs, type PlanningView } from '../components/planning/PlanningBoardTabs';
import { getPlanningPanelId, getPlanningTabId } from '../components/planning/planningTabA11y';
import { PlanningBinderRow } from '../components/planning/PlanningBinderRow';
import { SortablePlanningCard } from '../components/planning/SortablePlanningCard';
import type { PlanningBoardChapter } from '../types/api';
import '../styles/planning-board.css';

export function PlanningWorkspacePage() {
  const { runId } = useParams<{ runId: string }>();
  const queryClient = useQueryClient();
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const [view, setView] = useState<PlanningView>('corkboard');

  const {
    data,
    isLoading,
    isError,
    refetch,
  } = useQuery({
    queryKey: ['planning-board', runId],
    queryFn: () => getPlanningBoard(runId!),
    enabled: !!runId,
  });

  const reorderMutation = useMutation({
    mutationFn: (payload: { order: string[]; selectedId: string | null }) =>
      reorderPlanningBoard(runId!, payload.order, payload.selectedId, data?.artifact_id),
    onSuccess: (next) => {
      queryClient.setQueryData(['planning-board', runId], next);
    },
  });

  const chapterById = useMemo(() => {
    const map = new Map<string, PlanningBoardChapter>();
    (data?.chapters ?? []).forEach((chapter) => map.set(chapter.chapter_id, chapter));
    return map;
  }, [data?.chapters]);

  const orderedChapters = useMemo(() => (data?.chapter_order ?? []).map((id) => chapterById.get(id)).filter(Boolean) as PlanningBoardChapter[], [data?.chapter_order, chapterById]);

  const selectedId = data?.selected_chapter_id ?? orderedChapters[0]?.chapter_id ?? null;

  useEffect(() => {
    if (!data?.project_id) return;
    setCurrentProject(data.project_id);
  }, [data?.project_id, setCurrentProject]);

  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );

  const setSelected = (chapterId: string) => {
    if (!data) return;
    reorderMutation.mutate({ order: data.chapter_order, selectedId: chapterId });
  };

  const onDragEnd = (event: DragEndEvent) => {
    if (!data) return;
    const activeId = String(event.active.id);
    const overId = event.over?.id ? String(event.over.id) : null;
    const nextOrder = reorderChapterIds(data.chapter_order, activeId, overId);
    if (nextOrder === data.chapter_order) return;
    reorderMutation.mutate({ order: nextOrder, selectedId });
  };

  if (isLoading) return <LoadingSpinner message="Loading planning board…" />;

  if (isError || !data) {
    return (
      <EmptyState
        variant="error"
        title="Planning Board unavailable"
        message="Unable to load this workflow’s planning board."
        detail="Retry to restore chapter order, structure views, and planning actions."
        action={{ label: 'Retry', onClick: () => refetch() }}
      />
    );
  }

  if (!data.project_id) {
    return (
      <ProjectContextGate
        surfaceLabel="Planning Board"
        message="This planning board is not linked to a project, so the app cannot safely open project-scoped actions from it."
      />
    );
  }

  return (
    <div className="planning-workspace-page">
      <div className="page-header planning-workspace-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Planning Board</h1>
            <ModeIndicator compact />
          </div>
          <p className="page-subtitle">Organize chapter structure with focused binder, outliner, and corkboard views.</p>
          <div style={{ marginTop: 8 }}>
            <ModeAwareGuidance showGuidance={false} />
          </div>
        </div>
        <div className="page-actions">
          <Link className="btn btn-primary btn-sm" to={buildProjectPath('/workstation', data.project_id)}>
            Add Chapter
          </Link>
          <Link className="btn btn-secondary btn-sm" to={buildProjectPath('/planning', data.project_id)}>All Boards</Link>
          <Link
            className="btn btn-secondary btn-sm"
            to={buildProjectPath('/workstation', data.project_id)}
          >
            Open Writing Studio
          </Link>
        </div>
      </div>

      <div className="planning-toolbar">
        <div className="planning-toolbar-headline">
          <strong>Board view</strong>
          <span className="text-xs text-muted">Switch between Binder, Outliner, and Corkboard</span>
        </div>
        <PlanningBoardTabs view={view} onChange={setView} />
      </div>

      {view === 'binder' && (
        <div
          className="card planning-panel"
          id={getPlanningPanelId('binder')}
          role="tabpanel"
          aria-labelledby={getPlanningTabId('binder')}
        >
          <div className="card-header"><h3 className="card-title">Chapter Binder</h3></div>
          <div className="card-body planning-binder-body">
            {orderedChapters.length === 0 ? (
              <p className="planning-empty">Chapters will appear here once planning is complete. Lock your Blueprint and run a guided workflow to generate the chapter outline.</p>
            ) : null}
            {orderedChapters.map((chapter) => (
              <PlanningBinderRow
                key={chapter.chapter_id}
                chapter={chapter}
                selected={selectedId === chapter.chapter_id}
                onSelect={() => setSelected(chapter.chapter_id)}
                disabled={reorderMutation.isPending}
                projectId={data.project_id}
              />
            ))}
          </div>
        </div>
      )}

      {view === 'outliner' && (
        <div
          className="card planning-panel"
          id={getPlanningPanelId('outliner')}
          role="tabpanel"
          aria-labelledby={getPlanningTabId('outliner')}
        >
          <div className="card-header"><h3 className="card-title">Chapter Outline</h3></div>
          <div className="card-body planning-outline-body">
            {orderedChapters.map((chapter) => (
              <article
                key={chapter.chapter_id}
                className={`outline-item ${selectedId === chapter.chapter_id ? 'active' : ''}`}
                onClick={() => setSelected(chapter.chapter_id)}
                role="button"
                tabIndex={0}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' || event.key === ' ') {
                    event.preventDefault();
                    setSelected(chapter.chapter_id);
                  }
                }}
              >
                <h4>Chapter {chapter.chapter_number}: {chapter.title}</h4>
                <p>{chapter.summary}</p>
                <p className="text-sm text-muted">POV: {chapter.pov_character} · Beat: {chapter.emotional_arc} · {chapter.word_count_target.toLocaleString()} words</p>
                <div className="outline-item-actions">
                  <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/workstation', data.project_id)}>
                    Open chapter work
                  </Link>
                </div>
              </article>
            ))}
          </div>
        </div>
      )}

      {view === 'corkboard' && (
        <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={onDragEnd}>
          <SortableContext items={data.chapter_order} strategy={verticalListSortingStrategy}>
            <section
              className="cork-grid"
              data-testid="cork-grid"
              id={getPlanningPanelId('corkboard')}
              role="tabpanel"
              aria-labelledby={getPlanningTabId('corkboard')}
            >
              {orderedChapters.length === 0 ? (
                <p className="planning-empty">Corkboard cards will appear here once planning generates your chapter outline.</p>
              ) : null}
              {orderedChapters.map((chapter) => (
                <SortablePlanningCard
                  key={chapter.chapter_id}
                  chapter={chapter}
                  selected={selectedId === chapter.chapter_id}
                  onSelect={() => setSelected(chapter.chapter_id)}
                  projectId={data.project_id}
                />
              ))}
            </section>
          </SortableContext>
        </DndContext>
      )}
    </div>
  );
}
