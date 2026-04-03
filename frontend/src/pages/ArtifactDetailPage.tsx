import { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import {
  getArtifactDetail,
  validateArtifact,
  lockArtifact,
  unlockArtifact,
  getArtifactHistory,
  getArtifactLineage,
  getArtifactDiff,
  runEvaluation,
  createRepairPlan,
  getRuntimeControlCatalog,
} from '../api/client';
import { useAppStore } from '../store/appStore';
import { Tabs } from '../components/shared/Tabs';
import { Badge } from '../components/shared/Badge';
import { Card } from '../components/shared/Card';
import { GovernanceSummary } from '../components/shared/GovernanceSummary';
import { ImpactSummary } from '../components/shared/ImpactSummary';
import { GovernancePanel } from '../components/shared/GovernancePanel';
import { MetadataRow } from '../components/shared/MetadataRow';
import { DiffPanel } from '../components/shared/DiffPanel';
import { ValidationCallout } from '../components/shared/ValidationCallout';
import { RevisionTimeline } from '../components/shared/RevisionTimeline';
import { LoadingSpinner } from '../components/shared/LoadingSpinner';
import { EmptyState } from '../components/shared/EmptyState';
import { ConfirmDialog } from '../components/shared/ConfirmDialog';
import type { ValidationError, EvaluationScorecard, RepairPlan } from '../types/api';
import { isNovelSpecArtifact } from '../utils/artifacts';
import { formatArtifactType } from '../utils/displayLabels';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import '../styles/workspace-density.css';

const ARTIFACT_TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'rendered', label: 'Writer View' },
  { id: 'validation', label: 'Readiness' },
  { id: 'history', label: 'Version History' },
  { id: 'lineage', label: 'Version Tree' },
  { id: 'diff', label: 'Compare Versions' },
  { id: 'raw', label: 'Source' },
];

