import { useEffect, useState } from 'react';
import { useParams, Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import {
  getArtifactDetail,
  getArtifactEditorProfile,
  validateArtifact,
  lockArtifact,
  unlockArtifact,
  getArtifactHistory,
  getArtifactLineage,
  getArtifactDiff,
  runEvaluation,
  createRepairPlan,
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
import type { ValidationError, EvaluationScorecard, RepairPlan, ArtifactEditorProfile } from '../types/api';
import { isNovelSpecArtifact } from '../utils/artifacts';
import { formatArtifactType, formatLockStatus } from '../utils/displayLabels';
import { supportsEditorProfileRequest } from '../utils/editorProfiles';
import { useResolvedProject } from '../hooks/useResolvedProject';
import { buildProjectPath } from '../utils/projectRoutes';
import { classifyWriterDocumentType } from '../config/surfaceModel';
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

function getOwningSurfaceAction(options: {
  artifactId: string;
  artifactType: string;
  chapterId: string | null;
  packetId: string | null;
  projectId: string | null;
  isNovelSpec: boolean;
}): { label: string; path: string } {
  const { artifactId, artifactType, chapterId, packetId, projectId, isNovelSpec } = options;
  const documentClass = classifyWriterDocumentType(artifactType);
  if (documentClass === 'blueprint_section') return { label: '✏️ Open Blueprint', path: `/blueprint?artifact_id=${encodeURIComponent(artifactId)}` };
  if (documentClass === 'planning_document') return { label: '✏️ Open Planning Studio', path: `/planning?artifact_id=${encodeURIComponent(artifactId)}` };
  if (documentClass === 'chapter_text') {
    const deepLink = chapterId
      ? `chapter_id=${encodeURIComponent(chapterId)}`
      : packetId
        ? `packet_id=${encodeURIComponent(packetId)}`
        : `artifact_id=${encodeURIComponent(artifactId)}`;
    return { label: '✏️ Open Writing Studio', path: `/workstation?${deepLink}` };
  }
  if (!projectId) {
    return {
      label: isNovelSpec ? '✏️ Open Blueprint Editor' : '✏️ Edit',
      path: `/editor/${encodeURIComponent(artifactId)}`,
    };
  }
  return { label: '✏️ Edit', path: `/editor/${encodeURIComponent(artifactId)}` };
}

export function ArtifactDetailPage() {
  const { artifactId } = useParams<{ artifactId: string }>();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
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
  const artifactType = artifactQuery.data?.artifact?.metadata?.type;
  const shouldRequestEditorProfile = supportsEditorProfileRequest(artifactId, artifactType);
  const editorProfileQuery = useQuery<ArtifactEditorProfile>({
    queryKey: ['artifact-detail-editor-profile', artifactId],
    queryFn: async () => {
      const profile = await getArtifactEditorProfile(artifactId!);
      if (profile == null) {
        throw new Error('Editor profile unavailable');
      }
      return profile;
    },
    enabled: !!artifactId && shouldRequestEditorProfile,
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
      const artifactType = typeof artifact?.artifact_type === 'string'
        ? artifact.artifact_type
        : typeof artifact?.metadata?.type === 'string'
          ? artifact.metadata.type
          : null;
      const text = artifact?.draft_text ?? artifact?.manuscript_html ?? artifact?.text;
      if (!artifactType) {
        throw new Error('Document type is unavailable for editorial assessment.');
      }
      if (typeof text !== 'string' || text.length === 0) {
        throw new Error('Document text is unavailable for editorial assessment.');
      }
      return runEvaluation({
        artifact_id: artifactId!,
        artifact_type: artifactType,
        text,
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
        detail="Retry to restore governance context, version history, and editor actions."
        action={{ label: 'Retry', onClick: () => artifactQuery.refetch() }}
      />
    );
  }

  const artifact = artifactQuery.data.artifact;
  const artifactProjectId = artifactQuery.data.project_id ?? null;
  const artifactProjectTitle = artifactQuery.data.project_title ?? artifactProjectId;
  const isLocked = artifact.lock_status !== 'unlocked';
  const isNovelSpec = isNovelSpecArtifact(artifact);
  const documentClass = classifyWriterDocumentType(artifact.metadata.type);
  const isOwnedCompatibilityRoute = documentClass === 'blueprint_section'
    || documentClass === 'planning_document'
    || documentClass === 'chapter_text';
  const returnToParam = searchParams.get('return_to');
  const safeReturnPath = returnToParam && returnToParam.startsWith('/search')
    ? returnToParam
    : null;
  const backLink = safeReturnPath ?? buildProjectPath('/search', artifactProjectId);
  const ownerSurfaceLabel = documentClass === 'blueprint_section'
    ? 'Blueprint'
    : documentClass === 'planning_document'
      ? 'Planning Studio'
      : documentClass === 'chapter_text'
        ? 'Writing Studio'
        : null;
  const primaryAction = getOwningSurfaceAction({
    artifactId: artifactId!,
    artifactType: artifact.metadata.type,
    chapterId: typeof artifact.chapter_id === 'string' ? artifact.chapter_id : null,
    packetId: typeof artifact.packet_id === 'string' ? artifact.packet_id : null,
    projectId: artifactProjectId,
    isNovelSpec,
  });
  const revisions = (historyQuery.data?.revisions ?? artifact.revision_history ?? []).map(
    (r) => (typeof r === 'string' ? r : r.revision_id),
  );
  const artifactTabs = isNovelSpec
    ? ARTIFACT_TABS.map((tab) => tab.id === 'rendered' ? { ...tab, label: 'Blueprint Summary' } : tab)
    : ARTIFACT_TABS;
  const optionLabelFor = (path: string, id: unknown) => {
    if (typeof id !== 'string' || !id) return 'Not set yet';
    return editorProfileQuery.data?.field_options?.[path]?.find((option) => option.id === id)?.label
      ?? 'Selection details are not available.';
  };
  const optionSummaryFor = (path: string, id: unknown) => {
    if (typeof id !== 'string' || !id) return null;
    return editorProfileQuery.data?.field_options?.[path]?.find((option) => option.id === id)?.summary ?? null;
  };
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

  const missingValue = (label: string) => `${label.charAt(0).toUpperCase()}${label.slice(1)} details are not available yet.`;
  const missingList = (label: string) => `No ${label} are recorded yet.`;
  const formatScalarValue = (value: unknown, label: string) => {
    if (value == null || value === '') return missingValue(label);
    return String(value);
  };
  const renderObjectFields = (obj: Record<string, unknown>) => (
    Object.entries(obj).map(([key, value]) => (
      <MetadataRow
        key={key}
        label={key.replace(/_/g, ' ')}
        value={
          value == null || value === '' ? missingValue(key.replace(/_/g, ' '))
          : typeof value === 'string' ? value
          : Array.isArray(value) ? value.length > 0
            ? value.map((v) => typeof v === 'object'
              ? Object.entries(v as Record<string, unknown>)
                .map(([k, nested]) => `${k.replace(/_/g, ' ')}: ${formatScalarValue(nested, k.replace(/_/g, ' '))}`)
                .join(', ')
              : String(v)).join('; ')
            : missingList(key.replace(/_/g, ' '))
          : typeof value === 'object' ? Object.entries(value as Record<string, unknown>)
            .map(([k, v]) => `${k.replace(/_/g, ' ')}: ${formatScalarValue(v, k.replace(/_/g, ' '))}`).join(', ')
          : String(value)
        }
      />
    ))
  );

  const renderOverview = () => (
    <div className="flex flex-col gap-6">
      <Card title="Document Overview">
        <MetadataRow label="Document ID" value={<span className="text-mono">{artifact.metadata.id}</span>} />
        <MetadataRow label="Document Type" value={<Badge label={formatArtifactType(artifact.metadata.type)} variant="neutral" />} />
        <MetadataRow label="Lock Status" value={<Badge label={formatLockStatus(typeof artifact.lock_status === 'string' ? artifact.lock_status : 'unknown')} variant={isLocked ? 'locked' : 'warning'} />} />
        <MetadataRow label="Version" value={artifact.revision_id ?? missingValue('version')} />
        <MetadataRow label="Based on Version" value={artifact.parent_revision ?? missingValue('parent version')} />
        <MetadataRow label="Edited By" value={artifact.updated_by ?? missingValue('editor')} />
        <MetadataRow label="Last Edited" value={artifact.updated_at ?? missingValue('edit timestamp')} />
      </Card>

      {/* Governance & freshness state */}
      {artifact.governance && (
        <Card title="Governance State">
          <GovernanceSummary
            freshnessState={artifact.governance.freshness_state}
            reconcileState={artifact.governance.reconcile_state}
            governingState={artifact.governance.governing_state}
            workflowMode={artifact.mode_metadata?.workflow_mode}
          />
        </Card>
      )}

      {/* Dependency / impact visibility */}
      {dependencies.length > 0 && (
        <ImpactSummary dependencies={dependencies} showSurfaceLinks />
      )}

      {/* Phase 3 — Governance engine panel */}
      {artifactProjectId && (
        <GovernancePanel
          projectId={artifactProjectId}
          documentId={artifact.metadata.id}
          compact={false}
        />
      )}

      <Card title="Source, Rights & Details">
        <MetadataRow label="Status" value={artifact.metadata.status} />
        <MetadataRow label="Version" value={artifact.metadata.version} />
        <MetadataRow label="Created" value={artifact.metadata.created} />
        <MetadataRow label="Updated" value={artifact.metadata.updated} />
        <MetadataRow label="Summary" value={artifact.metadata.summary ?? missingValue('summary')} />
        <MetadataRow label="Linked Documents" value={(() => { const docs = artifact.metadata.depends_on ?? []; return docs.length > 0 ? docs.join(', ') : missingList('linked documents'); })()} />
        <MetadataRow label="Keywords" value={(() => { const tags = artifact.metadata.tags ?? []; return tags.length > 0 ? tags.join(', ') : missingList('keywords'); })()} />
        <MetadataRow label="Source" value={artifact.metadata.provenance?.source ?? missingValue('source provenance')} />
        <MetadataRow label="Rights" value={artifact.metadata.provenance?.rights ?? missingValue('rights provenance')} />
      </Card>
    </div>
  );

  const renderCharacterList = (characters: unknown) => {
    if (!Array.isArray(characters)) return renderObjectFields((characters as Record<string, unknown>) ?? {});
    return (characters as Array<Record<string, unknown>>).map((char, i) => (
      <MetadataRow key={i} label={String(char.name ?? `Character ${i + 1} name not recorded`)} value={String(char.role ?? char.description ?? missingValue('character'))} />
    ));
  };

  const renderChapterList = (chapters: unknown) => {
    if (!Array.isArray(chapters)) return renderObjectFields((chapters as Record<string, unknown>) ?? {});
    return (chapters as Array<Record<string, unknown>>).map((ch, i) => (
      <MetadataRow key={i} label={`Ch ${ch.chapter_number ?? i + 1}`} value={`${String(ch.title ?? 'Chapter title not recorded')} — ${String(ch.summary ?? ch.structure_role ?? missingValue('chapter summary'))}`} />
    ));
  };

  const renderRendered = () => {
    const payload = artifact as Record<string, unknown>;
    if (artifact.metadata.type === 'novel_spec' || payload['story_architecture']) {
      const styleControls = (payload['style_controls'] as Record<string, unknown>) ?? {};
      const runtimeControls = (payload['runtime_controls'] as Record<string, unknown>) ?? {};
      const chapterPlan = (payload['chapter_plan'] as Record<string, unknown>) ?? {};
      const worldRules = Array.isArray(payload['world_rules']) ? payload['world_rules'] as Array<Record<string, unknown>> : [];
      const characters = Array.isArray(payload['characters']) ? payload['characters'] as Array<Record<string, unknown>> : [];
      return (
        <div className="flex flex-col gap-4">
          <Card title="Blueprint Summary">
            <MetadataRow label="Project Promise" value={artifact.metadata.summary ?? missingValue('project promise')} />
            <MetadataRow label="Genre" value={formatScalarValue((payload['commercial_positioning'] as Record<string, unknown> | undefined)?.genre, 'genre')} />
            <MetadataRow label="Audience" value={formatScalarValue((payload['commercial_positioning'] as Record<string, unknown> | undefined)?.audience_segment, 'audience')} />
            <MetadataRow label="Reader Promise" value={formatScalarValue((payload['commercial_positioning'] as Record<string, unknown> | undefined)?.promise_statement, 'reader promise')} />
          </Card>
          <Card title="Story Structure">{renderObjectFields((payload['story_architecture'] as Record<string, unknown>) ?? {})}</Card>
          <Card title="Cast">{renderCharacterList(characters)}</Card>
          <Card title="World & Continuity">
            <MetadataRow label="Setting" value={formatScalarValue((payload['setting_plan'] as Record<string, unknown> | undefined)?.setting_overview, 'setting')} />
            <MetadataRow label="World Rules" value={worldRules.length ? `${worldRules.length} active rule${worldRules.length === 1 ? '' : 's'}` : missingList('world rules')} />
            <MetadataRow label="Continuity Threads" value={Array.isArray((payload['continuity_plan'] as Record<string, unknown> | undefined)?.unresolved_threads) ? String(((payload['continuity_plan'] as Record<string, unknown>).unresolved_threads as unknown[]).length) : missingValue('continuity threads')} />
          </Card>
          <Card title="Chapter Outline">{renderChapterList(chapterPlan)}</Card>
          <Card title="Story Controls">
            <MetadataRow label="Style Direction" value={optionLabelFor('style_controls.palette_id', styleControls.palette_id)} />
            {optionSummaryFor('style_controls.palette_id', styleControls.palette_id) ? (
              <MetadataRow label="Style Direction Notes" value={optionSummaryFor('style_controls.palette_id', styleControls.palette_id) ?? '—'} />
            ) : null}
            <MetadataRow label="Genre Bundle" value={optionLabelFor('runtime_controls.genre_bundle_id', runtimeControls.genre_bundle_id)} />
            <MetadataRow label="Style Preset" value={optionLabelFor('runtime_controls.style_preset_id', runtimeControls.style_preset_id)} />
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
      {isOwnedCompatibilityRoute ? (
        <ValidationCallout
          isValid={false}
          errors={[
            {
              field: 'ownership',
              type: 'ownership_route',
              message: 'Run readiness and governance actions in the owning surface. This compatibility detail route is inspection-only.',
            },
          ]}
        />
      ) : null}
      <button
        className="btn btn-primary"
        onClick={() => validateMutation.mutate()}
        disabled={validateMutation.isPending || isOwnedCompatibilityRoute}
      >
        {validateMutation.isPending ? 'Running readiness check…' : '🔍 Run Readiness Check'}
      </button>
      {isValid !== null && <ValidationCallout errors={validationErrors} isValid={isValid} />}
      <hr style={{ margin: '0.5rem 0', borderColor: '#e5e7eb' }} />
      <button
        className="btn btn-secondary"
        onClick={() => evaluationMutation.mutate()}
        disabled={evaluationMutation.isPending || isOwnedCompatibilityRoute}
      >
        {evaluationMutation.isPending ? 'Evaluating…' : '📊 Run Editorial Assessment'}
      </button>
      {scorecard && (
        <Card title={`Editorial Assessment — ${scorecard.passed ? '✅ Passed' : '❌ Failed'} (${Math.round(scorecard.overall_score * 100)}%)`}>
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
          <button
            className="btn btn-secondary"
            onClick={() => repairMutation.mutate()}
            disabled={repairMutation.isPending || isOwnedCompatibilityRoute}
          >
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
    if (!lineage) return <p className="text-muted text-sm">Version Tree is not available for this document yet. Save new versions to build a version history here.</p>;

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
        <MetadataRow label="Version History" value={(lineage.revision_history ?? []).join(' → ') || '—'} />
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
      {!diffRevision && <p className="text-muted text-sm">Select a version above to see the diff.</p>}
    </div>
  );

  const tabContent: Record<string, () => React.ReactNode> = {
    overview: renderOverview,
    rendered: renderRendered,
    raw: () => (
      <div className="flex flex-col gap-4">
        <Card title="Document Source Data">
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
        <Link to={backLink}>{safeReturnPath ? 'Back to Search Results' : 'Search'}</Link>
        <span className="breadcrumb-separator">/</span>
        <span>Compatibility Detail</span>
      </div>
      {isOwnedCompatibilityRoute && ownerSurfaceLabel && (
        <Card title="Compatibility inspection route">
          <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
            This page is for inspection, version history, lineage, diffs, and source review. Editing ownership remains in {ownerSurfaceLabel}.
          </p>
          <button className="btn btn-primary btn-sm" onClick={() => navigate(buildProjectPath(primaryAction.path, artifactProjectId))}>
            {primaryAction.label}
          </button>
        </Card>
      )}

      <div className="page-header">
        <div>
          <h1 className="page-title">{artifactId}</h1>
          <p className="page-subtitle">
            {artifactProjectTitle
              ? `${artifactProjectTitle} — ${formatArtifactType(artifact.metadata.type)}`
              : `${isNovelSpec ? 'Blueprint Detail' : 'Document Detail'} — ${formatArtifactType(artifact.metadata.type)}`}
          </p>
          <p className="text-xs text-muted">
            {isNovelSpec
              ? 'Blueprint Detail — review the writer-facing summary, readiness, and downstream impact before editing or locking.'
              : 'Document Detail — review governance state, quality checks, version history, and downstream documents affected before editing or export.'}
          </p>
          <div className="flex items-center gap-3 mt-2">
            <Badge label={formatArtifactType(artifact.metadata.type)} variant="neutral" />
            <Badge label={isLocked ? 'Locked' : 'Unlocked'} variant={isLocked ? 'locked' : 'unlocked'} />
            {artifact.revision_id && <span className="text-sm text-muted text-mono">Version: {artifact.revision_id}</span>}
          </div>
        </div>

      <div className="page-actions">
        <button className="btn btn-primary" onClick={() => navigate(buildProjectPath(primaryAction.path, artifactProjectId))}>
          {primaryAction.label}
        </button>
          {isNovelSpec && (
            <button
              className="btn btn-secondary"
              onClick={() => navigate(buildProjectPath(`/editor/${encodeURIComponent(artifactId!)}`, artifactProjectId, { workflow: 'spec-review' }))}
            >
              📋 Review &amp; Lock Blueprint
            </button>
          )}
          {!isOwnedCompatibilityRoute ? (
            <>
              <button className="btn btn-secondary" onClick={() => setConfirmLock(isLocked ? 'unlock' : 'lock')}>
                {isLocked ? '🔓 Unlock' : '🔒 Lock'}
              </button>
              <button className="btn btn-secondary" onClick={() => validateMutation.mutate()} disabled={validateMutation.isPending}>✓ Run Readiness Check</button>
            </>
          ) : null}
        </div>
      </div>
      {dependencies.length > 0 && (
        <Card title="Documents Affected by This Change">
          <ImpactSummary
            dependencies={dependencies}
            title="Downstream Documents Affected"
            showSurfaceLinks
          />
          {downstreamReviewErrors.length > 0 && (
            <div className="mt-3">
              <ValidationCallout errors={downstreamReviewErrors} isValid={false} />
            </div>
          )}
          {artifactProjectId && (
            <div className="mt-3">
              <GovernancePanel projectId={artifactProjectId} documentId={artifact.metadata.id} compact />
            </div>
          )}
        </Card>
      )}

      <Tabs tabs={artifactTabs} activeTab={activeTab} onTabChange={setActiveTab}>{tabContent[activeTab]?.()}</Tabs>

      {!isOwnedCompatibilityRoute ? (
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
      ) : null}
    </div>
  );
}
