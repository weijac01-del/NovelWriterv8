import { useEffect, useMemo, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Tree } from 'react-arborist';
import { AgGridReact } from '@ag-grid-community/react';
import { ClientSideRowModelModule } from '@ag-grid-community/client-side-row-model';
import type { ColDef, RowDragEndEvent } from '@ag-grid-community/core';
import Editor from '@monaco-editor/react';
import { useNavigate } from 'react-router-dom';
import {
  getArtifactDetail,
  getPlanningGrid,
  getWorkstationGraph,
  reorderBinderNodes,
  reorderPlanningRows,
  renameBinderNode,
  saveArtifact,
  updatePlanningRow,
  validateArtifact,
} from '../api/client';
import type { PlanningRow, ValidationError, WorkstationBinderNode } from '../types/api';
import { useAppStore } from '../store/appStore';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { ValidationCallout } from '../components/shared/ValidationCallout';

interface BinderNodeData extends WorkstationBinderNode {
  children?: BinderNodeData[];
}

function buildTree(nodes: WorkstationBinderNode[], rootId: string): BinderNodeData[] {
  const map = new Map<string, BinderNodeData>();
  nodes.forEach((node) => map.set(node.id, { ...node, children: [] }));
  const roots: BinderNodeData[] = [];
  map.forEach((node) => {
    if (node.id === rootId) return;
    if (node.parent_id && map.has(node.parent_id)) {
      map.get(node.parent_id)?.children?.push(node);
    } else {
      roots.push(node);
    }
  });
  return roots;
}

function reorderWithinParent(ids: string[], moving: string[], index: number): string[] {
  const movingSet = new Set(moving);
  const withoutMoving = ids.filter((id) => !movingSet.has(id));
  const insertionIndex = Math.max(0, Math.min(index, withoutMoving.length));
  return [
    ...withoutMoving.slice(0, insertionIndex),
    ...moving,
    ...withoutMoving.slice(insertionIndex),
  ];
}