export function ArtifactDetailPage() {
  const { artifactId } = useParams<{ artifactId: string }>();
  const navigate = useNavigate();
  const addToast = useAppStore((s) => s.addToast);
  const { setCurrentProject } = useResolvedProject();

  const [activeTab, setActiveTab] = useState('overview');
  const [validationErrors, setValidationErrors] = useState<ValidationError[]>([]);
  const [isValid, setIsValid] = useState<boolean | null>(null);
  const [scorecard, setScorecard] = useState<EvaluationScorecard | null>(null);
  const [repairPlan, setRepairPlan] = useState<RepairPlan | null>(null);
  const [diffRevision, setDiffRevision] = useState('');
  const [confirmLock, setConfirmLock] = useState<'lock' | 'unlock' | null>(null);

  const artifactQuery = useQuery({
    queryKey: ['artifact', artifactId],
    queryFn: () => getArtifactDetail(artifactId!),
    enabled: !!artifactId,
  });

  const historyQuery = useQuery({
    queryKey: ['artifact-history', artifactId],
    queryFn: () => getArtifactHistory(artifactId!),
    enabled: !!artifactId && (activeTab === 'history' || activeTab === 'diff' || activeTab === 'lineage'),
  });

  const lineageQuery = useQuery({
    queryKey: ['artifact-lineage', artifactId],
    queryFn: () => getArtifactLineage(artifactId!),
    enabled: !!artifactId && activeTab === 'lineage',
  });

  const diffQuery = useQuery({
    queryKey: ['diff', artifactId, diffRevision],
    queryFn: () => getArtifactDiff(artifactId!, diffRevision),
    enabled: !!artifactId && !!diffRevision && activeTab === 'diff',
  });
  const runtimeControlCatalogQuery = useQuery({
    queryKey: ['runtime-control-catalog', artifactQuery.data?.project_id],
    queryFn: () => getRuntimeControlCatalog(artifactQuery.data!.project_id!),
    enabled: !!artifactQuery.data?.project_id && isNovelSpecArtifact(artifactQuery.data?.artifact),
  });

  const validateMutation = useMutation({
    mutationFn: () => {
      const artifact = artifactQuery.data?.artifact;
      const payload = { ...artifact } as Record<string, unknown>;
      return validateArtifact(artifactId!, payload);
    },
    onSuccess: (result) => {
      setIsValid(result.ok);
      setValidationErrors(result.errors ?? []);
      addToast(result.ok ? 'Readiness check passed' : `Readiness check failed with ${result.errors?.length ?? 0} errors`, result.ok ? 'success' : 'warning');
    },
    onError: () => addToast('Readiness check failed', 'error'),
  });

  const evaluationMutation = useMutation({
    mutationFn: () => {
      const artifact = artifactQuery.data?.artifact;
      const text = artifact?.draft_text ?? artifact?.manuscript_html ?? artifact?.text ?? '';
      return runEvaluation({
        artifact_id: artifactId!,
        artifact_type: typeof artifact?.artifact_type === 'string' ? artifact.artifact_type : 'generic',
        text: typeof text === 'string' ? text : JSON.stringify(text),
        artifacts: artifact ? { ...artifact } : {},
      });
    },
    onSuccess: (result) => {
      setScorecard(result.scorecard);
      addToast(result.scorecard.passed ? 'Editorial assessment passed' : `Editorial assessment: ${result.scorecard.findings.length} finding(s)`, result.scorecard.passed ? 'success' : 'warning');
    },
    onError: () => addToast('Editorial assessment failed', 'error'),
  });

  const repairMutation = useMutation({
    mutationFn: () => createRepairPlan({ artifact_id: artifactId! }),
    onSuccess: (result) => {
      setRepairPlan(result.repair_plan);
      addToast(
        result.repair_plan.total_issues > 0
          ? `Revision plan: ${result.repair_plan.total_issues} issue(s)`
          : 'No repair actions needed',
        result.repair_plan.total_issues > 0 ? 'warning' : 'success',
      );
    },
    onError: () => addToast('Revision plan request failed', 'error'),
  });

  const lockMutation = useMutation({
    mutationFn: () => lockArtifact(artifactId!),
    onSuccess: () => {
      artifactQuery.refetch();
      addToast('Document locked', 'success');
      setConfirmLock(null);
    },
    onError: () => {
      addToast('Failed to lock document', 'error');
      setConfirmLock(null);
    },
  });

  const unlockMutation = useMutation({
    mutationFn: () => unlockArtifact(artifactId!),
    onSuccess: () => {
      artifactQuery.refetch();
      addToast('Document unlocked', 'success');
      setConfirmLock(null);
    },
    onError: () => {
      addToast('Failed to unlock document', 'error');
      setConfirmLock(null);
    },
  });

  useEffect(() => {
    if (!artifactQuery.data?.project_id) return;
    setCurrentProject(
      artifactQuery.data.project_id,
      artifactQuery.data.project_title ?? artifactQuery.data.project_id,
    );
  }, [artifactQuery.data?.project_id, artifactQuery.data?.project_title, setCurrentProject]);

  if (artifactQuery.isLoading) return <LoadingSpinner message="Loading document…" />;

  if (artifactQuery.isError || !artifactQuery.data) {
    return (
      <EmptyState
        variant="error"
        title="Couldn’t load document detail"
        message="This document is temporarily unavailable."
        detail="Retry to restore governance context, revision history, and editor actions."
        action={{ label: 'Retry', onClick: () => artifactQuery.refetch() }}
      />
    );
  }

  const artifact = artifactQuery.data.artifact;
  const artifactProjectId = artifactQuery.data.project_id ?? null;
  const artifactProjectTitle = artifactQuery.data.project_title ?? artifactProjectId;
  const isLocked = artifact.lock_status === 'locked';
  const isNovelSpec = isNovelSpecArtifact(artifact);
  const selectedStyleLabel = runtimeControlCatalogQuery.data?.controls?.find(
    (control) => control.control_path === 'runtime_controls.style_preset_id',
  )?.label
    ?? ((artifact.style_controls as Record<string, unknown> | undefined)?.palette_id as string | undefined)
    ?? null;
  const revisions = (historyQuery.data?.revisions ?? artifact.revision_history ?? []).map(
    (r) => (typeof r === 'string' ? r : r.revision_id),
  );
  const dependencies = artifact.dependencies ?? [];
  const downstreamReviewErrors: ValidationError[] = dependencies
    .filter((dep) => dep.needs_reconcile || dep.needs_review || dep.reconcile_state === 'required' || dep.freshness_state !== 'fresh')
    .map((dep) => ({
      field: dep.document_id,
      type: dep.needs_reconcile || dep.reconcile_state === 'required' ? 'reconcile_required' : 'review_required',
      message: dep.impact_summary ?? 'Downstream document requires review before governance-sensitive actions.',
    }));

  const meaningfulPayload = Object.fromEntries(
    Object.entries(artifact).filter(([k]) => !['metadata', 'revision_id', 'parent_revision', 'revision_history', 'updated_by', 'updated_at', 'lock_status'].includes(k)),
  );

  const renderObjectFields = (obj: Record<string, unknown>) => (
    Object.entries(obj).map(([key, value]) => (
      <MetadataRow
        key={key}
        label={key.replace(/_/g, ' ')}
        value={
          value == null ? '—'
          : typeof value === 'string' ? value
          : Array.isArray(value) ? value.map(v => typeof v === 'object' ? Object.values(v as Record<string, unknown>).filter(Boolean).join(', ') : String(v)).join('; ')
          : typeof value === 'object' ? Object.entries(value as Record<string, unknown>).map(([k, v]) => `${k.replace(/_/g, ' ')}: ${String(v ?? '—')}`).join(', ')
          : String(value)
        }
      />
    ))
  );

  const renderOverview = () => (
    <div className="artifact-detail-stack">
      <div className="artifact-detail-state-grid">
        <div className="artifact-detail-state-card artifact-detail-state-card--emphasis">
          <span className="artifact-detail-state-label">Current next action</span>
          <strong>
            {isLocked
              ? 'Blueprint is locked and ready to govern downstream work.'
              : dependencies.length > 0
                ? 'Review impact, then edit or run readiness.'
                : 'Edit the Blueprint or run readiness next.'}
          </strong>
          <p className="text-sm text-muted">
            {isLocked
              ? 'Unlock only when the governing baseline truly needs to change.'
              : 'Use the editor for real changes. This page is the checkpoint and impact overview.'}
          </p>
        </div>
        <div className="artifact-detail-state-card">
          <span className="artifact-detail-state-label">Readiness signal</span>
          <strong>{isValid === null ? 'Not checked in this session.' : isValid ? 'Passed in this session.' : `${validationErrors.length} issue(s) need attention.`}</strong>
          <p className="text-sm text-muted">Readiness and governance belong after editing, not instead of editing.</p>
        </div>
        <div className="artifact-detail-state-card">
          <span className="artifact-detail-state-label">Downstream impact</span>
          <strong>{dependencies.length ? `${dependencies.length} linked document(s) depend on this artifact.` : 'No linked document impact is currently recorded.'}</strong>
          <p className="text-sm text-muted">Use impact review before locking, approving, or making governance-sensitive changes.</p>
        </div>
      </div>
      <div className="artifact-detail-grid">
        <Card
          title={isNovelSpec ? 'Blueprint Summary' : 'Working Summary'}
          subtitle={isNovelSpec
            ? 'Review the current Blueprint, then edit, run readiness, or lock from the action bar.'
            : 'Start from the current document state, then move into readiness, history, or editing.'}
        >
          <MetadataRow label="Document" value={<Badge label={formatArtifactType(artifact.metadata.type)} variant="neutral" />} />
          <MetadataRow label="Reference" value={<span className="text-mono">{artifact.metadata.id}</span>} />
          <MetadataRow label="Lock posture" value={<Badge label={isLocked ? 'Locked for drafting' : 'Open for editing'} variant={isLocked ? 'locked' : 'unlocked'} />} />
          <MetadataRow label="Current version" value={artifact.revision_id ?? '—'} />
          <MetadataRow label="Last edited" value={artifact.updated_at ?? artifact.metadata.updated ?? '—'} />
          {isNovelSpec && (
            <>
              <MetadataRow label="Blueprint focus" value={artifact.metadata.summary ?? '—'} />
              <MetadataRow
                label="Style direction"
                value={selectedStyleLabel ?? '—'}
              />
            </>
          )}
        </Card>

        <Card title="Readiness & Governance" subtitle="Use these signals to decide whether to edit, reconcile, or approve next.">
          <GovernanceSummary
            freshnessState={artifact.governance?.freshness_state}
            reconcileState={artifact.governance?.reconcile_state}
            governingState={artifact.governance?.governing_state}
            workflowMode={artifact.mode_metadata?.workflow_mode}
          />
          <div className="artifact-detail-checklist">
            <p><strong>Next action:</strong> {dependencies.length > 0 ? 'Review downstream impact before governance-sensitive changes.' : 'Edit or run readiness when you are ready.'}</p>
            <p><strong>Readiness:</strong> {isValid === null ? 'Not checked in this session.' : isValid ? 'Passed in this session.' : `${validationErrors.length} issue(s) need attention.`}</p>
          </div>
        </Card>
      </div>

      {(dependencies.length > 0 || artifactProjectId) && (
        <Card title="Linked Documents & Impact" subtitle="Keep downstream planning and drafting aligned with this document.">
          {dependencies.length > 0 ? (
            <>
              <ImpactSummary dependencies={dependencies} projectId={artifactProjectId} showSurfaceLinks />
              {downstreamReviewErrors.length > 0 && (
                <div className="mt-3">
                  <ValidationCallout errors={downstreamReviewErrors} isValid={false} />
                </div>
              )}
            </>
          ) : (
            <p className="text-sm text-muted">No downstream impact is currently recorded for this document.</p>
          )}
          {artifactProjectId && (
            <div className="mt-3">
              <GovernancePanel
                projectId={artifactProjectId}
                documentId={artifact.metadata.id}
                compact={false}
              />
            </div>
          )}
        </Card>
      )}

      <Card
        title="Document Details"
        subtitle="Technical metadata remains available, but it is secondary to the writer task."
        collapsible
        defaultCollapsed
      >
        <MetadataRow label="Status" value={artifact.metadata.status} />
        <MetadataRow label="Version" value={artifact.metadata.version} />
        <MetadataRow label="Created" value={artifact.metadata.created} />
        <MetadataRow label="Updated" value={artifact.metadata.updated} />
        <MetadataRow label="Based on Version" value={artifact.parent_revision ?? '—'} />
        <MetadataRow label="Edited By" value={artifact.updated_by ?? '—'} />
        <MetadataRow label="Linked Documents" value={(artifact.metadata.depends_on ?? []).join(', ') || '—'} />
        <MetadataRow label="Keywords" value={(artifact.metadata.tags ?? []).join(', ') || '—'} />
        <MetadataRow label="Source" value={artifact.metadata.provenance?.source ?? '—'} />
        <MetadataRow label="Rights" value={artifact.metadata.provenance?.rights ?? '—'} />
      </Card>
    </div>
  );

  const renderCharacterList = (characters: unknown) => {
    if (!Array.isArray(characters)) return renderObjectFields((characters as Record<string, unknown>) ?? {});
    return (characters as Array<Record<string, unknown>>).map((char, i) => (
      <MetadataRow key={i} label={String(char.name ?? `Character ${i + 1}`)} value={String(char.role ?? char.description ?? '—')} />
    ));
  };

  const renderChapterList = (chapters: unknown) => {
    if (!Array.isArray(chapters)) return renderObjectFields((chapters as Record<string, unknown>) ?? {});
    return (chapters as Array<Record<string, unknown>>).map((ch, i) => (
      <MetadataRow key={i} label={`Ch ${ch.chapter_number ?? i + 1}`} value={`${String(ch.title ?? '—')} — ${String(ch.summary ?? ch.structure_role ?? '—')}`} />
    ));
  };

  const renderRendered = () => {
    const payload = artifact as Record<string, unknown>;
    if (artifact.metadata.type === 'novel_spec' || payload['story_architecture']) {
      return (
        <div className="flex flex-col gap-4">
          <Card title="Premise & Positioning">
            <MetadataRow label="Blueprint focus" value={artifact.metadata.summary ?? '—'} />
            <MetadataRow label="Genre" value={String((payload['commercial_positioning'] as Record<string, unknown> | undefined)?.genre ?? '—')} />
            <MetadataRow label="Audience" value={String((payload['commercial_positioning'] as Record<string, unknown> | undefined)?.audience_segment ?? '—')} />
            <MetadataRow label="Promise" value={String((payload['commercial_positioning'] as Record<string, unknown> | undefined)?.promise_statement ?? '—')} />
          </Card>
          <Card title="Story Structure">{renderObjectFields((payload['story_architecture'] as Record<string, unknown>) ?? {})}</Card>
          <Card title="Cast">{renderCharacterList(payload['characters'])}</Card>
          <Card title="World & Continuity">
            {renderObjectFields({
              ...((payload['setting_plan'] as Record<string, unknown>) ?? {}),
              ...((payload['continuity_plan'] as Record<string, unknown>) ?? {}),
            })}
          </Card>
          <Card title="Chapter Outline">{renderChapterList(payload['chapter_plan'])}</Card>
          <Card title="Story Controls">
            <MetadataRow label="Style direction" value={selectedStyleLabel ?? '—'} />
            {renderObjectFields((payload['style_controls'] as Record<string, unknown>) ?? {})}
          </Card>
        </div>
      );
    }

    return (
      <Card title="Document Data">
        {renderObjectFields(meaningfulPayload)}
      </Card>
    );
  };

  const SEVERITY_COLORS: Record<string, string> = { critical: '#dc2626', high: '#ea580c', medium: '#ca8a04', low: '#2563eb', info: '#6b7280' };

  const renderValidation = () => (
    <div className="flex flex-col gap-4">
      <button className="btn btn-primary" onClick={() => validateMutation.mutate()} disabled={validateMutation.isPending}>
        {validateMutation.isPending ? 'Validating…' : '🔍 Run Readiness Check'}
      </button>
      {isValid !== null && <ValidationCallout errors={validationErrors} isValid={isValid} />}
      <hr style={{ margin: '0.5rem 0', borderColor: '#e5e7eb' }} />
      <button className="btn btn-secondary" onClick={() => evaluationMutation.mutate()} disabled={evaluationMutation.isPending}>
        {evaluationMutation.isPending ? 'Evaluating…' : '📊 Run Editorial Assessment'}
      </button>
      {scorecard && (
        <Card title={`Scorecard — ${scorecard.passed ? '✅ Passed' : '❌ Failed'} (${Math.round(scorecard.overall_score * 100)}%)`}>
          <div className="flex flex-col gap-3">
            <div className="flex gap-2 flex-wrap">
              {scorecard.entries.map((entry) => (
                <Badge key={entry.category} variant={entry.passed ? 'success' : 'error'} label={`${entry.category}: ${Math.round(entry.score * 100)}%`} />
              ))}
            </div>
            {scorecard.findings.length > 0 && (
              <div className="flex flex-col gap-2">
                <strong>Editorial Findings ({scorecard.findings.length})</strong>
                {scorecard.findings.map((f) => (
                  <div key={f.finding_id} style={{ padding: '0.5rem', border: '1px solid #e5e7eb', borderRadius: '0.375rem', borderLeftWidth: '4px', borderLeftColor: SEVERITY_COLORS[f.severity] ?? '#6b7280' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <strong>{f.title}</strong>
                      <Badge variant={f.severity === 'critical' || f.severity === 'high' ? 'error' : 'info'} label={f.severity} />
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#4b5563' }}>{f.description}</div>
                    {f.evidence && f.evidence.length > 0 && (
                      <div style={{ fontSize: '0.8rem', color: '#6b7280', marginTop: '0.25rem' }}>
                        <em>Evidence:</em> {f.evidence.join('; ')}
                      </div>
                    )}
                    {f.recommendation && <div style={{ fontSize: '0.8rem', color: '#6b7280', marginTop: '0.25rem' }}>💡 {f.recommendation}</div>}
                  </div>
                ))}
              </div>
            )}
            {scorecard.recommendations.length > 0 && (
              <div className="flex flex-col gap-1">
                <strong>Editorial Recommendations</strong>
                <ul style={{ margin: 0, paddingLeft: '1.25rem' }}>
                  {scorecard.recommendations.map((r) => <li key={r} style={{ fontSize: '0.875rem' }}>{r}</li>)}
                </ul>
              </div>
            )}
          </div>
        </Card>
      )}
      {scorecard && (
        <>
          <hr style={{ margin: '0.5rem 0', borderColor: '#e5e7eb' }} />
          <button className="btn btn-secondary" onClick={() => repairMutation.mutate()} disabled={repairMutation.isPending}>
            {repairMutation.isPending ? 'Generating…' : '🔧 Generate Revision Plan'}
          </button>
        </>
      )}
      {repairPlan && (
        <Card title={`Revision Plan — ${repairPlan.total_issues} issue(s)`}>
          <div className="flex flex-col gap-3">
            <div className="flex gap-2 flex-wrap">
              {repairPlan.regeneration_needed && <Badge variant="error" label="Redraft recommended" />}
              {repairPlan.manual_review_needed && <Badge variant="warning" label="Manual review recommended" />}
              {!repairPlan.regeneration_needed && !repairPlan.manual_review_needed && <Badge variant="success" label="No major issues flagged" />}
            </div>
            {repairPlan.recommendations.length > 0 && (
              <div className="flex flex-col gap-2">
                <strong>Revision Recommendations ({repairPlan.recommendations.length})</strong>
                {repairPlan.recommendations.map((rec) => (
                  <div key={rec.recommendation_id} style={{ padding: '0.5rem', border: '1px solid #e5e7eb', borderRadius: '0.375rem', borderLeftWidth: '4px', borderLeftColor: SEVERITY_COLORS[rec.severity] ?? '#6b7280' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <strong>{rec.issue_type}</strong>
                      <Badge variant={rec.severity === 'critical' || rec.severity === 'high' ? 'error' : 'info'} label={rec.severity} />
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#4b5563' }}>{rec.description}</div>
                    <div style={{ fontSize: '0.8rem', color: '#6b7280', marginTop: '0.25rem' }}>
                      Revision approach: <strong>{rec.repair_strategy}</strong> · Scope of change: <strong>{rec.estimated_blast_radius}</strong> · Confidence: {Math.round(rec.confidence * 100)}%
                    </div>
                    <div className="flex gap-2 flex-wrap" style={{ marginTop: '0.25rem' }}>
                      {rec.requires_regeneration && <Badge variant="error" label="Redraft" />}
                      {rec.requires_manual_review && <Badge variant="warning" label="Manual review" />}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </Card>
      )}
    </div>
  );

  const renderHistory = () => {
    if (historyQuery.isLoading) return <LoadingSpinner size="sm" message="Loading history…" />;
    return (
      <div className="flex flex-col gap-4">
        <RevisionTimeline revisions={revisions} current={artifact.revision_id ?? ''} onSelect={(rev) => navigate(buildProjectPath(`/compare/${encodeURIComponent(artifactId!)}/${encodeURIComponent(rev)}`, artifactProjectId))} />
        <div className="flex gap-2 flex-wrap">
          {revisions.filter((r) => r !== artifact.revision_id).map((rev) => (
            <button key={rev} className="btn btn-ghost btn-sm" onClick={() => setDiffRevision(rev)}>Compare to Version {rev}</button>
          ))}
        </div>
      </div>
    );
  };

  const renderLineage = () => {
    if (lineageQuery.isLoading) return <LoadingSpinner size="sm" message="Loading lineage…" />;
    const lineage = lineageQuery.data;
    if (!lineage) return <p className="text-muted text-sm">No lineage data available.</p>;

    return (
      <Card title="Version Tree">
        <MetadataRow label="Parent" value={lineage.parent_revision ? <Link to={buildProjectPath(`/compare/${encodeURIComponent(artifactId!)}/${encodeURIComponent(lineage.parent_revision)}`, artifactProjectId)}>{lineage.parent_revision}</Link> : '—'} />
        <MetadataRow label="Current" value={artifact.revision_id ?? artifactId ?? '—'} />
        <MetadataRow
          label="Children"
          value={lineage.children.length > 0 ? (
            <div className="flex gap-2 flex-wrap">
              {lineage.children.map((child) => <Link key={child} className="btn btn-ghost btn-sm" to={buildProjectPath(`/compare/${encodeURIComponent(artifactId!)}/${encodeURIComponent(child)}`, artifactProjectId)}>{child}</Link>)}
            </div>
          ) : '—'}
        />
        <MetadataRow label="Version Chain" value={(lineage.revision_history ?? []).join(' → ') || '—'} />
      </Card>
    );
  };

  const renderDiff = () => (
    <div className="flex flex-col gap-4">
      <div className="flex items-center gap-3">
        <select className="select" value={diffRevision} onChange={(e) => setDiffRevision(e.target.value)}>
          <option value="">Select a version to compare…</option>
          {revisions.filter((r) => r !== artifact.revision_id).map((rev) => <option key={rev} value={rev}>{rev}</option>)}
        </select>
        {diffRevision && (
          <button className="btn btn-secondary btn-sm" onClick={() => navigate(buildProjectPath(`/compare/${encodeURIComponent(artifactId!)}/${encodeURIComponent(diffRevision)}`, artifactProjectId))}>
            Open Full Comparison
          </button>
        )}
      </div>

      {diffRevision && diffQuery.isLoading && <LoadingSpinner size="sm" message="Computing diff…" />}
      {diffRevision && diffQuery.data && <DiffPanel diff={diffQuery.data.diff} />}
      {diffRevision && diffQuery.isError && <p className="text-muted">Failed to load diff.</p>}
      {!diffRevision && <p className="text-muted text-sm">Select a revision above to see the diff.</p>}
    </div>
  );

  const tabContent: Record<string, () => React.ReactNode> = {
    overview: renderOverview,
    rendered: renderRendered,
    raw: () => (
      <div className="flex flex-col gap-4">
        <Card title="Technical Source Data" subtitle="This is secondary inspection data, not the primary writer-facing workflow.">
          {renderObjectFields(meaningfulPayload)}
        </Card>
      </div>
    ),
    validation: renderValidation,
    history: renderHistory,
    lineage: renderLineage,
    diff: renderDiff,
  };

  return (
    <div className="workspace-density workspace-detail-page">
      <div className="breadcrumb">
        <Link to={buildProjectPath('/artifacts', artifactProjectId)}>Documents</Link>
        <span className="breadcrumb-separator">/</span>
        <span>{artifactId}</span>
      </div>

      <div className="page-header">
        <div>
          <h1 className="page-title">{formatArtifactType(artifact.metadata.type)}</h1>
          <p className="page-subtitle">
            {artifactProjectTitle
              ? `${artifactProjectTitle} — ${formatArtifactType(artifact.metadata.type)}`
              : `Document detail — ${formatArtifactType(artifact.metadata.type)}`}
          </p>
          <p className="text-xs text-muted">
            Reference {artifactId} · Review the current document, linked impact, readiness, and version path before editing or export.
          </p>
          <div className="flex items-center gap-3 mt-2">
            <Badge label={formatArtifactType(artifact.metadata.type)} variant="neutral" />
            <Badge label={isLocked ? 'Locked for drafting' : 'Open for editing'} variant={isLocked ? 'locked' : 'unlocked'} />
            {artifact.revision_id && <span className="text-sm text-muted text-mono">rev: {artifact.revision_id}</span>}
          </div>
        </div>

        <div className="page-actions">
          <button className="btn btn-primary" onClick={() => navigate(buildProjectPath(`/editor/${encodeURIComponent(artifactId!)}`, artifactProjectId))}>✏️ {isNovelSpec ? 'Open Blueprint Editor' : 'Open Editor'}</button>
          {isNovelSpec && (
            <button
              className="btn btn-secondary"
              onClick={() => navigate(buildProjectPath(`/editor/${encodeURIComponent(artifactId!)}`, artifactProjectId, { workflow: 'spec-review' }))}
            >
              📋 Open Blueprint Checkpoint
            </button>
          )}
          <button className="btn btn-secondary" onClick={() => setConfirmLock(isLocked ? 'unlock' : 'lock')}>
            {isLocked ? '🔓 Unlock' : '🔒 Lock for Drafting'}
          </button>
          <button className="btn btn-secondary" onClick={() => validateMutation.mutate()} disabled={validateMutation.isPending}>✓ Run Readiness Check</button>
        </div>
      </div>
      <div className="artifact-detail-tabs">
        <Tabs tabs={ARTIFACT_TABS} activeTab={activeTab} onTabChange={setActiveTab}>{tabContent[activeTab]?.()}</Tabs>
      </div>

      <ConfirmDialog
        open={confirmLock !== null}
        title={confirmLock === 'lock' ? 'Lock Document' : 'Unlock Document'}
        message={confirmLock === 'lock'
          ? 'This locks the document and allows drafting to begin. You can still save new versions, but direct edits will be prevented.'
          : 'Unlocking this document will allow direct edits. If this is a blueprint, unlocking may affect chapters that depend on it.'}
        detail={confirmLock === 'lock' ? 'Once locked, the document becomes the canonical reference for all downstream work.' : undefined}
        onConfirm={() => {
          if (confirmLock === 'lock') lockMutation.mutate();
          else unlockMutation.mutate();
        }}
        onCancel={() => setConfirmLock(null)}
      />
    </div>
  );
}
