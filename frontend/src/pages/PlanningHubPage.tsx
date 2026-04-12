import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import {
  DndContext,
  PointerSensor,
  KeyboardSensor,
  closestCenter,
  useSensor,
  useSensors,
  type DragEndEvent,
} from '@dnd-kit/core';
import {
  SortableContext,
  sortableKeyboardCoordinates,
  useSortable,
  verticalListSortingStrategy,
} from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import {
  getArtifacts,
  getPlanningBoards,
  getPlanningGrid,
  reorderPlanningRows,
  updatePlanningRow,
  bootstrapChapterPackets,
} from '../api/client';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { Badge } from '../components/shared/Badge';
import ModeIndicator from '../components/shared/ModeIndicator';
import ModeAwareGuidance from '../components/shared/ModeAwareGuidance';
import { ProjectContextGate } from '../components/shared/ProjectContextGate';
import { useProjectHandoffState } from '../hooks/useProjectHandoffState';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import { classifyApiError, describeApiError } from '../utils/apiErrors';
import { PlanningBoardTabs, type PlanningView } from '../components/planning/PlanningBoardTabs';
import { getPlanningPanelId, getPlanningTabId } from '../components/planning/planningTabA11y';
import { reorderChapterIds } from '../utils/planning';
import { useAppStore } from '../store/appStore';
import type { PlanningRow } from '../types/api';
import { formatPersistenceMode, formatSpecLockLabel } from '../utils/displayLabels';
import '../styles/planning-board.css';

/* ------------------------------------------------------------------ */
/*  Inline card for corkboard view (PlanningRow-based)                  */
/* ------------------------------------------------------------------ */

interface SortableRowCardProps {
  row: PlanningRow;
  selected: boolean;
  onSelect: () => void;
  reorderEnabled: boolean;
  reorderDisabledReason?: string | null;
  projectId: string;
  dense: boolean;
}

function SortableRowCard({
  row,
  selected,
  onSelect,
  reorderEnabled,
  reorderDisabledReason,
  projectId,
  dense,
}: SortableRowCardProps) {
  const {
    attributes,
    listeners,
    setNodeRef,
    setActivatorNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id: row.id });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.84 : 1,
  };

  return (
    <article
      ref={setNodeRef}
      style={style}
      className={`cork-card ${selected ? 'selected' : ''} ${isDragging ? 'dragging' : ''}`}
    >
      <header className="cork-card-header">
        <div>
          <div className="cork-card-kicker">Chapter {row.chapter_number}</div>
          <h4>{row.title || <em style={{ opacity: 0.5 }}>Untitled</em>}</h4>
        </div>
        <button
          ref={setActivatorNodeRef}
          type="button"
          className="cork-card-drag-handle"
          aria-label={reorderEnabled ? `Reorder chapter ${row.chapter_number}` : `Reordering unavailable for chapter ${row.chapter_number}`}
          disabled={!reorderEnabled}
          title={!reorderEnabled ? reorderDisabledReason ?? 'Reordering is unavailable until the Blueprint is locked.' : undefined}
          {...(reorderEnabled ? attributes : {})}
          {...(reorderEnabled ? listeners : {})}
        >
          ⋮⋮
        </button>
      </header>
      <button className="cork-card-select" onClick={onSelect}>
        {!dense && row.notes && <p>{row.notes}</p>}
        <div className="cork-meta">
          {row.pov && <>POV: {row.pov} · </>}
          {row.structure_role && <>Beat: {row.structure_role} · </>}
          {row.target_words ? `${row.target_words.toLocaleString()} words` : null}
        </div>
        {row.status && <div className="cork-meta" style={{ marginTop: 2 }}>Status: {row.status}</div>}
      </button>
      <div className="cork-card-actions">
        <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/workstation', projectId)}>Open chapter work</Link>
      </div>
    </article>
  );
}

/* ------------------------------------------------------------------ */
/*  Inline row for binder list view (PlanningRow-based)                 */
/* ------------------------------------------------------------------ */

