import { Link } from 'react-router-dom';
import type { GoldenPathPlanningSummary, GoldenPathSpecSummary, RunDetail } from '../../types/api';
import { formatWorkflowMode, formatWorkflowModeNote, surfaceIcon } from '../../utils/displayLabels';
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
    kind: 'concept' | 'blueprint' | 'planning' | 'draft' | 'other';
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
  return documentLabel('Project document', index);
}

function filterArtifactsByType(
  artifacts: string[],
  matcher: (artifactId: string) => boolean,
): string[] {
  return [...new Set(artifacts.filter(matcher))];
}

export function ResultsStep({ runId, runDetail }: ResultsStepProps) {
  const overallStatus = (runDetail.checkpoint['status'] as string) ?? 'unknown';
  const isFailed = overallStatus === 'failed';
  const artifacts = runDetail.artifacts ?? [];
  const planningSummary = (runDetail.checkpoint['planning_summary'] as GoldenPathPlanningSummary | null | undefined) ?? null;
  const planningChapterCount = planningSummary && typeof planningSummary.chapter_count === 'number'
    ? planningSummary.chapter_count
    : null;
  const specSummary = (runDetail.checkpoint['spec_summary'] as GoldenPathSpecSummary | null | undefined) ?? null;
  const projectId = (runDetail.checkpoint['project_id'] as string | undefined) ?? null;
  const projectPath = (
    path: string,
    extra: Record<string, string | number | boolean | null | undefined> = {},
  ) => buildProjectPath(path, projectId, extra);
  const blueprintLink = projectPath('/blueprint');
  const workstationLink = projectPath('/workstation');
  const planningLink = projectPath('/planning');
  const sessionDetailsLink = projectPath(`/runs/${encodeURIComponent(runId)}`);
  const exportLink = projectPath('/export');

  // Project handoff state for guided routing into owning surfaces
  const {
    surfaces,
    isLoading: handoffLoading,
  } = useProjectHandoffState(projectId);

  const specLocked = Boolean(runDetail.checkpoint['spec_locked']);
  const workflowMode = specSummary?.workflow_mode ?? null;
  const modeNote = specSummary?.mode_note ?? formatWorkflowModeNote(workflowMode, specSummary?.default_mode ?? false);
  const workflowCompleted = overallStatus === 'completed';

  // Group artifacts by likely type for routing summary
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
  const otherArtifacts = artifacts.filter(
    (a) =>
      !conceptArtifacts.includes(a) &&
      !specArtifacts.includes(a) &&
      !planningArtifacts.includes(a) &&
      !draftArtifacts.includes(a),
  );

  return (
    <div className="gp-results">
      {/* Header: routing summary, not operational status */}
      {workflowCompleted && !isFailed && (
        <div className="gp-results-header">
          <h2 className="gp-results-title">Guided setup complete</h2>
          <p className="gp-results-subtitle">
            {runDetail.project_title ?? 'Your project'} — continue working in the owner surfaces below.
          </p>
        </div>
      )}
      {workflowCompleted && isFailed && (
        <div className="gp-results-header">
          <h2 className="gp-results-title">⚠️ Guided setup stopped early</h2>
          <p className="gp-results-subtitle">
            Review what was produced, then continue in the owner surfaces.
          </p>
        </div>
      )}
      {!workflowCompleted && isFailed && (
        <div className="gp-results-header">
          <h2 className="gp-results-title">⚠️ Guided setup needs attention</h2>
          <p className="gp-results-subtitle">
            The guided pass did not complete. Review available outputs below and continue in the owner surfaces.
          </p>
        </div>
      )}

      {/* Mode badge */}
      {workflowMode && (
        <div className="gp-results-mode-note">
          <strong>{formatWorkflowMode(workflowMode)} mode.</strong> {modeNote}
        </div>
      )}

      {/* Status badges — factual summary only, not operational gate checking */}
      <div className="gp-results-status-bar">
        <span className={`gp-status-badge ${specLocked ? 'gp-status-badge--success' : 'gp-status-badge--pending'}`}>
          {specLocked ? '🔒 Blueprint Locked' : '📋 Blueprint Pending'}
        </span>
        {planningChapterCount != null && planningChapterCount > 0 && (
          <span className="gp-status-badge gp-status-badge--info">
            🗺️ {planningChapterCount} chapter{planningChapterCount !== 1 ? 's' : ''} planned
          </span>
        )}
        {draftArtifacts.length > 0 && (
          <span className="gp-status-badge gp-status-badge--info">
            📝 {draftArtifacts.length} chapter draft{draftArtifacts.length !== 1 ? 's' : ''} recorded
          </span>
        )}
      </div>

      {/* Routing cards — identify what exists and route to owning surfaces */}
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
              ? 'The locked Blueprint for cast, plot, world, and structure.'
              : 'Your current Blueprint draft. Lock it in Blueprint when ready.'}
          </p>
          {specArtifacts.length > 0 ? (
            <ul className="gp-result-artifact-list">
              {specArtifacts.map((id, index) => (
                <li key={id}>
                  <Link to={blueprintLink} className="gp-result-artifact-link">
                    {makeArtifactLabel(id, { kind: 'blueprint', index, total: specArtifacts.length })}
                  </Link>
                  <Link to={blueprintLink} className="gp-result-review-link">Open in Blueprint →</Link>
                </li>
              ))}
            </ul>
          ) : (
            <p className="gp-result-empty">No Blueprint document found</p>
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
            <p className="gp-result-empty">Planning documents included in session details</p>
          )}
        </div>

        {/* Chapter Drafts — routing only */}
        <div className="gp-result-card">
          <div className="gp-result-card-header">
            <span className="gp-result-card-icon">📝</span>
            <h3 className="gp-result-card-title">Chapter Drafts</h3>
          </div>
          <p className="gp-result-card-description">
            Writing Studio is the home for all chapter prose editing, versioning, and revision.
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
          ) : (
            <p className="gp-result-empty">No chapter drafts available yet — open Writing Studio to begin</p>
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
            <Link to={sessionDetailsLink} className="gp-result-inline-link">
              View session details →
            </Link>
          </p>
        </div>
      )}

      {/* Routing into owning surfaces */}
      <div className="gp-results-next" data-testid="project-handoff">
        <h3 className="gp-results-next-title">
          Continue in the owner surfaces
        </h3>
        <p className="text-sm text-muted" style={{ marginBottom: '0.75rem' }}>
          This guided summary is read-only. All editing, governance, and export actions belong to the owning surfaces.
        </p>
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
              <Link to={blueprintLink} className="gp-results-next-option gp-results-next-option--primary">
                <span>📘</span> <span>Open Blueprint</span>
              </Link>
              <Link to={planningLink} className="gp-results-next-option">
                <span>📋</span> <span>Open Planning Studio</span>
              </Link>
              <Link to={workstationLink} className="gp-results-next-option">
                <span>🖊️</span> <span>Open Writing Studio</span>
              </Link>
            </>
          )}
          <Link to={exportLink} className="gp-results-next-option" data-testid="handoff-export">
            <span>📦</span> <span>Open Export</span>
          </Link>
          <Link to={projectPath('/new-run')} className="gp-results-next-option" data-testid="handoff-new-project">
            <span>🚀</span> <span>Begin a new project</span>
          </Link>
        </div>
      </div>

      {/* Actions bar — routing only */}
      <div className="gp-results-actions">
        <Link to={blueprintLink} className="btn btn-primary" data-testid="open-blueprint">
          📘 Open Blueprint
        </Link>
        <Link to={planningLink} className="btn btn-secondary" data-testid="open-planning-studio">
          📋 Open Planning Studio
        </Link>
        <Link to={workstationLink} className="btn btn-secondary" data-testid="open-writing-studio">
          🖊️ Open Writing Studio
        </Link>
        <Link to={exportLink} className="btn btn-secondary" data-testid="open-export">
          📦 Open Export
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
