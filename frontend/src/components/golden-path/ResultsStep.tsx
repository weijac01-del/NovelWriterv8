import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getExportCenter } from '../../api/client';
import type { GoldenPathPlanningSummary, RunDetail, ExportFile } from '../../types/api';
import { formatExportFile } from '../../utils/displayLabels';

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
  const runExports = allExports.filter((file) => file.path.includes(runId));
  const exports: ExportFile[] = runExports.length > 0 ? runExports : allExports;
  const planningSummary = (runDetail.checkpoint['planning_summary'] as GoldenPathPlanningSummary | null | undefined) ?? null;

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

  const specLocked = Boolean(runDetail.checkpoint['spec_locked']);
  const revisionApplied = Boolean(runDetail.checkpoint['revision_applied']);
  const qaPassed = runDetail.checkpoint['qa_passed'];
  const qaStatus: string =
    qaPassed === true ? 'passed'
    : qaPassed === false ? 'failed'
    : issues.length > 0 ? 'issues'
    : isFailed ? 'failed'
    : overallStatus === 'completed' ? 'passed'
    : 'pending';

  const severityIcon = (severity: string) => {
    if (severity === 'error' || severity === 'critical') return '🔴';
    if (severity === 'warning' || severity === 'high') return '🟡';
    return '🔵';
  };

  return (
    <div className="gp-results">
      <div className="gp-results-header">
        <h2 className="gp-results-title">
          {isFailed ? '⚠️ Partial Project Files' : '📖 Project Files'}
        </h2>
        <p className="gp-results-subtitle">
          {isFailed
            ? 'The workflow did not complete fully. Here is what was produced before the error.'
            : 'Your guided workflow is complete. Below are all the outputs organized by stage.'}
        </p>
        <p className="gp-results-run-id">
          Workflow: <Link to={`/runs/${encodeURIComponent(runId)}`}><code>{runId}</code></Link>
        </p>
      </div>

      {/* Status badges */}
      <div className="gp-results-status-bar">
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
                  <Link to={`/artifacts/${encodeURIComponent(id)}`} className="gp-result-artifact-link">
                    {id}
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
            The locked blueprint: cast, plot, world, and structure.
          </p>
          {specArtifacts.length > 0 ? (
            <ul className="gp-result-artifact-list">
              {specArtifacts.map((id) => (
                <li key={id}>
                  <Link to={`/artifacts/${encodeURIComponent(id)}`} className="gp-result-artifact-link">
                    {id}
                  </Link>
                  {id.startsWith('SPEC-') && (
                    <Link
                      to={`/editor/${encodeURIComponent(id)}?workflow=spec-review`}
                      className="gp-result-review-link"
                    >
                      Review Blueprint →
                    </Link>
                  )}
                </li>
              ))}
            </ul>
          ) : (
            <p className="gp-result-empty">No blueprint document found</p>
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
              {planningSummary.arc_summary && (
                <p className="text-sm text-muted">{planningSummary.arc_summary}</p>
              )}
              <p className="text-sm text-muted">
                {planningSummary.chapter_count} chapter{planningSummary.chapter_count === 1 ? '' : 's'} ·{' '}
                {(planningSummary.total_planned_words ?? 0).toLocaleString()} planned words
              </p>
              <ul className="gp-result-artifact-list">
                {planningSummary.chapters.slice(0, 4).map((chapter) => (
                  <li key={chapter.chapter_id}>
                    <strong>Chapter {chapter.chapter_number}: {chapter.title}</strong>
                    <div className="text-sm text-muted">{chapter.summary}</div>
                  </li>
                ))}
              </ul>
              {planningSummary.narrative_beats.length > 0 && (
                <p className="text-sm text-muted">
                  Beats: {planningSummary.narrative_beats.slice(0, 3).join(' · ')}
                </p>
              )}
            </div>
          ) : planningArtifacts.length > 0 ? (
            <ul className="gp-result-artifact-list">
              {planningArtifacts.map((id) => (
                <li key={id}>
                  <Link to={`/artifacts/${encodeURIComponent(id)}`} className="gp-result-artifact-link">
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
                  <Link to={`/artifacts/${encodeURIComponent(id)}`} className="gp-result-artifact-link">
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
            <p className="gp-result-empty">No manuscript draft is available yet</p>
          )}
        </div>

        {/* Editorial Review & Continuity Gate */}
        <div className={`gp-result-card gp-result-card--wide ${qaStatus === 'failed' || qaStatus === 'issues' ? 'border-red-400 bg-red-50/20' : ''}`}>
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
                <div className="gp-result-issues bg-white border border-red-200 p-4 rounded-md shadow-sm mb-4">
                  <div className="flex items-center gap-2 mb-3">
                    <span className="gp-status-badge gp-status-badge--error">Revision Required</span>
                    <span className="font-medium text-red-900">
                      {issues.length} editorial issue{issues.length !== 1 ? 's' : ''} found
                    </span>
                  </div>
                  <ul className="gp-result-issues-list space-y-3">
                    {issues.slice(0, 5).map((issue) => (
                      <li key={issue.id} className={`gp-result-issue gp-result-issue--${issue.severity} p-3 bg-red-50/50 rounded`}>
                        <div className="flex gap-2">
                          <span className="gp-result-issue-severity mt-1" title={issue.severity}>
                            {severityIcon(issue.severity)}
                          </span>
                          <div>
                            <span className="gp-result-issue-desc font-medium text-slate-800">{issue.description}</span>
                            {issue.recommendation && (
                              <p className="gp-result-issue-recommendation text-sm mt-1 text-slate-700">
                                <strong>Required Fix:</strong> {issue.recommendation}
                              </p>
                            )}
                            {issue.location && (
                              <p className="gp-result-issue-location text-xs text-slate-500 mt-1">
                                Location: {issue.location}
                              </p>
                            )}
                          </div>
                        </div>
                      </li>
                    ))}
                    {issues.length > 5 && (
                      <li className="gp-result-issue-more mt-2">
                        <Link to={`/runs/${encodeURIComponent(runId)}`} className="text-blue-600 hover:underline">
                          View all {issues.length} editorial findings →
                        </Link>
                      </li>
                    )}
                  </ul>
                </div>
              )}
              
              <div className="flex flex-wrap gap-4 mt-4">
                {continuity.length > 0 && (
                  <div className="bg-slate-50 border border-slate-200 px-3 py-2 rounded text-sm text-slate-700">
                    <strong>{continuity.length}</strong> continuity check{continuity.length !== 1 ? 's' : ''} completed
                  </div>
                )}
                {qaArtifacts.map((id) => (
                  <Link key={id} to={`/artifacts/${encodeURIComponent(id)}`} className="gp-result-artifact-link">
                    📄 View Editorial Assessment ({id})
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
              {revisionArtifacts.map((id) => (
                <li key={id}>
                  <Link to={`/artifacts/${encodeURIComponent(id)}`} className="gp-result-artifact-link">
                    {id}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Export Package section */}
      <div className="gp-results-export">
        <div className="gp-result-card gp-result-card--wide border-green-500 bg-green-50/10">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📦</span>
            <h3 className="gp-result-card-title text-green-900">Final Export Package</h3>
          </div>
          <p className="gp-result-card-description text-green-800">
            Your guided workflow is complete. Download your finished project files below.
          </p>
          {exports.length > 0 ? (
            <div className="gp-result-export-section mt-6">
              {/* Full-package zip download - Massive Primary CTA */}
              <div className="gp-result-export-zip bg-white p-6 rounded-lg border border-green-200 shadow-sm flex flex-col items-center text-center">
                <h4 className="text-lg font-semibold text-slate-900 mb-2">Complete Project Archive</h4>
                <p className="text-slate-600 mb-6 max-w-md">
                  Includes the final manuscript, novel blueprint, planning board, and editorial assessments in a single organized folder.
                </p>
                <a
                  href={`/api/export-center/zip?run_id=${encodeURIComponent(runId)}`}
                  className="btn btn-primary text-lg px-8 py-3 shadow-md hover:shadow-lg transition-all gp-export-zip-btn"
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
            {otherArtifacts.map((id) => (
              <li key={id}>
                <Link to={`/artifacts/${encodeURIComponent(id)}`} className="gp-result-artifact-link">
                  {id}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* What's Next? */}
      <div className="gp-results-next">
        <h3 className="gp-results-next-title">What's Next?</h3>
        <div className="gp-results-next-options">
          <Link to="/workstation" className="gp-results-next-option">
            <span>🖊️</span> <span>Continue in Writing Studio</span>
          </Link>
          {draftArtifacts.length > 0 && (
            <Link to={`/editor/${encodeURIComponent(draftArtifacts[0])}`} className="gp-results-next-option">
              <span>✏️</span> <span>Edit the manuscript</span>
            </Link>
          )}
          {specArtifacts.length > 0 && (
            <Link to={`/artifacts/${encodeURIComponent(specArtifacts[0])}`} className="gp-results-next-option">
              <span>📊</span> <span>Review editorial assessment</span>
            </Link>
          )}
          <Link to="/planning" className="gp-results-next-option">
            <span>📋</span> <span>Open Planning Board</span>
          </Link>
          <Link to="/new-run" className="gp-results-next-option">
            <span>🚀</span> <span>Begin a new project</span>
          </Link>
        </div>
      </div>

      {/* Actions */}
      <div className="gp-results-actions">
        <Link to="/workstation" className="btn btn-primary">
          🖊️ Open Writing Studio
        </Link>
        <Link to={`/runs/${encodeURIComponent(runId)}`} className="btn btn-secondary">
          View Workflow Details
        </Link>
        <Link to="/artifacts" className="btn btn-secondary">
          Browse All Documents
        </Link>
        <Link to="/new-run" className="btn btn-secondary">
          🚀 Start Another Project
        </Link>
      </div>
    </div>
  );
}