interface BinderRowProps {
  row: PlanningRow;
  selected: boolean;
  onSelect: () => void;
  projectId: string;
}

function BinderRow({ row, selected, onSelect, projectId }: BinderRowProps) {
  return (
    <div className={`planning-binder-row ${selected ? 'active' : ''}`}>
      <button
        className="planning-binder-row-main"
        onClick={onSelect}
        aria-pressed={selected}
      >
        <div className="planning-binder-row-primary">
          <strong>Chapter {row.chapter_number}</strong>
          <h4>{row.title || <em style={{ opacity: 0.5 }}>Untitled</em>}</h4>
        </div>
        <div className="planning-binder-row-meta">
          {row.pov && <span>POV: {row.pov}</span>}
          {row.structure_role && <span>Beat: {row.structure_role}</span>}
          {row.target_words ? <span>{row.target_words.toLocaleString()} words</span> : null}
        </div>
      </button>
      <div className="planning-binder-row-actions">
        <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/workstation', projectId)}>
          Open chapter work
        </Link>
        <span className="planning-binder-row-chevron" aria-hidden>→</span>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  Inline row editor (for outliner view)                               */
/* ------------------------------------------------------------------ */

interface OutlinerRowProps {
  row: PlanningRow;
  selected: boolean;
  onSelect: () => void;
  onSave: (updates: Partial<PlanningRow>) => void;
  saving: boolean;
  editable: boolean;
  disabledReason?: string | null;
  projectId: string;
}

function OutlinerRow({
  row,
  selected,
  onSelect,
  onSave,
  saving,
  editable,
  disabledReason,
  projectId,
}: OutlinerRowProps) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState<Partial<PlanningRow>>({});
  const draftDirty = Object.keys(draft).some((key) => draft[key as keyof PlanningRow] !== row[key as keyof PlanningRow]);

  const startEdit = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (!editable) return;
    setDraft({ title: row.title, pov: row.pov, structure_role: row.structure_role, target_words: row.target_words, notes: row.notes });
    setEditing(true);
  };

  const save = () => {
    onSave(draft);
    setEditing(false);
    setDraft({});
  };

  return (
    <article
      className={`outline-item ${selected ? 'active' : ''}`}
      onClick={onSelect}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onSelect(); } }}
    >
      {editing ? (
        <div onClick={(e) => e.stopPropagation()} style={{ display: 'grid', gap: '0.5rem' }}>
          <div className="outline-save-banner" data-testid={`save-required-${row.id}`}>
            <strong>Save required.</strong> Changes are local until you save this chapter.
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
            <label>
              <div className="text-xs" style={{ fontWeight: 600, marginBottom: 2 }}>Title</div>
              <input
                className="input"
                value={draft.title ?? ''}
                onChange={(e) => setDraft((d) => ({ ...d, title: e.target.value }))}
                style={{ fontSize: '0.85rem' }}
              />
            </label>
            <label>
              <div className="text-xs" style={{ fontWeight: 600, marginBottom: 2 }}>POV</div>
              <input
                className="input"
                value={draft.pov ?? ''}
                onChange={(e) => setDraft((d) => ({ ...d, pov: e.target.value }))}
                style={{ fontSize: '0.85rem' }}
              />
            </label>
            <label>
              <div className="text-xs" style={{ fontWeight: 600, marginBottom: 2 }}>Structure Role</div>
              <input
                className="input"
                value={draft.structure_role ?? ''}
                onChange={(e) => setDraft((d) => ({ ...d, structure_role: e.target.value }))}
                style={{ fontSize: '0.85rem' }}
              />
            </label>
            <label>
              <div className="text-xs" style={{ fontWeight: 600, marginBottom: 2 }}>Target Words</div>
              <input
                className="input"
                type="number"
                value={draft.target_words ?? ''}
                onChange={(e) => setDraft((d) => ({ ...d, target_words: Number(e.target.value) || 0 }))}
                style={{ fontSize: '0.85rem' }}
              />
            </label>
          </div>
          <label>
            <div className="text-xs" style={{ fontWeight: 600, marginBottom: 2 }}>Notes</div>
            <textarea
              className="input"
              rows={2}
              value={draft.notes ?? ''}
              onChange={(e) => setDraft((d) => ({ ...d, notes: e.target.value }))}
              style={{ fontSize: '0.85rem', resize: 'vertical' }}
            />
          </label>
          <div className="flex gap-2" style={{ marginTop: 2 }}>
            <button className="btn btn-primary btn-sm" disabled={saving || !draftDirty} onClick={save}>
              {saving ? 'Saving…' : 'Save chapter'}
            </button>
            <button className="btn btn-ghost btn-sm" onClick={() => setDraft({ title: row.title, pov: row.pov, structure_role: row.structure_role, target_words: row.target_words, notes: row.notes })} disabled={!draftDirty}>Undo draft</button>
            <button className="btn btn-ghost btn-sm" onClick={() => { setEditing(false); setDraft({}); }}>Discard</button>
          </div>
        </div>
      ) : (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <h4>Chapter {row.chapter_number}: {row.title || <em style={{ opacity: 0.5 }}>Untitled</em>}</h4>
            <button
              className="btn btn-ghost btn-sm"
              onClick={startEdit}
              disabled={!editable}
              title={!editable ? disabledReason ?? 'Editing is unavailable until the Blueprint is locked.' : undefined}
              style={{ marginLeft: 8, flexShrink: 0 }}
            >
              Edit chapter
            </button>
          </div>
          {row.notes && <p className="text-sm" style={{ marginTop: 4 }}>{row.notes}</p>}
          <p className="text-sm text-muted" style={{ marginTop: 4 }}>
            {row.pov && <>POV: {row.pov}</>}
            {row.pov && row.structure_role && ' · '}
            {row.structure_role ? <>Beat: {row.structure_role}</> : null}
            {(row.pov || row.structure_role) && row.target_words ? ' · ' : ''}
            {row.target_words ? `${row.target_words.toLocaleString()} words` : null}
          </p>
          <div className="outline-item-actions">
            <Link className="btn btn-ghost btn-sm" to={buildProjectPath('/workstation', projectId)}>
              Open chapter work
            </Link>
          </div>
          {!editable && (
            <p className="text-xs text-muted" style={{ marginTop: 6 }}>
              {disabledReason ?? 'Lock the Blueprint to edit planning rows.'}
            </p>
          )}
        </>
      )}
    </article>
  );
}

