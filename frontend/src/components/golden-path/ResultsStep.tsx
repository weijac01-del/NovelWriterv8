import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getExportCenter, getGovernanceExportReadiness } from '../../api/client';
import type { GoldenPathPlanningSummary, GoldenPathSpecSummary, RunDetail, ExportFile } from '../../types/api';
import { formatExportFile, formatWorkflowMode, formatWorkflowModeNote, surfaceIcon } from '../../utils/displayLabels';
import { PlanningView } from './PlanningView';
import { buildProjectPath } from '../../utils/projectRoutes';
import { useProjectHandoffState, surfaceToPath } from '../../hooks/useProjectHandoffState';

interface ResultsStepProps {
  runId: string;
  runDetail: RunDetail;
}

function filterArtifactsByType(
  artifacts: string[],
  matcher: (artifactId: string) => boolean,
): string[] {
  return [...new Set(artifacts.filter(matcher))];
}

function filterProjectExports(
  exports: ExportFile[],
  runId: string,
  projectId: string | null,
): ExportFile[] {
  const runScoped = exports.filter((file) => file.path.includes(runId));
  if (runScoped.length > 0) return runScoped;
  if (!projectId) return [];
  const projectPathToken = `/${projectId.toLowerCase()}/`;
  return exports.filter((file) => file.path.toLowerCase().includes(projectPathToken));
}

