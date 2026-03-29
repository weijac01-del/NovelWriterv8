import { useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { DndContext, PointerSensor, KeyboardSensor, closestCenter, useSensor, useSensors, type DragEndEvent } from '@dnd-kit/core';
import { arrayMove, SortableContext, sortableKeyboardCoordinates, verticalListSortingStrategy, useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { getPlanningBoard, reorderPlanningBoard } from '../api/client';
import type { PlanningBoardChapter } from '../types/api';

export function reorderChapterIds(currentOrder: string[], activeId: string, overId: string | null): string[] {
  if (!overId || activeId === overId) return currentOrder;
  const oldIndex = currentOrder.indexOf(activeId);
  const newIndex = currentOrder.indexOf(overId);
  if (oldIndex < 0 || newIndex < 0) return currentOrder;
  return arrayMove(currentOrder, oldIndex, newIndex);
}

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
    </article>
  );
}

export function PlanningWorkspacePage() {
  const { runId } = useParams<{ runId: string }>();
  const queryClient = useQueryClient();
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

  if (isLoading) return <div>Loading Planning Board…</div>;

  if (isError || !data) {
    return (
      <div className="error-state">
        <div className="error-state-icon">⚠️</div>
        <p className="error-state-message">Unable to load the Planning Board for this workflow.</p>
        <button className="btn btn-secondary" onClick={() => refetch()}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Planning Board</h1>
          <p className="text-sm text-muted">Binder, outliner, and corkboard over the same canonical chapter structure.</p>
        </div>
        <div className="page-actions">
          <Link className="btn btn-secondary" to="/planning">All Planning Boards</Link>
          <Link className="btn btn-secondary" to="/workstation">Writing Studio</Link>
        </div>
      </div>

      <div className="tabs-list" role="tablist" aria-label="planning views">
        {(['binder', 'outliner', 'corkboard'] as const).map((candidate) => (
          <button key={candidate} className={`tab ${view === candidate ? 'active' : ''}`} onClick={() => setView(candidate)}>{candidate}</button>
        ))}
      </div>

      {view === 'binder' && (
        <div className="card">
          <div className="card-header"><h3 className="card-title">Binder</h3></div>
          <div className="card-body">
            {orderedChapters.length === 0 ? (
              <p className="text-sm text-muted">No chapters are available yet. Complete planning first.</p>
            ) : null}
            {orderedChapters.map((chapter) => (
              <button
                key={chapter.chapter_id}
                className={`binder-row ${selectedId === chapter.chapter_id ? 'active' : ''}`}
                onClick={() => setSelected(chapter.chapter_id)}
                disabled={reorderMutation.isPending}
              >
                <strong>Ch {chapter.chapter_number}</strong> — {chapter.title} <span className="text-muted">({chapter.emotional_arc})</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {view === 'outliner' && (
        <div className="card">
          <div className="card-header"><h3 className="card-title">Outliner</h3></div>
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
                <p className="text-sm text-muted">No corkboard cards yet. Planning artifacts will appear here.</p>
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
