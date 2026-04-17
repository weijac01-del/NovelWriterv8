import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getExportCenter } from '../../api/client';
import type { GoldenPathPlanningSummary, GoldenPathSpecSummary, RunDetail, ExportFile } from '../../types/api';
import { formatExportFile, formatWorkflowMode, formatWorkflowModeNote, surfaceIcon } from '../../utils/displayLabels';
import { PlanningView } from './PlanningView';
import { buildProjectPath } from '../../utils/projectRoutes';
import { useProjectHandoffState, surfaceToPath } from '../../hooks/useProjectHandoffState';

interface ResultsStepProps {
  runId: string;
  runDetail: RunDetail;
}

function documentLabel(prefix: string, index: number): string {
  return `${prefix} ${index + 1}`;
}

function extractChapterNumber(value: string): number | null {
  const direct = value.match(/chapter[-_\s]?(\d+)/i) ?? value.match(/\bch[-_\s]?(\d+)\b/i);
  if (!direct) return null;
  const parsed = Number(direct[1]);
  return Number.isFinite(parsed) ? parsed : null;
}

function makeArtifactLabel(
  artifactId: string,
  opts: {
    kind: 'concept' | 'blueprint' | 'planning' | 'draft' | 'qa' | 'revision' | 'other';
    index: number;
    total?: number;
    projectTitle?: string | null;
    chapterCount?: number | null;
  },
): string {
  const { kind, index, total = 1, projectTitle, chapterCount } = opts;
  if (kind === 'concept') {
    if (total === 1) return projectTitle ? `Selected concept for ${projectTitle}` : 'Selected story concept';
    return `Concept option ${index + 1}`;
  }
  if (kind === 'blueprint') {
    return total > 1 ? `Novel Blueprint ${index + 1}` : 'Novel Blueprint';
  }
  if (kind === 'planning') {
    if (chapterCount && chapterCount > 0) {
      return total > 1
        ? `Planning Studio packet set ${index + 1} (${chapterCount} chapters)`
        : `Planning Studio packet set (${chapterCount} chapters)`;
    }
    return `Planning Studio document ${index + 1}`;
  }
  if (kind === 'draft') {
    const chapterNumber = extractChapterNumber(artifactId);
    return chapterNumber ? `Chapter ${chapterNumber} draft` : documentLabel('Chapter draft', index);
  }
  if (kind === 'qa') return documentLabel('Editorial assessment', index);
  if (kind === 'revision') return total > 1 ? `Revision Plan ${index + 1}` : 'Revision Plan';
  return documentLabel('Project document', index);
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
  const planningChapterCount = planningSummary && typeof planningSummary.chapter_count === 'number'
    ? planningSummary.chapter_count
    : null;
  const specSummary = (runDetail.checkpoint['spec_summary'] as GoldenPathSpecSummary | null | undefined) ?? null;
  const projectId = (runDetail.checkpoint['project_id'] as string | undefined) ?? null;
  const exports = filterProjectExports(allExports, runId, projectId);
  const projectPath = (
    path: string,
    extra: Record<string, string | number | boolean | null | undefined> = {},
  ) => buildProjectPath(path, projectId, extra);
  const blueprintLink = projectPath('/blueprint');
  const workstationLink = projectPath('/workstation');
  const planningLink = projectPath('/planning');
  const sessionDetailsLink = projectPath(`/runs/${encodeURIComponent(runId)}`);
  const editorialLink = projectPath('/workstation', { focus: 'editorial' });
  const revisionLink = projectPath('/workstation', { focus: 'revision' });
  const exportLink = projectPath('/workstation', { focus: 'export', inspector: 'export' });

  // Project handoff state for guided next actions
  const {
    handoff,
    surfaces,
    blockers,
    isLoading: handoffLoading,
    isExportReady,
    hasEditorialIssues,
    governanceActions,
    actions,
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
    : 'pending';

  const handoffExportBlockers = handoff?.export_blockers
    ?? blockers.filter((blocker) => blocker.type === 'export').map((blocker) => blocker.message);
  const govExportBlockers = handoffExportBlockers;
  const exportReady = qaStatus === 'passed'
    && !hasEditorialIssues
    && (actions.export?.allowed ?? isExportReady);
  const workflowCompleted = overallStatus === 'completed';
  const showReadyCelebration = workflowCompleted && exportReady && !isFailed;
  const showCompletedNeedsAttention = workflowCompleted && !exportReady && !isFailed;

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
  const draftedChapterCount = draftArtifacts.length > 0 ? draftArtifacts.length : null;

  const severityIcon = (severity: string) => {
    if (severity === 'error' || severity === 'critical') return '🔴';
    if (severity === 'warning' || severity === 'high') return '🟡';
    return '🔵';
  };
  const prioritizedNextActions: string[] = [];
  if (hasEditorialIssues) prioritizedNextActions.push('Resolve editorial findings in Writing Studio.');
  if (qaStatus === 'pending') prioritizedNextActions.push('Confirm Editorial Review status before export.');
  if (!specLocked) prioritizedNextActions.push('Lock your Blueprint before final export decisions.');
  if (revisionArtifacts.length > 0 || handoff?.revision_applied) prioritizedNextActions.push('Review and apply the prepared revision plan.');
  if (!exportReady) prioritizedNextActions.push('Clear export blockers before downloading the final package.');
  if (prioritizedNextActions.length === 0) {
    prioritizedNextActions.push('Proceed to final export package and archive project outputs.');
  }

  return (
    <div className="gp-results">
      {/* Celebration header for successful completions */}
      {showReadyCelebration && (
        <div className="celebration-header">
          <div className="celebration-emoji">🎉</div>
          <h2 className="celebration-title">Your guided draft is ready</h2>
          <p className="celebration-subtitle">
            {runDetail.project_title ?? 'Your project'} — continue in the writer surfaces or export when you&apos;re ready
          </p>
          <div className="celebration-stats">
            {draftedChapterCount != null ? (
              <div className="celebration-stat">
                <div className="celebration-stat-value">{draftedChapterCount}</div>
                <div className="celebration-stat-label">Chapter Drafts</div>
              </div>
            ) : hasManuscriptExport ? (
              <div className="celebration-stat">
                <div className="celebration-stat-value">✓</div>
                <div className="celebration-stat-label">Manuscript Output</div>
              </div>
            ) : null}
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
              Open Planning Studio
            </Link>
            {exportReady && (
              <Link to={exportLink} className="btn btn-secondary">
                Download Export Package
              </Link>
            )}
          </div>
        </div>
      )}

      {showCompletedNeedsAttention && (
        <div className="gp-results-header">
          <h2 className="gp-results-title">Guided pass complete — review before export</h2>
          <p className="gp-results-subtitle">
            The guided pass finished, but you still have Blueprint, editorial, or export follow-up to resolve in the owner surfaces.
          </p>
        </div>
      )}

      {/* Failed workflow header */}
      {isFailed && (
        <div className="gp-results-header">
          <h2 className="gp-results-title">⚠️ Guided pass stopped early</h2>
          <p className="gp-results-subtitle">
            Here&apos;s what the project produced before the guided pass stopped.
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
              {conceptArtifacts.map((id, index) => (
                <li key={id}>
                  <Link to={sessionDetailsLink} className="gp-result-artifact-link">
                    {makeArtifactLabel(id, { kind: 'concept', index, total: conceptArtifacts.length, projectTitle: runDetail.project_title })}
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <p className="gp-result-empty">No concept documents found</p>
          )}
        </div>

        {/* Novel Blueprint */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📋</span>
            <h3 className="gp-result-card-title">Novel Blueprint</h3>
          </div>
          <p className="gp-result-card-description">
            {specLocked
              ? 'The locked blueprint for cast, plot, world, and structure.'
              : 'Your current blueprint draft for cast, plot, world, and structure.'}
          </p>
          {specArtifacts.length > 0 ? (
            <ul className="gp-result-artifact-list">
              {specArtifacts.map((id, index) => (
                <li key={id}>
                  <Link to={blueprintLink} className="gp-result-artifact-link">
                    {makeArtifactLabel(id, { kind: 'blueprint', index, total: specArtifacts.length })}
                  </Link>
                  <Link to={blueprintLink} className="gp-result-review-link">Edit in Blueprint →</Link>
                </li>
              ))}
            </ul>
          ) : (
            <p className="gp-result-empty">No blueprint document found</p>
          )}
        </div>

        {/* Planning Studio */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">🗺️</span>
            <h3 className="gp-result-card-title">Planning Studio</h3>
          </div>
          <p className="gp-result-card-description">
            Chapter Packets, Scene Cards, Sequence Notes, and Planning Notes.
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
              {planningArtifacts.map((id, index) => (
                <li key={id}>
                  <Link to={planningLink} className="gp-result-artifact-link">
                    {makeArtifactLabel(id, { kind: 'planning', index, total: planningArtifacts.length, chapterCount: planningChapterCount })}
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
              {draftArtifacts.map((id, index) => (
                <li key={id}>
                  <Link to={workstationLink} className="gp-result-artifact-link">
                    {makeArtifactLabel(id, { kind: 'draft', index, total: draftArtifacts.length })}
                  </Link>
                </li>
              ))}
            </ul>
          ) : hasManuscriptExport ? (
            <p className="gp-result-card-description">
              Manuscript available in the Export Package below.
            </p>
          ) : (
            <p className="gp-result-empty">No manuscript draft is available yet</p>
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
                  {qaArtifacts.map((id, index) => (
                    <Link key={id} to={editorialLink} className="gp-result-artifact-link">
                     📄 {makeArtifactLabel(id, { kind: 'qa', index, total: qaArtifacts.length })}
                   </Link>
                 ))}
               </div>
              
              {qaArtifacts.length === 0 && issues.length === 0 && continuity.length === 0 && (
                <p className="gp-result-empty">No editorial review notes are available yet</p>
              )}
            </div>
          ) : (
            <p className="gp-result-empty">No editorial review notes are available yet</p>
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
              {revisionArtifacts.map((id, index) => (
                <li key={id}>
                  <Link to={revisionLink} className="gp-result-artifact-link">
                    {makeArtifactLabel(id, { kind: 'revision', index, total: revisionArtifacts.length })}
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

      {/* Export Package section */}
      <div className="gp-results-export">
        <div className="gp-result-card gp-result-card--wide gp-result-card--export">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📦</span>
            <h3 className="gp-result-card-title">Export &amp; Readiness</h3>
          </div>
          {!isFailed && (
            <div className="gp-result-export-readiness" data-testid="export-readiness" style={{ marginBottom: '1rem' }}>
              {exportReady ? (
                <div style={{ background: 'var(--color-green-50, #f0fdf4)', border: '1px solid var(--color-green-200, #bbf7d0)', borderRadius: '0.375rem', padding: '0.75rem 1rem' }}>
                  <strong style={{ color: 'var(--color-green-800, #166534)' }}>✅ Project is ready for export.</strong>
                  <p style={{ margin: '0.25rem 0 0', fontSize: '0.875rem', color: 'var(--color-green-700, #15803d)' }}>
                    All checks have passed. Download your finished project below.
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
                  Includes the final manuscript, Blueprint, Planning Studio materials, and editorial assessments in a single organized folder.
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
            <p className="gp-result-empty">No export files available yet</p>
          )}
        </div>
      </div>

      {/* Other Documents */}
      {otherArtifacts.length > 0 && (
        <div className="gp-results-other">
          <h3 className="gp-results-other-title">Other Documents</h3>
          <ul className="gp-result-artifact-list">
            {otherArtifacts.map((id, index) => (
              <li key={id}>
                <span className="gp-result-artifact-link gp-result-artifact-text">
                  {makeArtifactLabel(id, { kind: 'other', index, total: otherArtifacts.length })}
                </span>
              </li>
            ))}
          </ul>
          <p className="text-sm text-muted gp-result-helper-text">
            Need the workflow record for these supporting files?{' '}
            <Link to={sessionDetailsLink} className="gp-result-inline-link">
              View session details →
            </Link>
          </p>
        </div>
      )}

      {/* Project handoff — next actions */}
      <div className="gp-results-next" data-testid="project-handoff">
        <h3 className="gp-results-next-title">
          {isFailed ? 'Continue from the owner surfaces' : 'Keep working in the owner surfaces'}
        </h3>
        <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
          This page is a guided summary only. Keep editing authority in Blueprint, Planning Studio, and Writing Studio.
        </p>
        <div className="card mb-3" style={{ padding: '0.75rem 1rem' }}>
          <h4 className="text-sm font-semibold mb-1">Recommended next steps</h4>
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
                <strong>Action items:</strong>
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
                <Link to={projectPath('/blueprint')} className="gp-results-next-option">
                  <span>📘</span> <span>Open Blueprint</span>
                </Link>
              )}
              <Link to={planningLink} className="gp-results-next-option">
                <span>📋</span> <span>Open Planning Studio</span>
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
        <Link to={blueprintLink} className="btn btn-secondary" data-testid="open-blueprint">
          📘 Open Blueprint
        </Link>
        <Link to={planningLink} className="btn btn-secondary" data-testid="open-planning-studio">
          📋 Open Planning Studio
        </Link>
        <Link to={projectPath('/analytics')} className="btn btn-secondary" data-testid="open-progress-quality">
          📊 Progress & Quality
        </Link>
        <Link to={exportLink} className="btn btn-secondary" data-testid="open-release-readiness">
          📦 Open Release Readiness
        </Link>
      </div>
      <p className="text-sm text-muted gp-result-helper-text">
        Need the guided session record?{' '}
        <Link to={sessionDetailsLink} className="gp-result-inline-link">
          View session details →
        </Link>
      </p>
    </div>
  );
}