export function WorkstationPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const addToast = useAppStore((s) => s.addToast);
  const [selectedNode, setSelectedNode] = useState<WorkstationBinderNode | null>(null);
  const [selectedSpecId, setSelectedSpecId] = useState('SPEC-000001');
  const [sortBy, setSortBy] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [rawText, setRawText] = useState('');
  const [jsonError, setJsonError] = useState<string | null>(null);
  const [createRevision, setCreateRevision] = useState(false);
  const [validationErrors, setValidationErrors] = useState<ValidationError[]>([]);

  const graphQuery = useQuery({
    queryKey: ['workstation-graph'],
    queryFn: () => getWorkstationGraph(),
  });

  const treeData = useMemo(() => {
    if (!graphQuery.data) return [];
    return buildTree(graphQuery.data.nodes, graphQuery.data.root_id);
  }, [graphQuery.data]);

  const artifactId = selectedNode?.artifact_id ?? selectedSpecId;

  const planningQuery = useQuery({
    queryKey: ['planning-grid', selectedSpecId, sortBy, filterStatus],
    queryFn: () =>
      getPlanningGrid({
        specId: selectedSpecId,
        sortBy: sortBy || undefined,
        filterStatus: filterStatus || undefined,
      }),
    enabled: !!selectedSpecId,
  });

  const artifactQuery = useQuery({
    queryKey: ['artifact-workstation', artifactId],
    queryFn: () => getArtifactDetail(artifactId),
    enabled: !!artifactId,
  });

  useEffect(() => {
    const payload = artifactQuery.data?.artifact;
    if (payload) {
      setRawText(JSON.stringify(payload, null, 2));
      setJsonError(null);
      setValidationErrors([]);
      setCreateRevision(false);
    }
  }, [artifactQuery.data?.artifact]);

  const renameMutation = useMutation({
    mutationFn: ({ nodeId, title }: { nodeId: string; title: string }) => renameBinderNode(nodeId, title),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workstation-graph'] });
      addToast('Binder rename saved', 'success');
    },
    onError: (error) => addToast(`Rename failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const reorderMutation = useMutation({
    mutationFn: (payload: { parentId: string; orderedIds: string[]; sortedMode?: boolean; filteredMode?: boolean }) =>
      reorderBinderNodes(payload.parentId, payload.orderedIds, payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['workstation-graph'] });
      addToast('Binder order persisted', 'success');
    },
    onError: (error) => addToast(`Reorder blocked: ${error instanceof Error ? error.message : 'Unknown error'}`, 'warning'),
  });

  const rowUpdateMutation = useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Record<string, unknown> }) =>
      updatePlanningRow(id, patch, { specId: selectedSpecId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-grid'] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph'] });
    },
    onError: (error) => addToast(`Planning update failed: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error'),
  });

  const planningReorderMutation = useMutation({
    mutationFn: (orderedIds: string[]) =>
      reorderPlanningRows(orderedIds, {
        specId: selectedSpecId,
        sortedMode: !!sortBy,
        filteredMode: !!filterStatus,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['planning-grid'] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph'] });
      addToast('Canonical manuscript order saved', 'success');
    },
    onError: (error) =>
      addToast(`Canonical reorder blocked: ${error instanceof Error ? error.message : 'Unknown error'}`, 'warning'),
  });

  const saveMutation = useMutation({
    mutationFn: async () => {
      let parsed: Record<string, unknown>;
      try {
        parsed = JSON.parse(rawText) as Record<string, unknown>;
      } catch {
        setJsonError('Invalid JSON syntax. Fix syntax errors before saving.');
        throw new Error('Invalid JSON syntax');
      }

      const validation = await validateArtifact(artifactId, parsed);
      setValidationErrors(validation.errors ?? []);
      if (!validation.ok) {
        throw new Error('Backend validation failed');
      }
      return saveArtifact(artifactId, {
        payload: parsed,
        editor: 'workstation-raw-editor',
        parent_revision: artifactQuery.data?.revision?.revision_id ?? null,
        create_revision: createRevision,
      });
    },
    onSuccess: (result) => {
      addToast(createRevision ? `Saved as revision ${result.artifact_id}` : 'Artifact saved', 'success');
      queryClient.invalidateQueries({ queryKey: ['artifact-workstation', artifactId] });
      queryClient.invalidateQueries({ queryKey: ['workstation-graph'] });
      queryClient.invalidateQueries({ queryKey: ['planning-grid'] });
      setCreateRevision(false);
    },
    onError: (error) => {
      const message = error instanceof Error ? error.message : 'Unknown error';
      addToast(`Save failed: ${message}`, 'error');
    },
  });

  const onTreeMove = (args: { dragIds: string[]; parentId: string | null; index: number }) => {
    if (!args.parentId || !graphQuery.data) return;

    const siblingIds = graphQuery.data.nodes
      .filter((node) => node.parent_id === args.parentId)
      .map((node) => node.id);
    const nextOrder = reorderWithinParent(siblingIds, args.dragIds, args.index);
    reorderMutation.mutate({
      parentId: args.parentId,
      orderedIds: nextOrder,
      sortedMode: false,
      filteredMode: false,
    });
  };

  const onPlanningDragEnd = (event: RowDragEndEvent<PlanningRow>) => {
    if (!planningQuery.data?.reorder_enabled || planningQuery.data.lock_status === 'locked' || !event.api) return;
    const ordered: string[] = [];
    event.api.forEachNode((node) => {
      if (node.data?.id) ordered.push(node.data.id);
    });
    if (ordered.length) planningReorderMutation.mutate(ordered);
  };

  const columnDefs: ColDef<PlanningRow>[] = [
    { field: 'chapter_number', headerName: '#', width: 80, rowDrag: true },
    { field: 'title', headerName: 'Title', editable: true },
    { field: 'structure_role', headerName: 'Structure Role', editable: true, filter: true },
    { field: 'pov', headerName: 'POV', editable: true, filter: true },
    { field: 'target_words', headerName: 'Target Words', editable: true, filter: true },
    { field: 'status', headerName: 'Status', editable: true, filter: true },
    { field: 'notes', headerName: 'Notes', editable: true },
  ];

  if (graphQuery.isLoading) {
    return <LoadingSpinner message="Loading workstation graph…" />;
  }

  if (graphQuery.isError) {
    return (
      <EmptyState
        message="Failed to load workstation binder graph."
        action={{ label: 'Retry', onClick: () => graphQuery.refetch() }}
      />
    );
  }

  if (!graphQuery.data?.nodes?.length) {
    return <EmptyState message="No project graph nodes available yet." />;
  }

  return (
    <div className="workstation-grid" style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: 12, height: 'calc(100vh - 140px)' }}>
      <div className="card" style={{ overflow: 'hidden' }}>
        <h2 className="page-title" style={{ fontSize: 20 }}>Binder</h2>
        {graphQuery.data.ambiguities?.map((note) => (
          <p key={note} className="text-xs text-muted">⚠ {note}</p>
        ))}
        <div style={{ height: '100%' }}>
          <Tree<BinderNodeData>
            data={treeData}
            idAccessor="id"
            childrenAccessor="children"
            width={300}
            height={620}
            indent={16}
            rowHeight={32}
            onMove={(args) => onTreeMove({ dragIds: args.dragIds as string[], parentId: args.parentId as string | null, index: args.index })}
            onRename={({ id, name }) => renameMutation.mutate({ nodeId: String(id), title: name.trim() || 'Untitled' })}
            onSelect={(nodes) => {
              const first = nodes[0]?.data;
              if (!first) return;
              setSelectedNode(first);
              if (first.artifact_id?.startsWith('SPEC-')) {
                setSelectedSpecId(first.artifact_id);
              }
            }}
          >
            {({ node, style, dragHandle }) => (
              <div style={{ ...style, display: 'flex', alignItems: 'center', paddingInline: 8 }} ref={dragHandle} className={`binder-node ${node.isSelected ? 'selected' : ''}`}>
                <span style={{ marginRight: 6 }}>{node.data.kind === 'folder' ? '📁' : node.data.kind === 'scene' ? '🎬' : '📄'}</span>
                <span className="truncate">{node.data.title}</span>
                <span style={{ marginLeft: 'auto', fontSize: 10 }}>{node.data.status}</span>
              </div>
            )}
          </Tree>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateRows: '1fr 1fr', gap: 12, minHeight: 0 }}>
        <div className="card" style={{ minHeight: 0 }}>
          <div className="flex items-center gap-2 mb-2">
            <h2 className="page-title" style={{ fontSize: 20 }}>Outliner / Planning Grid</h2>
            <select className="select" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
              <option value="">Canonical order</option>
              <option value="chapter_number">Sort: Chapter #</option>
              <option value="target_words">Sort: Target words</option>
            </select>
            <select className="select" value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
              <option value="">All statuses</option>
              <option value="planned">planned</option>
              <option value="drafting">drafting</option>
              <option value="done">done</option>
            </select>
            {selectedNode?.editor_route?.startsWith('/editor/') && (
              <button className="btn btn-ghost" onClick={() => navigate(selectedNode.editor_route!)}>
                Open full editor
              </button>
            )}
          </div>
          {!planningQuery.data?.reorder_enabled && (
            <p className="text-xs text-muted">⚠ {planningQuery.data?.reorder_disabled_reason}</p>
          )}
          {planningQuery.data?.lock_status === 'locked' && (
            <p className="text-xs text-muted">🔒 Planning artifact is locked. Grid edits and reorders are disabled.</p>
          )}
          {planningQuery.data?.ambiguities?.map((note) => (
            <p key={note} className="text-xs text-muted">⚠ {note}</p>
          ))}
          {planningQuery.isLoading ? (
            <LoadingSpinner size="sm" message="Loading planning rows…" />
          ) : (
            <div className="ag-theme-quartz" style={{ width: '100%', height: 300 }}>
              <AgGridReact<PlanningRow>
                modules={[ClientSideRowModelModule]}
                rowData={planningQuery.data?.rows ?? []}
                getRowId={(params) => params.data.id}
                columnDefs={columnDefs}
                rowDragManaged={planningQuery.data?.reorder_enabled && planningQuery.data?.lock_status !== 'locked'}
                suppressMoveWhenRowDragging={!planningQuery.data?.reorder_enabled || planningQuery.data?.lock_status === 'locked'}
                animateRows
                onRowDragEnd={onPlanningDragEnd}
                onCellValueChanged={(event) => {
                  if (planningQuery.data?.lock_status === 'locked') return;
                  const field = event.colDef.field;
                  if (!field) return;
                  rowUpdateMutation.mutate({ id: event.data.id, patch: { [field]: event.newValue } });
                }}
              />
            </div>
          )}
        </div>

        <div className="card" style={{ minHeight: 0 }}>
          <div className="flex items-center justify-between mb-2">
            <h2 className="page-title" style={{ fontSize: 20 }}>Monaco Raw Artifact Editor</h2>
            <div className="flex items-center gap-2">
              <label className="text-xs text-muted" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <input
                  type="checkbox"
                  checked={createRevision}
                  onChange={(e) => setCreateRevision(e.target.checked)}
                />
                Save as revision
              </label>
              <button className="btn btn-primary" onClick={() => saveMutation.mutate()} disabled={saveMutation.isPending}>Save raw artifact</button>
            </div>
          </div>
          {artifactQuery.isLoading && <LoadingSpinner size="sm" message="Loading artifact payload…" />}
          {artifactQuery.data?.lock?.status === 'locked' && (
            <p className="text-xs text-muted">🔒 Locked artifact detected — enable “Save as revision” to preserve lock semantics.</p>
          )}
          {artifactQuery.data?.revision?.revision_id && (
            <p className="text-xs text-muted">Editing revision: {artifactQuery.data.revision.revision_id}</p>
          )}
          {jsonError && <p className="text-xs text-danger">{jsonError}</p>}
          {validationErrors.length > 0 && <ValidationCallout errors={validationErrors} isValid={false} />}
          <Editor
            height="260px"
            defaultLanguage="json"
            value={rawText}
            onChange={(value) => {
              setRawText(value ?? '');
              setJsonError(null);
            }}
            onValidate={(markers) => {
              if (markers.length > 0) {
                setJsonError(`Monaco found ${markers.length} syntax issue(s).`);
              }
            }}
            options={{ minimap: { enabled: false }, automaticLayout: true }}
          />
        </div>
      </div>
    </div>
  );
}
