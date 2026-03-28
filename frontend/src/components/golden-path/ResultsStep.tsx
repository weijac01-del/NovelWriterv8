import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { getExportCenter } from '../../api/client';
import type { GoldenPathPlanningSummary, RunDetail, ExportFile } from '../../types/api';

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
  // Prefer exports matching this run; fall back to all if none match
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

  // Also detect manuscript presence from export files (file-backed evidence)
  const hasManuscriptExport = exports.some((f) => {
    const lower = f.name.toLowerCase();
    return lower.includes('manuscript') || lower.endsWith('.md') || lower.endsWith('.epub') || lower.endsWith('.docx');
  });

  // Derive spec and QA status from run data
  const specLocked = Boolean(runDetail.checkpoint['spec_locked']);
  const revisionApplied = Boolean(runDetail.checkpoint['revision_applied']);
  // Use canonical qa_passed from session when available; fall back to issue heuristic
  const qaPassed = runDetail.checkpoint['qa_passed'];
  const qaStatus: string =
    qaPassed === true ? 'passed'
    : qaPassed === false ? 'failed'
    : issues.length > 0 ? 'issues'
    : isFailed ? 'failed'
    : overallStatus === 'completed' ? 'passed'
    : 'pending';

  return (
    <div className="gp-results">
      <div className="gp-results-header">
        <h2 className="gp-results-title">
          {isFailed ? '⚠️ Partial Results' : '📖 Your Novel Output'}
        </h2>
        <p className="gp-results-subtitle">
          {isFailed
            ? 'The run did not complete fully. Here is what was produced before the error.'
            : 'Your novel run is complete. Below are all the outputs organized by stage.'}
        </p>
        <p className="gp-results-run-id">
          Run: <Link to={`/runs/${encodeURIComponent(runId)}`}><code>{runId}</code></Link>
        </p>
      </div>

      {/* Pipeline status badges */}
      <div className="gp-results-status-bar">
        <span className={`gp-status-badge ${specLocked ? 'gp-status-badge--success' : 'gp-status-badge--pending'}`}>
          {specLocked ? '🔒 Spec Locked' : '📋 Spec Pending'}
        </span>
        <span className={`gp-status-badge ${qaStatus === 'passed' ? 'gp-status-badge--success' : qaStatus === 'failed' ? 'gp-status-badge--error' : qaStatus === 'issues' ? 'gp-status-badge--warning' : 'gp-status-badge--pending'}`}>
          {qaStatus === 'passed' ? '✅ QA Passed' : qaStatus === 'failed' ? '❌ QA Failed' : qaStatus === 'issues' ? `⚠️ ${issues.length} QA Issue${issues.length !== 1 ? 's' : ''}` : '🔍 QA Pending'}
        </span>
        {continuity.length > 0 && (
          <span className="gp-status-badge gp-status-badge--info">
            📊 {continuity.length} Continuity Check{continuity.length !== 1 ? 's' : ''}
          </span>
        )}
        {revisionApplied && (
          <span className="gp-status-badge gp-status-badge--info">
            🔄 Revision Applied
          </span>
        )}
      </div>

      {/* Results cards */}
      <div className="gp-results-grid">
        {/* Concept */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">💡</span>
            <h3 className="gp-result-card-title">Concept</h3>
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
            <p className="gp-result-empty">No concept artifacts found</p>
          )}
        </div>

        {/* Novel Spec */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📋</span>
            <h3 className="gp-result-card-title">Novel Spec</h3>
          </div>
          <p className="gp-result-card-description">
            The locked specification: characters, plot, world, structure.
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
                      Review &amp; Lock →
                    </Link>
                  )}
                </li>
              ))}
            </ul>
          ) : (
            <p className="gp-result-empty">No spec artifacts found</p>
          )}
        </div>

        {/* Draft */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">🗺️</span>
            <h3 className="gp-result-card-title">Planning</h3>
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
            <p className="gp-result-empty">Planning artifacts included in run details</p>
          )}
        </div>

        {/* Draft */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📝</span>
            <h3 className="gp-result-card-title">Draft</h3>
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
              Manuscript available in exports below.
            </p>
          ) : (
            <p className="gp-result-empty">No draft artifacts found</p>
          )}
        </div>

        {/* QA / Continuity */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">🔍</span>
            <h3 className="gp-result-card-title">Quality &amp; Continuity</h3>
          </div>
          <p className="gp-result-card-description">
            Continuity checks, evaluation results, and any issues found.
          </p>
          {(qaArtifacts.length > 0 || continuity.length > 0 || issues.length > 0) ? (
            <div className="gp-result-qa-summary">
              {issues.length > 0 && (
                <div className="gp-result-issues">
                  <span className="gp-result-issues-count">
                    {issues.length} issue{issues.length !== 1 ? 's' : ''} found
                  </span>
                  <ul className="gp-result-issues-list">
                    {issues.slice(0, 5).map((issue) => (
                      <li key={issue.id} className={`gp-result-issue gp-result-issue--${issue.severity}`}>
                        <span className="gp-result-issue-severity">{issue.severity}</span>
                        <span>{issue.description}</span>
                      </li>
                    ))}
                    {issues.length > 5 && (
                      <li className="gp-result-issue-more">
                        <Link to={`/runs/${encodeURIComponent(runId)}`}>
                          View all {issues.length} issues →
                        </Link>
                      </li>
                    )}
                  </ul>
                </div>
              )}
              {continuity.length > 0 && (
                <p className="text-sm text-muted mt-2">
                  {continuity.length} continuity check{continuity.length !== 1 ? 's' : ''} completed
                </p>
              )}
              {qaArtifacts.map((id) => (
                <Link key={id} to={`/artifacts/${encodeURIComponent(id)}`} className="gp-result-artifact-link">
                  {id}
                </Link>
              ))}
              {qaArtifacts.length === 0 && issues.length === 0 && continuity.length === 0 && (
                <p className="gp-result-empty">No QA data available</p>
              )}
            </div>
          ) : (
            <p className="gp-result-empty">No QA data available</p>
          )}
        </div>
      </div>

      {/* Revision section */}
      {revisionArtifacts.length > 0 && (
        <div className="gp-results-revision">
          <div className="gp-result-card gp-result-card--wide">
            <div className="gp-result-card-header">
              <span className="gp-result-card-icon">🔄</span>
              <h3 className="gp-result-card-title">Revision</h3>
            </div>
            <p className="gp-result-card-description">
              Structured revision applied to address QA findings.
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

      {/* Export section */}
      <div className="gp-results-export">
        <div className="gp-result-card gp-result-card--wide">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📦</span>
            <h3 className="gp-result-card-title">Export</h3>
          </div>
          <p className="gp-result-card-description">
            Download your finished novel files.
          </p>
          {exports.length > 0 ? (
            <div className="gp-result-export-section">
              <ul className="gp-result-export-list">
                {exports.map((file) => (
                  <li key={file.path} className="gp-result-export-item">
                    <span className="gp-result-export-name">{file.name}</span>
                    <span className="gp-result-export-meta">
                      {file.format.toUpperCase()} · {(file.size / 1024).toFixed(1)} KB
                    </span>
                    <a
                      href={file.download_url ?? `/api/export-center/download?path=${encodeURIComponent(file.path)}`}
                      className="btn btn-secondary gp-export-download-btn"
                      download={file.name}
                      data-testid={`export-download-${file.name}`}
                    >
                      ⬇ Download
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          ) : (
            <p className="gp-result-empty">No export files available yet</p>
          )}
        </div>
      </div>

      {/* Other artifacts */}
      {otherArtifacts.length > 0 && (
        <div className="gp-results-other">
          <h3 className="gp-results-other-title">Other Artifacts</h3>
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

      {/* Actions */}
      <div className="gp-results-actions">
        <Link to={`/runs/${encodeURIComponent(runId)}`} className="btn btn-secondary">
          View Full Run Details
        </Link>
        <Link to="/artifacts" className="btn btn-secondary">
          Browse All Artifacts
        </Link>
        <Link to="/new-run" className="btn btn-primary">
          🚀 Start Another Run
        </Link>
      </div>
    </div>
  );
}