export function ResultsStep({ runId, runDetail }: ResultsStepProps) {
  const exportQuery = useQuery({
    queryKey: ['exports'],
    queryFn: getExportCenter,
  });

  const overallStatus = (runDetail.checkpoint['status'] as string) ?? 'unknown';
  const isFailed = overallStatus === 'failed';
  const artifacts = runDetail.artifacts ?? [];
  const issues = runDetail.issues ?? [];
  const continuity = runDetail.continuity ?? [];
  const allExports = exportQuery.data?.exports ?? [];
  const planningSummary = (runDetail.checkpoint['planning_summary'] as GoldenPathPlanningSummary | null | undefined) ?? null;
  const specSummary = (runDetail.checkpoint['spec_summary'] as GoldenPathSpecSummary | null | undefined) ?? null;
  const projectId = (runDetail.checkpoint['project_id'] as string | undefined) ?? null;
  const exports = filterProjectExports(allExports, runId, projectId);
  const projectPath = (
    path: string,
    extra: Record<string, string | number | boolean | null | undefined> = {},
  ) => buildProjectPath(path, projectId, extra);
  const workstationLink = projectPath('/workstation');
  const planningLink = projectPath('/workstation', { tab: 'planning' });
  const editorialLink = projectPath('/workstation', { focus: 'editorial' });
  const revisionLink = projectPath('/workstation', { focus: 'revision' });
  const exportLink = projectPath('/workstation', { focus: 'export', inspector: 'export' });

  // Project handoff state — governed next-action intelligence
  const {
    handoff,
    surfaces,
    blockers,
    isLoading: handoffLoading,
    isExportReady,
    hasEditorialIssues,
    governanceActions,
  } = useProjectHandoffState(projectId);

  const specLocked = Boolean(runDetail.checkpoint['spec_locked']);
  const revisionApplied = Boolean(runDetail.checkpoint['revision_applied']);
  const qaPassed = runDetail.checkpoint['qa_passed'];
  const workflowMode = specSummary?.workflow_mode ?? null;
  const modeNote = specSummary?.mode_note ?? formatWorkflowModeNote(workflowMode, specSummary?.default_mode ?? false);
  const qaStatus: string =
    qaPassed === true ? 'passed'
    : qaPassed === false ? 'failed'
    : issues.length > 0 ? 'issues'
    : isFailed ? 'failed'
    : overallStatus === 'completed' ? 'passed'
    : 'pending';

  // Governance-aware export readiness (supplements workflow-level check)
  const govExportQuery = useQuery({
    queryKey: ['governance-export-readiness', projectId],
    queryFn: () => getGovernanceExportReadiness(projectId!),
    enabled: !!projectId && !isFailed,
    staleTime: 15_000,
  });
  const handoffExportBlockers = handoff?.export_blockers
    ?? blockers.filter((blocker) => blocker.type === 'export').map((blocker) => blocker.message);
  const govExportReady = govExportQuery.data?.ready ?? isExportReady;
  const govExportBlockers = govExportQuery.data?.blocking_reasons ?? handoffExportBlockers;
  const exportReady = qaStatus === 'passed'
    && !hasEditorialIssues
    && isExportReady
    && (govExportQuery.data ? govExportReady : true);

  // Group artifacts by likely type based on ID patterns
  const conceptArtifacts = filterArtifactsByType(
    artifacts,
    (a) => a.toLowerCase().includes('concept') || a.toLowerCase().startsWith('cpt-'),
  );
  const specArtifacts = filterArtifactsByType(
    artifacts,
    (a) => a.toLowerCase().includes('spec') || a.toLowerCase().startsWith('spec-'),
  );
  const planningArtifacts = filterArtifactsByType(
    artifacts,
    (a) => a.toLowerCase().includes('plan') || a.toLowerCase().includes('outline') || a.toLowerCase().includes('beat'),
  );
  const draftArtifacts = filterArtifactsByType(
    artifacts,
    (a) => {
      const lower = a.toLowerCase();
      return lower.includes('draft') || lower.includes('chapter') || lower.startsWith('manu-') || lower.includes('manuscript');
    },
  );
  const qaArtifacts = filterArtifactsByType(
    artifacts,
    (a) => a.toLowerCase().includes('qa') || a.toLowerCase().includes('evaluation') || a.toLowerCase().includes('quality'),
  );
  const revisionArtifacts = filterArtifactsByType(
    artifacts,
    (a) => a.toLowerCase().includes('revision') || a.toLowerCase().includes('rev-'),
  );
  const otherArtifacts = artifacts.filter(
    (a) =>
      !conceptArtifacts.includes(a) &&
      !specArtifacts.includes(a) &&
      !planningArtifacts.includes(a) &&
      !draftArtifacts.includes(a) &&
      !qaArtifacts.includes(a) &&
      !revisionArtifacts.includes(a),
  );

  const hasManuscriptExport = exports.some((f) => {
    const lower = f.name.toLowerCase();
    return lower.includes('manuscript') || lower.includes('novel') || lower.includes('draft');
  });
  const primaryEditableArtifact = specArtifacts[0] ?? draftArtifacts[0] ?? artifacts[0] ?? null;

  const severityIcon = (severity: string) => {
    if (severity === 'error' || severity === 'critical') return '🔴';
    if (severity === 'warning' || severity === 'high') return '🟡';
    return '🔵';
  };
  const prioritizedNextActions: string[] = [];
  if (hasEditorialIssues) prioritizedNextActions.push('Resolve editorial findings in Writing Studio.');
  if (!specLocked) prioritizedNextActions.push('Complete blueprint readiness and lock before deeper drafting/export decisions.');
  if (revisionArtifacts.length > 0 || handoff?.revision_applied) prioritizedNextActions.push('Review and apply the prepared revision plan.');
  if (!exportReady) prioritizedNextActions.push('Clear export blockers and governance prerequisites.');
  if (prioritizedNextActions.length === 0) {
    prioritizedNextActions.push('Proceed to final export package and archive project outputs.');
  }

  return (
    <div className="gp-results">
      {/* Celebration header for successful completions */}
      {!isFailed && (
        <div className="celebration-header">
          <div className="celebration-emoji">🎉</div>
          <h2 className="celebration-title">Your novel project is ready!</h2>
          <p className="celebration-subtitle">
            {runDetail.project_title ?? 'Your Novel'} — workflow complete
          </p>
          <div className="celebration-stats">
            <div className="celebration-stat">
              <div className="celebration-stat-value">{draftArtifacts.length}</div>
              <div className="celebration-stat-label">Chapters Drafted</div>
            </div>
            <div className="celebration-stat">
              <div className="celebration-stat-value">{specLocked ? '✓' : '—'}</div>
              <div className="celebration-stat-label">Blueprint Locked</div>
            </div>
            <div className="celebration-stat">
              <div className="celebration-stat-value">{qaStatus === 'passed' ? '✓' : issues.length > 0 ? issues.length : '—'}</div>
              <div className="celebration-stat-label">Editorial Review</div>
            </div>
          </div>
          <div className="celebration-actions">
            <Link to={workstationLink} className="btn btn-primary">
              Continue in Writing Studio
            </Link>
            <Link to={planningLink} className="btn btn-secondary">
              Open Planning Board
            </Link>
            {exportReady && (
              <Link to={exportLink} className="btn btn-secondary">
                Download Export Package
              </Link>
            )}
          </div>
        </div>
      )}

      {/* Failed workflow header */}
      {isFailed && (
        <div className="gp-results-header">
          <h2 className="gp-results-title">⚠️ Partial Project Files</h2>
          <p className="gp-results-subtitle">
            The workflow did not complete fully. Here is what was produced before the error.
          </p>
          <p className="gp-results-run-id">
            Workflow: <Link to={projectPath(`/runs/${encodeURIComponent(runId)}`)}><code>{runId}</code></Link>
          </p>
        </div>
      )}

      {/* Status badges */}
        <div className="gp-results-status-bar">
          {workflowMode && (
            <span className={`gp-status-badge ${workflowMode === 'quick_draft' ? 'gp-status-badge--warning' : 'gp-status-badge--info'}`}>
              🧭 {formatWorkflowMode(workflowMode)}
            </span>
          )}
          <span className={`gp-status-badge ${specLocked ? 'gp-status-badge--success' : 'gp-status-badge--pending'}`}>
            {specLocked ? '🔒 Blueprint Locked' : '📋 Blueprint Pending'}
          </span>
        <span className={`gp-status-badge ${qaStatus === 'passed' ? 'gp-status-badge--success' : qaStatus === 'failed' ? 'gp-status-badge--error' : qaStatus === 'issues' ? 'gp-status-badge--warning' : 'gp-status-badge--pending'}`}>
          {qaStatus === 'passed' ? '✅ Editorial Review Passed'
            : qaStatus === 'failed' ? '❌ Editorial Review Failed'
            : qaStatus === 'issues' ? `⚠️ ${issues.length} Editorial Issue${issues.length !== 1 ? 's' : ''}`
            : '🔍 Editorial Review Pending'}
        </span>
        {continuity.length > 0 && (
          <span className="gp-status-badge gp-status-badge--info">
            📊 {continuity.length} Continuity Check{continuity.length !== 1 ? 's' : ''}
          </span>
        )}
        {revisionApplied && (
          <span className="gp-status-badge gp-status-badge--info">
            🔄 Revision Plan Ready
          </span>
        )}
      </div>

      {/* Editorial Review Gate Summary */}
      {(qaStatus === 'failed' || qaStatus === 'issues') && (
        <div className="gp-results-gate-summary" style={{ background: 'var(--color-red-50, #fef2f2)', border: '1px solid var(--color-red-200, #fecaca)', borderRadius: '0.5rem', padding: '1rem 1.25rem', marginBottom: '1.5rem' }}>
          <strong style={{ color: 'var(--color-red-900, #7f1d1d)' }}>Editorial Review requires attention.</strong>
          <p style={{ margin: '0.25rem 0 0', color: 'var(--color-red-800, #991b1b)', fontSize: '0.875rem' }}>
            {issues.length} issue{issues.length !== 1 ? 's were' : ' was'} found during editorial assessment.
            {revisionApplied
              ? ' A revision plan has been prepared to address these findings. Review the details below.'
              : ' Review the findings below and consider the suggested revisions before finalizing your manuscript.'}
          </p>
        </div>
      )}
      {qaStatus === 'passed' && (
        <div className="gp-results-gate-summary" style={{ background: 'var(--color-green-50, #f0fdf4)', border: '1px solid var(--color-green-200, #bbf7d0)', borderRadius: '0.5rem', padding: '1rem 1.25rem', marginBottom: '1.5rem' }}>
          <strong style={{ color: 'var(--color-green-900, #14532d)' }}>Editorial Review passed.</strong>
          <p style={{ margin: '0.25rem 0 0', color: 'var(--color-green-800, #166534)', fontSize: '0.875rem' }}>
            Your manuscript has cleared editorial checks. You may proceed to export your finished project.
          </p>
        </div>
      )}
      {workflowMode && (
        <div className="gp-results-mode-note">
          <strong>{formatWorkflowMode(workflowMode)} mode.</strong> {modeNote}
        </div>
      )}

      {/* Results cards */}
      <div className="gp-results-grid">
        {/* Story Concept */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">💡</span>
            <h3 className="gp-result-card-title">Story Concept</h3>
          </div>
          <p className="gp-result-card-description">
            The selected story concept that drives the entire novel.
          </p>
          {conceptArtifacts.length > 0 ? (
            <ul className="gp-result-artifact-list">
              {conceptArtifacts.map((id) => (
                <li key={id}>
                  <Link to={projectPath(`/artifacts/${encodeURIComponent(id)}`)} className="gp-result-artifact-link">
                    {id}
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <p className="gp-result-empty">No concept documents were generated for this run</p>
          )}
        </div>

        {/* Novel Blueprint */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📋</span>
            <h3 className="gp-result-card-title">Novel Blueprint</h3>
          </div>
          <p className="gp-result-card-description">
            The locked blueprint: cast, plot, world, and structure.
          </p>
          {specArtifacts.length > 0 ? (
            <ul className="gp-result-artifact-list">
              {specArtifacts.map((id) => (
                <li key={id}>
                  <Link to={projectPath(`/artifacts/${encodeURIComponent(id)}`)} className="gp-result-artifact-link">
                    {id}
                  </Link>
                  {id.startsWith('SPEC-') && (
                    <Link
                      to={projectPath(`/editor/${encodeURIComponent(id)}`, { workflow: 'spec-review' })}
                      className="gp-result-review-link"
                    >
                      Review Blueprint →
                    </Link>
                  )}
                </li>
              ))}
            </ul>
          ) : (
            <p className="gp-result-empty">No Blueprint document was generated for this run</p>
          )}
        </div>

        {/* Planning Board */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">🗺️</span>
            <h3 className="gp-result-card-title">Planning Board</h3>
          </div>
          <p className="gp-result-card-description">
            Chapter outlines, beat sheets, and narrative arc plans.
          </p>
          {planningSummary ? (
            <div className="gp-result-planning-summary">
              <PlanningView
                planningSummary={planningSummary}
                projectId={projectId}
                compact
              />
            </div>
          ) : planningArtifacts.length > 0 ? (
            <ul className="gp-result-artifact-list">
              {planningArtifacts.map((id) => (
                <li key={id}>
                  <Link to={projectPath(`/artifacts/${encodeURIComponent(id)}`)} className="gp-result-artifact-link">
                    {id}
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <p className="gp-result-empty">Planning documents included in workflow details</p>
          )}
        </div>

        {/* Manuscript Draft */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📝</span>
            <h3 className="gp-result-card-title">Manuscript Draft</h3>
          </div>
          <p className="gp-result-card-description">
            The full chapter drafts written by the system.
          </p>
          {draftArtifacts.length > 0 ? (
            <ul className="gp-result-artifact-list">
              {draftArtifacts.map((id) => (
                <li key={id}>
                  <Link to={projectPath(`/artifacts/${encodeURIComponent(id)}`)} className="gp-result-artifact-link">
                    {id}
                  </Link>
                </li>
              ))}
            </ul>
          ) : hasManuscriptExport ? (
            <p className="gp-result-card-description">
              Manuscript available in the Export Package below.
            </p>
          ) : (
            <p className="gp-result-empty">No manuscript draft is currently available for this run</p>
          )}
        </div>

        {/* Editorial Review & Continuity Gate */}
        <div className={`gp-result-card gp-result-card--wide ${qaStatus === 'failed' || qaStatus === 'issues' ? 'gp-result-card--attention' : ''}`} data-testid="editorial-checkpoint">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">🔍</span>
            <h3 className="gp-result-card-title">Editorial Review Checkpoint</h3>
          </div>
          <p className="gp-result-card-description">
            Editorial findings, continuity checks, and required revisions before finalization.
          </p>
          {(qaArtifacts.length > 0 || continuity.length > 0 || issues.length > 0) ? (
            <div className="gp-result-qa-summary">
              {issues.length > 0 && (
                <div className="gp-result-issues">
                  <div className="gp-result-issues-header">
                    <span className="gp-status-badge gp-status-badge--error">Revision Required</span>
                    <span className="gp-result-issues-heading">
                      {issues.length} editorial issue{issues.length !== 1 ? 's' : ''} found
                    </span>
                  </div>
                  <ul className="gp-result-issues-list">
                    {issues.slice(0, 5).map((issue) => (
                      <li key={issue.id} className={`gp-result-issue gp-result-issue--${issue.severity}`}>
                        <div className="gp-result-issue-row">
                          <span className="gp-result-issue-severity" title={issue.severity}>
                            {severityIcon(issue.severity)}
                          </span>
                          <div>
                            <span className="gp-result-issue-desc">{issue.description}</span>
                            {issue.recommendation && (
                              <p className="gp-result-issue-recommendation">
                                <strong>Required Fix:</strong> {issue.recommendation}
                              </p>
                            )}
                            {issue.location && (
                              <p className="gp-result-issue-location">
                                Location: {issue.location}
                              </p>
                            )}
                          </div>
                        </div>
                      </li>
                    ))}
                    {issues.length > 5 && (
                      <li className="gp-result-issue-more">
                        <Link to={projectPath(`/runs/${encodeURIComponent(runId)}`)} className="gp-result-inline-link">
                          View all {issues.length} editorial findings →
                        </Link>
                      </li>
                    )}
                  </ul>
                  {/* Actionable editorial entry point */}
                  <div className="gp-result-editorial-action" style={{ marginTop: '0.75rem' }}>
                    <Link
                      to={editorialLink}
                      className="btn btn-secondary"
                      data-testid="editorial-open-studio"
                    >
                      🖊️ Address Issues in Writing Studio →
                    </Link>
                  </div>
                </div>
              )}
              
               <div className="gp-result-supporting-links">
                 {continuity.length > 0 && (
                   <div className="gp-result-supporting-pill">
                     <strong>{continuity.length}</strong> continuity check{continuity.length !== 1 ? 's' : ''} completed
                   </div>
                 )}
                 {qaArtifacts.map((id) => (
                   <Link key={id} to={projectPath(`/artifacts/${encodeURIComponent(id)}`)} className="gp-result-artifact-link">
                    📄 View Editorial Assessment ({id})
                  </Link>
                ))}
              </div>
              
              {qaArtifacts.length === 0 && issues.length === 0 && continuity.length === 0 && (
                <p className="gp-result-empty">No editorial review notes are available for this run</p>
              )}
            </div>
          ) : (
            <p className="gp-result-empty">No editorial review notes are available for this run</p>
          )}
        </div>
      </div>

      {/* Revision Plan section */}
      {revisionArtifacts.length > 0 && (
        <div className="gp-results-revision">
          <div className="gp-result-card gp-result-card--wide">
            <div className="gp-result-card-header">
              <span className="gp-result-card-icon">🔄</span>
              <h3 className="gp-result-card-title">Revision Plan</h3>
            </div>
            <p className="gp-result-card-description">
              A revision plan was prepared to address editorial findings.
            </p>
            <ul className="gp-result-artifact-list">
              {revisionArtifacts.map((id) => (
                <li key={id}>
                  <Link to={projectPath(`/artifacts/${encodeURIComponent(id)}`)} className="gp-result-artifact-link">
                    {id}
                  </Link>
                </li>
              ))}
            </ul>
            <div className="gp-result-editorial-action" style={{ marginTop: '0.75rem' }}>
              <Link
                to={revisionLink}
                className="btn btn-secondary"
                data-testid="revision-open-studio"
              >
                🔄 Review Revision Work in Writing Studio →
              </Link>
            </div>
          </div>
        </div>
      )}

      {/* Export Package section — governance-aware */}
      <div className="gp-results-export">
        <div className="gp-result-card gp-result-card--wide gp-result-card--export">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📦</span>
            <h3 className="gp-result-card-title">Export &amp; Readiness</h3>
          </div>
          {/* Governance-aware readiness indicator */}
          {!isFailed && (
            <div className="gp-result-export-readiness" data-testid="export-readiness" style={{ marginBottom: '1rem' }}>
              {exportReady ? (
                <div style={{ background: 'var(--color-green-50, #f0fdf4)', border: '1px solid var(--color-green-200, #bbf7d0)', borderRadius: '0.375rem', padding: '0.75rem 1rem' }}>
                  <strong style={{ color: 'var(--color-green-800, #166534)' }}>✅ Project is ready for export.</strong>
                  <p style={{ margin: '0.25rem 0 0', fontSize: '0.875rem', color: 'var(--color-green-700, #15803d)' }}>
                    All governed checks have passed. Download your finished project below.
                  </p>
                </div>
              ) : (
                <div style={{ background: 'var(--color-amber-50, #fffbeb)', border: '1px solid var(--color-amber-200, #fde68a)', borderRadius: '0.375rem', padding: '0.75rem 1rem' }}>
                  <strong style={{ color: 'var(--color-amber-800, #92400e)' }}>⚠️ Export has unresolved prerequisites.</strong>
                  {(govExportBlockers.length > 0 || blockers.length > 0 || hasEditorialIssues) && (
                    <ul style={{ margin: '0.25rem 0 0', paddingLeft: '1.25rem', fontSize: '0.875rem', color: 'var(--color-amber-700, #b45309)' }}>
                      {hasEditorialIssues && <li>Editorial issues require review before export</li>}
                      {govExportBlockers.map((r, i) => <li key={`gov-${i}`}>{r}</li>)}
                      {blockers.map((b, i) => <li key={`blk-${i}`}>{b.message}</li>)}
                    </ul>
                  )}
                  <p style={{ margin: '0.5rem 0 0', fontSize: '0.875rem' }}>
                    <Link to={exportLink} style={{ fontWeight: 500 }}>Open release readiness in Writing Studio →</Link> to resolve these before exporting.
                  </p>
                </div>
              )}
            </div>
          )}
          <p className="gp-result-card-description">
            {isFailed
              ? 'The workflow did not fully complete. Some export files may be available.'
              : 'Download your finished project files below.'}
          </p>
          {exports.length > 0 ? (
            <div className="gp-result-export-section">
              {/* Full-package zip download - Massive Primary CTA */}
              <div className="gp-result-export-zip">
                <h4 className="gp-result-export-zip-title">Complete Project Archive</h4>
                <p className="gp-result-export-zip-copy">
                  Includes the final manuscript, novel blueprint, planning board, and editorial assessments in a single organized folder.
                </p>
                <a
                  href={`/api/export-center/zip?run_id=${encodeURIComponent(runId)}`}
                  className="btn btn-primary gp-export-zip-btn"
                  download={`project-${runId}.zip`}
                  data-testid="export-download-zip"
                >
                  ⬇ Download Final Export Package (.zip)
                </a>
              </div>

              {(() => {
                const primaryExports = exports.filter((f) => {
                  const lower = f.name.toLowerCase();
                  return lower.includes('manuscript') || lower.includes('novel') || lower.includes('blueprint') || lower.includes('spec') || lower.includes('draft');
                });
                const supportingExports = exports.filter((f) => !primaryExports.includes(f));
                const renderExportItem = (file: ExportFile) => {
                  const { label, description } = formatExportFile(file.name);
                  return (
                    <li key={file.path} className="gp-result-export-item">
                      <div className="gp-result-export-info">
                        <span className="gp-result-export-name">{label}</span>
                        <span className="gp-result-export-desc">{description}</span>
                        <span className="gp-result-export-meta">
                          {file.format.toUpperCase()} · {(file.size / 1024).toFixed(1)} KB
                        </span>
                      </div>
                      <a
                        href={file.download_url ?? `/api/export-center/download?path=${encodeURIComponent(file.path)}`}
                        className="btn btn-secondary gp-export-download-btn"
                        download={file.name}
                        data-testid={`export-download-${file.name}`}
                      >
                        ⬇ Download
                      </a>
                    </li>
                  );
                };
                return (
                  <>
                    {primaryExports.length > 0 && (
                      <>
                        <h4 className="text-sm font-semibold mt-4 mb-2">Primary Deliverables</h4>
                        <ul className="gp-result-export-list">{primaryExports.map(renderExportItem)}</ul>
                      </>
                    )}
                    {supportingExports.length > 0 && (
                      <>
                        <h4 className="text-sm font-semibold mt-4 mb-2">Supporting Files</h4>
                        <ul className="gp-result-export-list">{supportingExports.map(renderExportItem)}</ul>
                      </>
                    )}
                    {primaryExports.length === 0 && supportingExports.length === 0 && (
                      <ul className="gp-result-export-list">{exports.map(renderExportItem)}</ul>
                    )}
                  </>
                );
              })()}
            </div>
          ) : (
            <p className="gp-result-empty">No export files are currently available for this run</p>
          )}
        </div>
      </div>

      {/* Other Documents */}
      {otherArtifacts.length > 0 && (
        <div className="gp-results-other">
          <h3 className="gp-results-other-title">Other Documents</h3>
          <ul className="gp-result-artifact-list">
            {otherArtifacts.map((id) => (
              <li key={id}>
                <Link to={projectPath(`/artifacts/${encodeURIComponent(id)}`)} className="gp-result-artifact-link">
                  {id}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Governed Project Handoff — Next Actions */}
      <div className="gp-results-next" data-testid="project-handoff">
        <h3 className="gp-results-next-title">
          {isFailed ? 'Recommended Next Steps' : 'Continue Your Project'}
        </h3>
        <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
          What’s next: (1) resolve editorial/revision blockers, (2) confirm release readiness, (3) export the final package.
        </p>
        <div className="card mb-3" style={{ padding: '0.75rem 1rem' }}>
          <h4 className="text-sm font-semibold mb-1">Prioritized action checklist</h4>
          <ol className="text-sm text-muted" style={{ paddingLeft: '1rem', margin: 0 }}>
            {prioritizedNextActions.map((action, index) => (
              <li key={`${action}-${index}`}>{action}</li>
            ))}
          </ol>
        </div>
        {/* Handoff state summary */}
        {handoff && (
          <div className="gp-results-handoff-summary" data-testid="handoff-summary">
            {hasEditorialIssues && !handoff.revision_applied && (
              <p className="gp-results-handoff-alert" style={{ color: 'var(--color-amber-700, #b45309)', fontWeight: 500 }}>
                ⚠️ Editorial review identified issues. Address these before finalizing export.
              </p>
            )}
            {handoff.revision_applied && (
              <p className="gp-results-handoff-alert" style={{ color: 'var(--color-blue-700, #1d4ed8)', fontWeight: 500 }}>
                🔄 A revision plan has been prepared. Review it in Writing Studio.
              </p>
            )}
            {!exportReady && govExportBlockers.length > 0 && (
              <div className="gp-results-handoff-blockers" data-testid="export-blockers">
                <strong style={{ color: 'var(--color-red-700, #b91c1c)' }}>Export blocked:</strong>
                <ul style={{ margin: '0.25rem 0 0', paddingLeft: '1.25rem', fontSize: '0.875rem' }}>
                  {govExportBlockers.map((reason, i) => <li key={i}>{reason}</li>)}
                </ul>
              </div>
            )}
            {governanceActions.length > 0 && (
              <div className="gp-results-governance-actions" data-testid="governance-actions">
                <strong>Governance actions needed:</strong>
                <ul style={{ margin: '0.25rem 0 0', paddingLeft: '1.25rem', fontSize: '0.875rem' }}>
                  {governanceActions.map((action, i) => <li key={i}>{action}</li>)}
                </ul>
              </div>
            )}
          </div>
        )}
        {/* Recommended surfaces from handoff state */}
        <div className="gp-results-next-options" data-testid="recommended-surfaces">
          {surfaces.length > 0 ? (
            surfaces.map((s, i) => (
              <Link
                key={`${s.surface}-${i}`}
                to={surfaceToPath(s, projectId)}
                className={`gp-results-next-option ${i === 0 ? 'gp-results-next-option--primary' : ''}`}
                data-testid={`handoff-surface-${s.surface}`}
              >
                <span>{surfaceIcon(s.surface)}</span>
                <span>
                  <strong>{s.label}</strong>
                  <br />
                  <span className="text-sm text-muted">{s.reason}</span>
                </span>
              </Link>
            ))
          ) : handoffLoading && projectId ? (
            <div className="gp-results-next-loading text-sm text-muted" data-testid="handoff-loading">
              Loading project-bound next steps…
            </div>
          ) : (
            <>
              {/* Fallback: static handoff options when handoff guidance is unavailable */}
              <Link to={workstationLink} className="gp-results-next-option gp-results-next-option--primary">
                <span>🖊️</span> <span>Continue in Writing Studio</span>
              </Link>
              {specArtifacts.length > 0 && (
                <Link to={projectPath(`/artifacts/${encodeURIComponent(specArtifacts[0])}`)} className="gp-results-next-option">
                  <span>📘</span> <span>Open Governing Documents</span>
                </Link>
              )}
              <Link to={planningLink} className="gp-results-next-option">
                <span>📋</span> <span>Open Planning Board</span>
              </Link>
            </>
          )}
          {/* Always available: start another project */}
          <Link to={projectPath('/new-run')} className="gp-results-next-option" data-testid="handoff-new-project">
            <span>🚀</span> <span>Begin a new project</span>
          </Link>
        </div>
      </div>

      {/* Actions bar */}
      <div className="gp-results-actions">
        <Link to={workstationLink} className="btn btn-primary" data-testid="open-writing-studio">
          🖊️ Open Writing Studio
        </Link>
        <Link to={projectPath(`/runs/${encodeURIComponent(runId)}`)} className="btn btn-secondary">
          View Workflow Details
        </Link>
        <Link to={projectPath('/artifacts')} className="btn btn-secondary">
          View in Document Library
        </Link>
        {primaryEditableArtifact && (
          <Link to={projectPath(`/editor/${encodeURIComponent(primaryEditableArtifact)}`)} className="btn btn-secondary">
            Open in Editor
          </Link>
        )}
        <Link to={projectPath('/analytics')} className="btn btn-secondary" data-testid="open-progress-quality">
          📊 Progress &amp; Quality
        </Link>
      </div>
    </div>
  );
}