/* ------------------------------------------------------------------ */
/*  Main page component                                                  */
/* ------------------------------------------------------------------ */

export function PlanningHubPage() {
  const {
    currentProjectId,
    currentProjectTitle,
    requestedProjectId,
    resolution,
    hasProject,
  } = useResolvedProject();
  const addToast = useAppStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const { handoff, isSpecLocked, planningPersistence } = useProjectHandoffState(currentProjectId);

  const [view, setView] = useState<PlanningView>('corkboard');
  const [selectedRowId, setSelectedRowId] = useState<string | null>(null);
  const [showBoardHistory, setShowBoardHistory] = useState(false);
  const [savingRowId, setSavingRowId] = useState<string | null>(null);
  const [denseView, setDenseView] = useState(false);
  const [collapsedRows, setCollapsedRows] = useState<Record<string, boolean>>({});

  // Fetch planning grid (project-scoped, always available)
  const gridQuery = useQuery({
    queryKey: ['planning-grid', currentProjectId],
    queryFn: () => getPlanningGrid({ projectId: currentProjectId ?? '' }),
    enabled: hasProject,
  });

  // Fetch run-specific boards for the history section
  const boardsQuery = useQuery({
    queryKey: ['planning-boards', currentProjectId],
    queryFn: () => getPlanningBoards(currentProjectId),
    enabled: hasProject,
  });

  // Check whether a Blueprint spec artifact exists — required before seeding the board.
  const specCheckQuery = useQuery({
    queryKey: ['planning-spec-check', currentProjectId],
    queryFn: () => getArtifacts(currentProjectId ? { project_id: currentProjectId } : undefined),
    enabled: hasProject,
    staleTime: 30_000,
  });
  const specExists = (specCheckQuery.data?.artifacts ?? []).some((a) => a.type === 'novel_spec');

  const rows: PlanningRow[] = gridQuery.data?.rows ?? [];
  const planningUnavailable = classifyApiError(gridQuery.error) === 'feature_unavailable';
  const rowOrder = gridQuery.data?.canonical_order ?? rows.map((r) => r.id);
  const orderedRows = rowOrder
    .map((id) => rows.find((r) => r.id === id))
    .filter(Boolean) as PlanningRow[];
  const boards = boardsQuery.data?.planning_boards ?? [];
  const planningPersistenceState = formatPersistenceMode(planningPersistence);
  const planningPersistenceVariant = planningPersistence === 'explicit_save' ? 'warning' : planningPersistenceState.variant;
  const planningEditable = planningPersistence === 'explicit_save';
  const planningBlockedReason = handoff?.actions?.lock_blueprint?.reasons?.[0]
    ?? handoff?.draft_blockers?.[0]
    ?? 'Lock the Blueprint before editing the Planning Board.';
  const reorderEnabled = planningEditable && (gridQuery.data?.reorder_enabled ?? true);
  const reorderDisabledReason = !planningEditable
    ? planningBlockedReason
    : gridQuery.data?.reorder_disabled_reason ?? null;

  // DnD sensors
  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );

  // Bootstrap mutation (seeds planning rows from Blueprint)
  const bootstrapMutation = useMutation({
    mutationFn: () => bootstrapChapterPackets(currentProjectId!),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-grid', currentProjectId] });
      addToast('Planning board seeded from Blueprint.', 'success');
    },
    onError: (error: Error) => {
      addToast(describeApiError(error, `Failed to seed planning board: ${error.message}`), 'error');
    },
  });

  // Reorder mutation
  const reorderMutation = useMutation({
    mutationFn: (orderedIds: string[]) =>
      reorderPlanningRows(orderedIds, { projectId: currentProjectId ?? '' }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-grid', currentProjectId] });
    },
    onError: (error: Error) => {
      addToast(describeApiError(error, `Reorder failed: ${error.message}`), 'error');
    },
  });

  // Row update mutation
  const updateMutation = useMutation({
    mutationFn: ({ rowId, updates }: { rowId: string; updates: Partial<PlanningRow> }) =>
      updatePlanningRow(rowId, updates, { projectId: currentProjectId ?? '' }),
    onSuccess: () => {
      setSavingRowId(null);
      queryClient.invalidateQueries({ queryKey: ['planning-grid', currentProjectId] });
      addToast('Chapter updated.', 'success');
    },
    onError: (error: Error) => {
      setSavingRowId(null);
      addToast(describeApiError(error, `Failed to save chapter: ${error.message}`), 'error');
    },
  });

  const handleDragEnd = (event: DragEndEvent) => {
    if (!reorderEnabled) return;
    const activeId = String(event.active.id);
    const overId = event.over?.id ? String(event.over.id) : null;
    const nextOrder = reorderChapterIds(rowOrder, activeId, overId);
    if (nextOrder === rowOrder) return;
    reorderMutation.mutate(nextOrder);
  };

  const handleRowSave = (rowId: string, updates: Partial<PlanningRow>) => {
    setSavingRowId(rowId);
    updateMutation.mutate({ rowId, updates });
  };

  const toggleRowCollapsed = (rowId: string) => {
    setCollapsedRows((current) => ({ ...current, [rowId]: !current[rowId] }));
  };

  /* -------- Loading / error / no-project states -------- */

  if (resolution === 'resolving' || gridQuery.isLoading) {
    return <LoadingSpinner message="Loading Planning Board…" />;
  }

  if (!hasProject) {
    return (
      <ProjectContextGate
        surfaceLabel="Planning Board"
        invalidProjectId={resolution === 'invalid' ? requestedProjectId : null}
      />
    );
  }

  if (gridQuery.isError) {
    const kind = classifyApiError(gridQuery.error);
    return (
      <EmptyState
        variant="error"
        title={planningUnavailable ? 'Planning Board unavailable' : "Couldn't load Planning Board"}
        message={planningUnavailable
          ? 'This project does not expose the Planning Board endpoint yet.'
          : 'Planning Board could not be loaded for this project.'}
        detail={kind === 'fetch_failed'
          ? 'Retry to restore chapter order, structure views, and planning actions.'
          : 'This is not an empty board; this feature is currently unavailable.'}
        action={{ label: 'Retry', onClick: () => gridQuery.refetch() }}
      />
    );
  }

  /* -------- Main render -------- */

  return (
    <div className="planning-workspace-page">
      {/* Header */}
      <div className="page-header planning-workspace-header">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="page-title">Planning Board</h1>
            <ModeIndicator compact />
            <Badge
              label={`Blueprint ${formatSpecLockLabel(isSpecLocked).toLowerCase()}`}
              variant={isSpecLocked ? 'success' : 'warning'}
            />
            <Badge
              label={planningPersistenceState.label}
              variant={planningPersistenceVariant}
              title={planningPersistenceState.description}
            />
          </div>
          <p className="page-subtitle">
            {currentProjectTitle ?? currentProjectId}
            {' — '}
            Sequence and shape your chapter structure — derived from your Blueprint's chapter outline.
          </p>
          <p className="text-sm text-muted" style={{ marginTop: '0.375rem' }}>
            {planningPersistenceState.description}
          </p>
        </div>
        <div className="page-actions">
          <Link
            className="btn btn-secondary btn-sm"
            to={buildProjectPath('/workstation', currentProjectId)}
          >
            Open Writing Studio
          </Link>
          <Link
            className="btn btn-secondary btn-sm"
            to={buildProjectPath('/blueprint', currentProjectId)}
          >
            Blueprint
          </Link>
        </div>
      </div>

      <ModeAwareGuidance showGuidance={false} />
      {!planningEditable && (
        <div className="dashboard-alert dashboard-alert--warning mb-4" data-testid="planning-read-only-alert">
          <strong>Planning Board is read-only.</strong> The Planning Board is downstream from your Blueprint.{' '}{planningBlockedReason}
        </div>
      )}

      {/* Empty state */}
      {orderedRows.length === 0 ? (
        <div className="card planning-empty-state-card" data-testid="planning-grid-empty">
          <div className="card-body">
            <h3>No chapters planned yet</h3>
            {specExists && planningEditable ? (
              <>
                <p className="text-sm text-muted" style={{ marginBottom: 8 }}>
                  Your Blueprint is ready. Seed the Planning Board to import chapter structure
                  from the Blueprint and start ordering and shaping your story arc.
                </p>
                <div className="flex gap-2" style={{ marginTop: 12 }}>
                  <button
                    className="btn btn-primary btn-sm"
                    data-testid="seed-from-blueprint-btn"
                    disabled={bootstrapMutation.isPending || !currentProjectId}
                    onClick={() => bootstrapMutation.mutate()}
                  >
                    {bootstrapMutation.isPending ? 'Seeding…' : 'Seed from Blueprint'}
                  </button>
                  <Link className="btn btn-secondary btn-sm" to={buildProjectPath('/new-run', currentProjectId)}>
                    Start a Guided Workflow
                  </Link>
                </div>
              </>
            ) : specExists ? (
              <>
                <p className="text-sm text-muted" style={{ marginBottom: 8 }}>
                  Your Blueprint exists, but the Planning Board stays read-only until the Blueprint is locked.
                  Lock the governing Blueprint first, then return here to seed and edit chapters.
                </p>
                <div className="flex gap-2" style={{ marginTop: 12 }}>
                  <Link
                    className="btn btn-primary btn-sm"
                    data-testid="go-lock-blueprint-btn"
                    to={buildProjectPath('/blueprint', currentProjectId)}
                  >
                    Review Blueprint
                  </Link>
                  <Link className="btn btn-secondary btn-sm" to={buildProjectPath('/new-run', currentProjectId)}>
                    Start a Guided Workflow
                  </Link>
                </div>
              </>
            ) : (
              <>
                <p className="text-sm text-muted" style={{ marginBottom: 8 }}>
                  The Planning Board is seeded from your Blueprint. Create a Blueprint first,
                  then return here to import chapter structure.
                </p>
                <div className="flex gap-2" style={{ marginTop: 12 }}>
                  <Link
                    className="btn btn-primary btn-sm"
                    data-testid="go-to-blueprint-btn"
                    to={buildProjectPath('/blueprint', currentProjectId)}
                  >
                    Go to Blueprint
                  </Link>
                  <Link className="btn btn-secondary btn-sm" to={buildProjectPath('/new-run', currentProjectId)}>
                    Start a Guided Workflow
                  </Link>
                </div>
              </>
            )}
          </div>
        </div>
      ) : (
        <>
          {/* Tab switcher */}
          <div className="planning-toolbar">
            <div className="planning-toolbar-headline">
              <strong>Board view</strong>
              <span className="text-xs text-muted">Switch layout, control density, and jump into chapter work.</span>
            </div>
            <PlanningBoardTabs view={view} onChange={setView} />
            <div className="planning-toolbar-actions">
              <button className="btn btn-ghost btn-sm" onClick={() => setDenseView((value) => !value)}>
                {denseView ? 'Comfort spacing' : 'Dense summaries'}
              </button>
              <button
                className="btn btn-ghost btn-sm"
                onClick={() => setCollapsedRows(orderedRows.reduce<Record<string, boolean>>((acc, row) => ({ ...acc, [row.id]: true }), {}))}
              >
                Collapse all
              </button>
              <button className="btn btn-ghost btn-sm" onClick={() => setCollapsedRows({})}>Expand all</button>
              <Link className="btn btn-primary btn-sm" to={buildProjectPath('/workstation', currentProjectId)}>Add Chapter</Link>
            </div>
          </div>

          {/* Binder view */}
          {view === 'binder' && (
            <div
              className="card planning-panel"
              id={getPlanningPanelId('binder')}
              role="tabpanel"
              aria-labelledby={getPlanningTabId('binder')}
              data-testid="planning-binder-panel"
            >
              <div className="card-header">
                <h3 className="card-title">Chapter Binder</h3>
                <span className="text-xs text-muted">{orderedRows.length} chapters</span>
              </div>
              <div className="card-body planning-binder-body">
                {orderedRows.map((row) => (
                  <div key={row.id} className="planning-row-stack">
                    <div className="planning-row-stack-header">
                      <button className="btn btn-ghost btn-sm" onClick={() => toggleRowCollapsed(row.id)}>
                        {collapsedRows[row.id] ? 'Expand' : 'Collapse'}
                      </button>
                    </div>
                    {!collapsedRows[row.id] && (
                      <BinderRow
                        row={row}
                        selected={selectedRowId === row.id}
                        onSelect={() => setSelectedRowId(row.id)}
                        projectId={currentProjectId!}
                      />
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Outliner view */}
          {view === 'outliner' && (
            <div
              className="card planning-panel"
              id={getPlanningPanelId('outliner')}
              role="tabpanel"
              aria-labelledby={getPlanningTabId('outliner')}
              data-testid="planning-outliner-panel"
            >
              <div className="card-header">
                <h3 className="card-title">Chapter Outline</h3>
                <span className="text-xs text-muted">{orderedRows.length} chapters · click Edit to update</span>
              </div>
              <div className="card-body planning-outline-body">
                {orderedRows.map((row) => (
                  <div key={row.id} className="planning-row-stack">
                    <div className="planning-row-stack-header">
                      <button className="btn btn-ghost btn-sm" onClick={() => toggleRowCollapsed(row.id)}>
                        {collapsedRows[row.id] ? 'Expand' : 'Collapse'}
                      </button>
                    </div>
                    {!collapsedRows[row.id] && (
                      <OutlinerRow
                        row={row}
                        selected={selectedRowId === row.id}
                        onSelect={() => setSelectedRowId(row.id)}
                        onSave={(updates) => handleRowSave(row.id, updates)}
                        saving={savingRowId === row.id && updateMutation.isPending}
                        editable={planningEditable}
                        disabledReason={planningBlockedReason}
                        projectId={currentProjectId!}
                      />
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Corkboard view */}
          {view === 'corkboard' && (
            <DndContext
              sensors={sensors}
              collisionDetection={closestCenter}
              onDragEnd={handleDragEnd}
            >
              <SortableContext items={rowOrder} strategy={verticalListSortingStrategy}>
                <section
                  className="cork-grid"
                  data-testid="cork-grid"
                  id={getPlanningPanelId('corkboard')}
                  role="tabpanel"
                  aria-labelledby={getPlanningTabId('corkboard')}
                >
                  {orderedRows.map((row) => (
                    <div key={row.id} className="planning-row-stack">
                      <div className="planning-row-stack-header">
                        <button className="btn btn-ghost btn-sm" onClick={() => toggleRowCollapsed(row.id)}>
                          {collapsedRows[row.id] ? 'Expand' : 'Collapse'}
                        </button>
                      </div>
                      {!collapsedRows[row.id] && (
                        <SortableRowCard
                          row={row}
                          selected={selectedRowId === row.id}
                          onSelect={() => setSelectedRowId(row.id)}
                          reorderEnabled={reorderEnabled}
                          reorderDisabledReason={reorderDisabledReason}
                          projectId={currentProjectId!}
                          dense={denseView}
                        />
                      )}
                    </div>
                  ))}
                </section>
              </SortableContext>
            </DndContext>
          )}
        </>
      )}

      {/* Board History — secondary, collapsible */}
      {boards.length > 0 && (
        <div className="card mb-4" style={{ marginTop: '1rem' }}>
          <div
            className="card-header"
            style={{ cursor: 'pointer' }}
            role="button"
            tabIndex={0}
            onClick={() => setShowBoardHistory((v) => !v)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                setShowBoardHistory((v) => !v);
              }
            }}
            aria-expanded={showBoardHistory}
          >
            <h3 className="card-title">Workflow Planning Boards ({boards.length})</h3>
            <span
              style={{
                transform: showBoardHistory ? 'rotate(180deg)' : 'rotate(0)',
                transition: 'transform 0.15s',
              }}
            >
              ▾
            </span>
          </div>
          {showBoardHistory && (
            <div className="card-body">
              <p className="text-xs text-muted" style={{ marginBottom: 8 }}>
                These boards were generated during guided workflows. Open one to see the full corkboard view for that run.
              </p>
              {boards.map((board) => (
                <div
                  key={board.artifact_id}
                  className="flex items-center justify-between"
                  style={{ padding: '0.5rem 0', borderBottom: '1px solid var(--color-border, #e5e7eb)' }}
                >
                  <div>
                    <div className="text-sm" style={{ fontWeight: 600 }}>{board.branch_label ?? board.run_id}</div>
                    {board.summary && (
                      <div className="text-xs text-muted">{board.summary}</div>
                    )}
                  </div>
                  <Link
                    className="btn btn-ghost btn-sm"
                    to={buildProjectPath(`/runs/${encodeURIComponent(board.run_id)}/planning`, currentProjectId)}
                  >
                    Open
                  </Link>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
