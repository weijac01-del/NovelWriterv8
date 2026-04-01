import { useEffect, useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { DndContext, PointerSensor, KeyboardSensor, closestCenter, useSensor, useSensors, type DragEndEvent } from '@dnd-kit/core';
import { SortableContext, sortableKeyboardCoordinates, verticalListSortingStrategy, useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { getPlanningBoard, reorderPlanningBoard } from '../api/client';
import type { PlanningBoardChapter } from '../types/api';
import { reorderChapterIds } from '../utils/planning';
import { useAppStore } from '../store/appStore';
import { buildProjectPath } from '../utils/projectRoutes';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import ModeIndicator from '../components/shared/ModeIndicator';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';

function SortableCard({ chapter, selected, onSelect }: { chapter: PlanningBoardChapter; selected: boolean; onSelect: () => void }) {
  const { attributes, listeners, setNodeRef, transform, transition, isDragging } = useSortable({ id: chapter.chapter_id });
  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.75 : 1,
  };
  return (
    <article
      ref={setNodeRef}
      style={style}
      className={`cork-card ${selected ? 'selected' : ''}`}
      onClick={onSelect}
      {...attributes}
      {...listeners}
    >
      <header>
        <div className="cork-card-kicker">Chapter {chapter.chapter_number}</div>
        <h4>{chapter.title}</h4>
      </header>
      <p>{chapter.summary}</p>
      <div className="cork-meta">POV: {chapter.pov_character} · Target: {chapter.word_count_target.toLocaleString()} words</div>
      <ul>
        {chapter.key_events.slice(0, 3).map((event) => <li key={event}>{event}</li>)}
      </ul>
      <div className="cork-card-hint">Drag to reorder</div>
    </article>
  );
}

export function PlanningWorkspacePage() {
  const { runId } = useParams<{ runId: string }>();
  const queryClient = useQueryClient();
  const setCurrentProject = useAppStore((s) => s.setCurrentProject);
  const [view, setView] = useState<'binder' | 'outliner' | 'corkboard'>('corkboard');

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
    reorderMutation.mutate({ order: nextOrder, selectedId: selectedId });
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
      <div className="page-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Planning Board</h1>
            <ModeIndicator compact />
          </div>
          <p className="page-subtitle">Organize chapter structure with focused binder, outliner, and corkboard views.</p>
          <div style={{ marginTop: 8 }}>
            <ModeAwareGuidance />
          </div>
        </div>
        <div className="page-actions">
          <Link className="btn btn-secondary btn-sm" to={buildProjectPath('/planning', data.project_id)}>All Boards</Link>
          <Link
            className="btn btn-secondary btn-sm"
            to={buildProjectPath('/workstation', data.project_id, { tab: 'planning' })}
          >
            Writing Studio
          </Link>
        </div>
      </div>

      <div className="planning-toolbar">
        <div className="planning-view-tabs" role="tablist" aria-label="planning views">
          {(['binder', 'outliner', 'corkboard'] as const).map((candidate) => (
            <button
              key={candidate}
              className={`planning-view-tab ${view === candidate ? 'active' : ''}`}
              onClick={() => setView(candidate)}
              role="tab"
              aria-selected={view === candidate}
            >
              {candidate}
            </button>
          ))}
        </div>
        <p className="planning-toolbar-hint">Select a view to inspect structure, details, or sequence.</p>
      </div>

      {view === 'binder' && (
        <div className="card planning-panel">
          <div className="card-header"><h3 className="card-title">Chapter Binder</h3></div>
          <div className="card-body">
            {orderedChapters.length === 0 ? (
              <p className="planning-empty">No chapters are available yet. Complete planning first.</p>
            ) : null}
            {orderedChapters.map((chapter) => (
              <button
                key={chapter.chapter_id}
                className={`binder-row ${selectedId === chapter.chapter_id ? 'active' : ''}`}
                onClick={() => setSelected(chapter.chapter_id)}
                disabled={reorderMutation.isPending}
              >
                <div>
                  <strong>Ch {chapter.chapter_number}</strong> — {chapter.title}
                  <div className="binder-row-meta">Arc: {chapter.emotional_arc} • {chapter.word_count_target.toLocaleString()} words</div>
                </div>
                <span className="binder-row-chevron">›</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {view === 'outliner' && (
        <div className="card planning-panel">
          <div className="card-header"><h3 className="card-title">Chapter Outline</h3></div>
          <div className="card-body">
            {orderedChapters.map((chapter) => (
              <div key={chapter.chapter_id} className="outline-item">
                <h4>Chapter {chapter.chapter_number}: {chapter.title}</h4>
                <p>{chapter.summary}</p>
                <p className="text-sm text-muted">POV {chapter.pov_character} · {chapter.word_count_target.toLocaleString()} words</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {view === 'corkboard' && (
        <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={onDragEnd}>
          <SortableContext items={data.chapter_order} strategy={verticalListSortingStrategy}>
            <section className="cork-grid" data-testid="cork-grid">
              {orderedChapters.length === 0 ? (
                <p className="planning-empty">No corkboard cards yet. Planning artifacts will appear here.</p>
              ) : null}
              {orderedChapters.map((chapter) => (
                <SortableCard
                  key={chapter.chapter_id}
                  chapter={chapter}
                  selected={selectedId === chapter.chapter_id}
                  onSelect={() => setSelected(chapter.chapter_id)}
                />
              ))}
            </section>
          </SortableContext>
        </DndContext>
      )}
    </div>
  );
}
